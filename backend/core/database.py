import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from core.moodle import MOODLE_MODE

load_dotenv()

#подключение бд
# Адрес базы можно задать переменной IRIP_DATABASE_URL. При работе с Moodle по умолчанию берётся
# отдельный файл: там id пользователей совпадают с id в Moodle, и тестовые профили прототипа
# (id 1-5) не должны с ними смешиваться.

DEFAULT_DATABASE_URL = "sqlite:///./sdo_moodle.db" if MOODLE_MODE else "sqlite:///./sdo_events.db"
SQLALCHEMY_DATABASE_URL = os.getenv("IRIP_DATABASE_URL") or DEFAULT_DATABASE_URL

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False} if SQLALCHEMY_DATABASE_URL.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

