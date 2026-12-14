from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from core.database import get_db
from services.db_service.repository import DBRepository
from services.ai_service.parser import AIParserService
from services.cert_service.generator import CertificateService

#роутер, который связывает бд и Fastapi

router = APIRouter(prefix="/api", tags=["Main API"])

@router.get("/users")
def get_users(db: Session = Depends(get_db)):
    return DBRepository.get_all_users(db)

@router.get("/events")
def get_events(db: Session = Depends(get_db)):
    return DBRepository.get_all_events(db)

@router.get("/users/{user_id}/registrations")
def get_user_registrations(user_id: int, db: Session = Depends(get_db)):
    return DBRepository.get_user_registrations(db, user_id)

# TODO (Бэкенд): все новые эндпоинты (создание события, запись на участие,
# скрытие баннера, выгрузка CSV, ИИ-парсинг и сертификаты) добавлять строго сюда
