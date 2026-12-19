import os

from dotenv import load_dotenv
from sqlalchemy import URL

load_dotenv(override=True)


def get_database_url() -> URL:
    return URL.create(
        drivername="postgresql+psycopg",
        username=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.environ["DB_NAME"],
    )


def get_dev_user_id() -> int:
    user_id = int(os.environ["DEV_USER_ID"])

    if user_id <= 0:
        raise ValueError("DEV_USER_ID must be positive")

    return user_id
