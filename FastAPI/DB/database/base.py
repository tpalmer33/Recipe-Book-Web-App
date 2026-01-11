from sqlalchemy.orm import sessionmaker, declarative_base
from DB import config

DATABASE_URL = (
    f"mysql+pymysql://{config.DB_USER}:"
    f"{config.DB_PASSWORD}@{config.DB_HOST}/"
    f"{config.DB_NAME}?charset=utf8mb4"
)

Base = declarative_base()