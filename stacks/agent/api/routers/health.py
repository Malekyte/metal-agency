import logging

import psycopg
from fastapi import APIRouter, HTTPException

from core.database import get_connection


router = APIRouter(tags=["Health"])
logger = logging.getLogger(__name__)


@router.get("/health")
def health():

    return {"status": "ok"}


@router.get("/health/database")
def database_health():

    try:

        with get_connection() as conn:

            with conn.cursor() as cur:

                cur.execute("""
                    SELECT
                        current_database() AS database,
                        current_user AS "user",
                        version() AS postgres;
                """)

                result = cur.fetchone()

        return {
            "status": "ok",
            **result,
        }

    except psycopg.Error:

        logger.exception("Database health check failed")

        raise HTTPException(
            status_code=503,
            detail="Database unavailable",
        )
