from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row

from core.config import get_settings


@contextmanager
def get_connection():

    settings = get_settings()

    with psycopg.connect(
        host=settings.db_host,
        port=settings.db_port,
        dbname=settings.db_name,
        user=settings.db_user,
        password=settings.db_password.get_secret_value(),
        connect_timeout=10,
        application_name="metallurgy-api",
        row_factory=dict_row,
    ) as conn:

        yield conn
