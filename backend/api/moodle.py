"""Служебные методы для плагина Moodle local_iripcup (подключаются только в режиме Moodle)."""
import os
from typing import List, Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from core.database import engine, get_db
from models import models
from services.parsing_services.hackrus_parser import get_actual_events
from services.cert_service import generator

router = APIRouter(prefix="/api/moodle", tags=["Moodle"])

CERT_DIR = os.path.join("static", "certificates")


class MoodleUser(BaseModel):
    id: int  # id пользователя в Moodle, он же id в таблице users
    full_name: str
    role: str
    group_or_dept: Optional[str] = None
    email: Optional[str] = None


@router.get("/health")
def health(db: Session = Depends(get_db)):
    return {
        "status": "ok",
        "database": engine.dialect.name,
        "users": db.query(models.User).count(),
        "events": db.query(models.Event).count(),
        "llm_configured": bool(False),
        # Без шрифта с кириллицей в PDF вместо русских букв будут квадраты.
        "cyrillic_font": generator.REGULAR_FONT != "Helvetica",
    }


@router.post("/users")
def save_users(users: List[MoodleUser], db: Session = Depends(get_db)):
    for item in users:
        db.merge(models.User(**item.model_dump()))
    db.commit()
    return {"saved": len(users)}


@router.get("/users/{user_id}/registrations")
def user_registrations(user_id: int, db: Session = Depends(get_db)):
    """Заявки пользователя и заявки команд, приглашение в которые он принял."""
    member_of = (
        db.query(models.TeamMember.registration_id)
        .filter(models.TeamMember.user_id == user_id, models.TeamMember.invite_status == "accepted")
    )
    regs = (
        db.query(models.Registration)
        .options(
            joinedload(models.Registration.event),
            joinedload(models.Registration.members).joinedload(models.TeamMember.user),
        )
        .filter(or_(models.Registration.user_id == user_id, models.Registration.id.in_(member_of)))
        .all()
    )
    # После выдачи сертификатов у участника команды появляется своя запись: командную не дублируем.
    own_events = {r.event_id for r in regs if r.user_id == user_id}
    return [r for r in regs if r.user_id == user_id or r.event_id not in own_events]


@router.delete("/users/{user_id}")
def forget_user(user_id: int, db: Session = Depends(get_db)):
    """Удаляет персональные данные (пользователь удалён в Moodle или попросил об этом)."""
    regs = db.query(models.Registration).filter(models.Registration.user_id == user_id).all()
    for reg in regs:
        if reg.certificate_url:
            path = os.path.join(CERT_DIR, os.path.basename(reg.certificate_url))
            if os.path.exists(path):
                os.remove(path)
        others = [m for m in reg.members if m.user_id != user_id and m.invite_status == "accepted"]
        if others:
            # Команда остаётся: стираем только данные капитана.
            reg.phone = reg.email = reg.certificate_url = None
        else:
            db.delete(reg)
    db.flush()

    db.query(models.DismissedBanner).filter(models.DismissedBanner.user_id == user_id).delete()
    db.query(models.TeamMember).filter(models.TeamMember.user_id == user_id).delete()
    user = db.get(models.User, user_id)
    if user:
        if db.query(models.Registration).filter(models.Registration.user_id == user_id).count():
            user.full_name, user.group_or_dept, user.email = "Удалённый пользователь", None, None
        else:
            db.delete(user)
    db.commit()
    return {"status": "ok"}
