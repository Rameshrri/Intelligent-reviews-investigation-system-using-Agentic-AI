from pathlib import Path
from dotenv import dotenv_values
from sqlalchemy import create_engine, URL
from sqlalchemy.orm import sessionmaker

PROJECT_ROOT = Path(__file__).resolve().parents[2]

config = dotenv_values(
    PROJECT_ROOT / ".env",
    interpolate=False
)

database_url = URL.create(
    "postgresql+psycopg",
    username=config["DB_USER"],
    password=config["DB_PASSWORD"],
    host=config["DB_HOST"],
    port=int(config["DB_PORT"]),
    database=config["DB_NAME"]
)

engine = create_engine(
    database_url,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(bind=engine)