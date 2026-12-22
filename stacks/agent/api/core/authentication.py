"""Metallurgy authentication and trusted signing key management."""

import json
from datetime import UTC, datetime
from threading import RLock
from time import monotonic
from urllib.parse import urlsplit
from uuid import UUID

import httpx
import jwt

from core.config import Settings
from models.security import AuthenticatedPrincipal
from core.security_errors import (
    AuthenticationError,
    AuthorizationError,
    IdentityProviderUnavailable,
    SecurityErrorCode,
)


ALLOWED_SIGNING_ALGORITHM = "RS256"
MINIMUM_REFRESH_INTERVAL_SECONDS = 10
MAX_JWKS_RESPONSE_BYTES = 262_144
MAX_JWKS_KEYS = 64


class TrustedSigningKeys:
    """Thread-safe cache of trusted Authentik signing keys."""

    def __init__(self, settings: Settings):
        self._url = settings.oauth_jwks_url
        self._ttl = settings.oauth_jwks_cache_seconds
        self._timeout = settings.oauth_http_timeout_seconds

        parsed = urlsplit(self._url)

        if (
            parsed.scheme != "https"
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError("Invalid trusted JWKS URL")

        self._keys: dict[str, jwt.PyJWK] = {}
        self._expires_at = 0.0
        self._last_attempt = float("-inf")
        self._last_refresh_failed = False
        self._lock = RLock()

    def _refresh(self) -> None:
        """Retrieve and validate the configured JWKS document."""

        self._last_attempt = monotonic()

        try:
            with httpx.Client(
                timeout=self._timeout,
                verify=True,
                follow_redirects=False,
                trust_env=False,
            ) as client:
                with client.stream("GET", self._url) as response:
                    response.raise_for_status()

                    body = bytearray()

                    for chunk in response.iter_bytes():
                        body.extend(chunk)

                        if len(body) > MAX_JWKS_RESPONSE_BYTES:
                            raise ValueError("JWKS response too large")


            payload = json.loads(body)

            if not isinstance(payload, dict):
                raise ValueError("Invalid JWKS document")

            raw_keys = payload.get("keys")

            if (
                not isinstance(raw_keys, list)
                or len(raw_keys) > MAX_JWKS_KEYS
            ):
                raise ValueError("Invalid JWKS key collection")

            keys: dict[str, jwt.PyJWK] = {}

            for item in raw_keys:
                if not isinstance(item, dict):
                    raise ValueError("Invalid JWK entry")

                if item.get("kty") != "RSA":
                    continue

                if item.get("use") not in (None, "sig"):
                    continue

                if item.get("alg") not in (
                    None,
                    ALLOWED_SIGNING_ALGORITHM,
                ):
                    continue

                key_ops = item.get("key_ops")

                if key_ops is not None:
                    if (
                        not isinstance(key_ops, list)
                        or "verify" not in key_ops
                    ):
                        continue

                kid = item.get("kid")

                if not isinstance(kid, str) or not kid:
                    continue

                if kid in keys:
                    raise ValueError("Duplicate signing key ID")

                key = jwt.PyJWK.from_dict(
                    item,
                    algorithm=ALLOWED_SIGNING_ALGORITHM,
                )

                if getattr(key.key, "key_size", 0) < 2048:
                    raise ValueError("Insufficient RSA key size")

                keys[kid] = key

            if not keys:
                raise ValueError("No trusted signing keys")

        except (
            httpx.HTTPError,
            jwt.PyJWTError,
            ValueError,
            TypeError,
            OverflowError,
        ):
            self._last_refresh_failed = True

            raise IdentityProviderUnavailable(
                SecurityErrorCode.IDENTITY_PROVIDER_UNAVAILABLE
            ) from None

        self._keys = keys
        self._expires_at = monotonic() + self._ttl
        self._last_refresh_failed = False

    def get_key(self, kid: str) -> jwt.PyJWK:
        """Return a trusted key or reject the requested key ID."""

        if not isinstance(kid, str) or not kid or len(kid) > 256:
            raise AuthenticationError(
                SecurityErrorCode.INVALID_TOKEN
            )

        with self._lock:
            now = monotonic()

            cache_valid = now < self._expires_at

            if cache_valid and kid in self._keys:
                return self._keys[kid]

            refresh_allowed = (
                now - self._last_attempt
                >= MINIMUM_REFRESH_INTERVAL_SECONDS
            )

            if not refresh_allowed:
                if not cache_valid or self._last_refresh_failed:
                    raise IdentityProviderUnavailable(
                        SecurityErrorCode.IDENTITY_PROVIDER_UNAVAILABLE
                    )

                raise AuthenticationError(
                    SecurityErrorCode.INVALID_SIGNATURE
                )

            self._refresh()

            key = self._keys.get(kid)

            if key is None:
                raise AuthenticationError(
                    SecurityErrorCode.INVALID_SIGNATURE
                )

            return key


# ---------------------------------------------------------------------
# Local JWT validation
# ---------------------------------------------------------------------




MAX_ACCESS_TOKEN_BYTES = 16_384

REQUIRED_ACCESS_TOKEN_SCOPES = frozenset({
    "openid",
    "groups",
})

REQUIRED_ACCESS_TOKEN_CLAIMS = (
    "iss",
    "aud",
    "sub",
    "azp",
    "uid",
    "iat",
    "exp",
    "scope",
    "groups",
)


class JWTValidator:
    """Validate Authentik access tokens using trusted signing keys.

    Successful local validation does not establish token activity
    or authorize execution. Introspection remains mandatory.
    """

    def __init__(
        self,
        settings: Settings,
        signing_keys: TrustedSigningKeys,
    ):
        self._settings = settings
        self._signing_keys = signing_keys

    def validate(self, token: str) -> AuthenticatedPrincipal:
        """Validate a JWT and construct its verified principal."""

        if not token:
            raise AuthenticationError(
                SecurityErrorCode.MISSING_TOKEN
            )

        if (
            not isinstance(token, str)
            or not token.isascii()
            or len(token) > MAX_ACCESS_TOKEN_BYTES
            or token.count(".") != 2
            or any(character.isspace() for character in token)
        ):
            raise AuthenticationError(
                SecurityErrorCode.INVALID_TOKEN
            )

        # Inspect the unverified header only for key selection.
        try:
            header = jwt.get_unverified_header(token)

        except jwt.PyJWTError:
            raise AuthenticationError(
                SecurityErrorCode.INVALID_TOKEN
            ) from None

        if header.get("alg") != ALLOWED_SIGNING_ALGORITHM:
            raise AuthenticationError(
                SecurityErrorCode.INVALID_SIGNATURE
            )

        # Reject unsupported critical JOSE extensions.
        if "crit" in header:
            raise AuthenticationError(
                SecurityErrorCode.INVALID_TOKEN
            )

        signing_key = self._signing_keys.get_key(
            header.get("kid")
        )

        # Verify the signature before trusting any payload claims.
        try:
            claims = jwt.decode(
                token,
                key=signing_key.key,
                algorithms=[ALLOWED_SIGNING_ALGORITHM],
                issuer=self._settings.oauth_issuer,
                audience=self._settings.oauth_audience,
                leeway=self._settings.oauth_clock_skew_seconds,
                options={
                    "require": list(REQUIRED_ACCESS_TOKEN_CLAIMS),
                    "verify_signature": True,
                    "verify_iss": True,
                    "verify_aud": True,
                    "verify_exp": True,
                    "verify_iat": True,
                    "verify_nbf": True,
                },
            )

        except jwt.InvalidSignatureError:
            raise AuthenticationError(
                SecurityErrorCode.INVALID_SIGNATURE
            ) from None

        except jwt.InvalidIssuerError:
            raise AuthenticationError(
                SecurityErrorCode.INVALID_ISSUER
            ) from None

        except jwt.InvalidAudienceError:
            raise AuthenticationError(
                SecurityErrorCode.INVALID_AUDIENCE
            ) from None

        except (
            jwt.ExpiredSignatureError,
            jwt.ImmatureSignatureError,
            jwt.InvalidIssuedAtError,
        ):
            raise AuthenticationError(
                SecurityErrorCode.INVALID_TOKEN_LIFETIME
            ) from None

        except (
            jwt.PyJWTError,
            ValueError,
            TypeError,
            OverflowError,
        ):
            raise AuthenticationError(
                SecurityErrorCode.INVALID_TOKEN
            ) from None

        return self._validate_claims(claims)

    def _validate_claims(
        self,
        claims: dict,
    ) -> AuthenticatedPrincipal:
        """Enforce Metallurgy-specific signed claim requirements."""

        # Require an exclusive audience match.
        audience = claims.get("aud")

        if isinstance(audience, str):
            audiences = frozenset({audience})

        elif isinstance(audience, list) and all(
            isinstance(item, str) and item
            for item in audience
        ):
            audiences = frozenset(audience)

        else:
            raise AuthenticationError(
                SecurityErrorCode.INVALID_AUDIENCE
            )

        if audiences != frozenset({
            self._settings.oauth_audience
        }):
            raise AuthenticationError(
                SecurityErrorCode.INVALID_AUDIENCE
            )

        # Authentik-specific access token differentiation.
        uid = claims.get("uid")

        if (
            claims.get("azp") != self._settings.oauth_client_id
            or not isinstance(uid, str)
            or not uid.strip()
            or len(uid) > 256
            or "cnf" in claims
        ):
            raise AuthenticationError(
                SecurityErrorCode.INVALID_TOKEN_PURPOSE
            )

        # Require a stable UUID-based principal.
        subject = claims.get("sub")

        if not isinstance(subject, str):
            raise AuthenticationError(
                SecurityErrorCode.INVALID_PRINCIPAL
            )

        try:
            subject_uuid = UUID(subject)

        except ValueError:
            raise AuthenticationError(
                SecurityErrorCode.INVALID_PRINCIPAL
            ) from None

        if subject_uuid.int == 0:
            raise AuthenticationError(
                SecurityErrorCode.INVALID_PRINCIPAL
            )

        # Enforce token lifetime independently of expiration.
        issued_at = claims.get("iat")
        expires_at = claims.get("exp")

        if (
            type(issued_at) is not int
            or type(expires_at) is not int
            or issued_at <= 0
            or expires_at <= issued_at
            or expires_at - issued_at
            > self._settings.oauth_max_token_lifetime_seconds
        ):
            raise AuthenticationError(
                SecurityErrorCode.INVALID_TOKEN_LIFETIME
            )

        if "nbf" in claims and type(claims["nbf"]) is not int:
            raise AuthenticationError(
                SecurityErrorCode.INVALID_TOKEN_LIFETIME
            )

        try:
            issued_datetime = datetime.fromtimestamp(
                issued_at,
                tz=UTC,
            )

            expires_datetime = datetime.fromtimestamp(
                expires_at,
                tz=UTC,
            )

        except (ValueError, OverflowError, OSError):
            raise AuthenticationError(
                SecurityErrorCode.INVALID_TOKEN_LIFETIME
            ) from None

        # Validate granted OAuth scopes.
        scope = claims.get("scope")

        if not isinstance(scope, str):
            raise AuthenticationError(
                SecurityErrorCode.INVALID_TOKEN_PURPOSE
            )

        scopes = frozenset(scope.split())

        if not REQUIRED_ACCESS_TOKEN_SCOPES.issubset(scopes):
            raise AuthorizationError(
                SecurityErrorCode.INSUFFICIENT_SCOPE
            )

        # Validate group membership claim structure.
        groups = claims.get("groups")

        if not isinstance(groups, list) or not all(
            isinstance(group, str)
            and group.strip()
            and len(group) <= 256
            for group in groups
        ):
            raise AuthenticationError(
                SecurityErrorCode.INVALID_PRINCIPAL
            )

        return AuthenticatedPrincipal(
            issuer=claims["iss"],
            subject=str(subject_uuid),
            audiences=audiences,
            groups=frozenset(groups),
            scopes=scopes,
            issued_at=issued_datetime,
            expires_at=expires_datetime,
        )


# ---------------------------------------------------------------------
# Authenticated token introspection
# ---------------------------------------------------------------------



MAX_INTROSPECTION_RESPONSE_BYTES = 65_536


class TokenIntrospector:
    """Verify locally validated access tokens against Authentik."""

    def __init__(self, settings: Settings):
        self._url = settings.oauth_introspection_url
        self._client_id = settings.oauth_client_id
        self._client_secret = (
            settings.oauth_client_secret.get_secret_value()
        )
        self._timeout = settings.oauth_http_timeout_seconds

        parsed = urlsplit(self._url)
        issuer = urlsplit(settings.oauth_issuer)

        if (
            parsed.scheme != "https"
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or parsed.query
            or parsed.fragment
            or parsed.hostname != issuer.hostname
            or (parsed.port or 443) != (issuer.port or 443)
        ):
            raise ValueError(
                "Invalid trusted introspection URL"
            )

        if not self._client_secret:
            raise ValueError(
                "OAuth client secret must not be empty"
            )

    def _request_introspection(self, token: str) -> dict:
        """Retrieve token activity without exposing credentials."""

        try:
            with httpx.Client(
                timeout=self._timeout,
                verify=True,
                follow_redirects=False,
                trust_env=False,
                auth=(
                    self._client_id,
                    self._client_secret,
                ),
            ) as client:
                with client.stream(
                    "POST",
                    self._url,
                    data={
                        "token": token,
                        "token_type_hint": "access_token",
                    },
                    headers={
                        "Accept": "application/json",
                    },
                ) as response:
                    response.raise_for_status()

                    body = bytearray()

                    for chunk in response.iter_bytes():
                        body.extend(chunk)

                        if (
                            len(body)
                            > MAX_INTROSPECTION_RESPONSE_BYTES
                        ):
                            raise ValueError(
                                "Introspection response too large"
                            )

            payload = json.loads(body)

            if not isinstance(payload, dict):
                raise ValueError(
                    "Invalid introspection response"
                )

            if type(payload.get("active")) is not bool:
                raise ValueError(
                    "Invalid token activity indicator"
                )

            return payload

        except (
            httpx.HTTPError,
            ValueError,
            TypeError,
            OverflowError,
        ):
            raise IdentityProviderUnavailable(
                SecurityErrorCode.IDENTITY_PROVIDER_UNAVAILABLE
            ) from None

    def verify(
        self,
        token: str,
        principal: AuthenticatedPrincipal,
    ) -> None:
        """Require active status and consistent identity claims."""

        payload = self._request_introspection(token)

        if payload["active"] is not True:
            raise AuthenticationError(
                SecurityErrorCode.INACTIVE_TOKEN
            )

        if payload.get("client_id") != self._client_id:
            raise AuthenticationError(
                SecurityErrorCode.INVALID_TOKEN_PURPOSE
            )

        if payload.get("iss") != principal.issuer:
            raise AuthenticationError(
                SecurityErrorCode.INVALID_ISSUER
            )

        # Validate subject consistency.
        subject = payload.get("sub")

        if not isinstance(subject, str):
            raise AuthenticationError(
                SecurityErrorCode.INVALID_PRINCIPAL
            )

        try:
            subject = str(UUID(subject))

        except ValueError:
            raise AuthenticationError(
                SecurityErrorCode.INVALID_PRINCIPAL
            ) from None

        if subject != principal.subject:
            raise AuthenticationError(
                SecurityErrorCode.INVALID_PRINCIPAL
            )

        # Validate audience consistency.
        audience = payload.get("aud")

        if isinstance(audience, str):
            audiences = frozenset({audience})

        elif isinstance(audience, list) and all(
            isinstance(item, str) and item
            for item in audience
        ):
            audiences = frozenset(audience)

        else:
            raise AuthenticationError(
                SecurityErrorCode.INVALID_AUDIENCE
            )

        if audiences != principal.audiences:
            raise AuthenticationError(
                SecurityErrorCode.INVALID_AUDIENCE
            )

        # Validate granted scope consistency.
        scope = payload.get("scope")

        if (
            not isinstance(scope, str)
            or frozenset(scope.split()) != principal.scopes
        ):
            raise AuthenticationError(
                SecurityErrorCode.INVALID_TOKEN_PURPOSE
            )

        # Validate group claim consistency.
        groups = payload.get("groups")

        if (
            not isinstance(groups, list)
            or not all(
                isinstance(group, str)
                for group in groups
            )
            or frozenset(groups) != principal.groups
        ):
            raise AuthenticationError(
                SecurityErrorCode.INVALID_PRINCIPAL
            )

        # Validate token timestamp consistency.
        issued_at = payload.get("iat")
        expires_at = payload.get("exp")

        if (
            type(issued_at) is not int
            or type(expires_at) is not int
            or issued_at != int(
                principal.issued_at.timestamp()
            )
            or expires_at != int(
                principal.expires_at.timestamp()
            )
        ):
            raise AuthenticationError(
                SecurityErrorCode.INVALID_TOKEN_LIFETIME
            )

        # The token must remain unexpired after introspection.
        if datetime.now(UTC) >= principal.expires_at:
            raise AuthenticationError(
                SecurityErrorCode.INVALID_TOKEN_LIFETIME
            )


# ---------------------------------------------------------------------
# Unified authentication service
# ---------------------------------------------------------------------


class AuthenticationService:
    """Authenticate access tokens before persona authorization."""

    def __init__(self, settings: Settings):
        self._signing_keys = TrustedSigningKeys(settings)

        self._jwt_validator = JWTValidator(
            settings=settings,
            signing_keys=self._signing_keys,
        )

        self._introspector = TokenIntrospector(settings)

    def authenticate(
        self,
        token: str,
    ) -> AuthenticatedPrincipal:
        """Return a principal only after both validation stages."""

        principal = self._jwt_validator.validate(token)

        self._introspector.verify(
            token=token,
            principal=principal,
        )

        return principal
