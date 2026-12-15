from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List, Optional
import io
import csv

from core.database import get_db
from schemas import schemas
from services.db_service.repository import DBRepository

router = APIRouter(prefix="/api", tags=["Main API"])

@router.get("/users", response_model=List[schemas.UserOut])
def get_users(db: Session = Depends(get_db)):
    return DBRepository.get_all_users(db)

@router.get("/users/{user_id}/invites")
def get_user_invites(user_id: int, db: Session = Depends(get_db)):
    return DBRepository.get_user_invites(db, user_id)

@router.post("/invites/{invite_id}/respond")
def respond_to_invite(invite_id: int, payload: schemas.InviteRespond, db: Session = Depends(get_db)):
    invite = DBRepository.respond_to_invite(db, invite_id, payload.accept)
    if not invite:
        raise HTTPException(status_code=404, detail="Приглашение не найдено")
    return invite


@router.get("/templates", response_model=List[schemas.TemplateOut])
def get_templates(template_type: Optional[str] = None, db: Session = Depends(get_db)):
    return DBRepository.get_templates(db, template_type)

@router.post("/templates", response_model=schemas.TemplateOut)
def create_template(template: schemas.TemplateCreate, db: Session = Depends(get_db)):
    return DBRepository.create_template(db, template.model_dump())


@router.get("/events", response_model=List[schemas.EventOut])
def get_events(
    category: Optional[str] = None,
    source_type: Optional[str] = None,
    user_group: Optional[str] = None,
    db: Session = Depends(get_db)
):
    return DBRepository.get_all_events(db, category, source_type, user_group)

@router.get("/events/{event_id}", response_model=schemas.EventOut)
def get_event_detail(event_id: int, db: Session = Depends(get_db)):
    event = DBRepository.get_event_by_id(db, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    return event

@router.post("/events", response_model=schemas.EventOut)
def create_event(event: schemas.EventCreate, db: Session = Depends(get_db)):
    return DBRepository.create_event(db, event.model_dump())


@router.get("/users/{user_id}/registrations")
def get_user_registrations(user_id: int, db: Session = Depends(get_db)):
    return DBRepository.get_user_registrations(db, user_id)

@router.get("/events/{event_id}/participants")
def get_event_participants(event_id: int, db: Session = Depends(get_db)):
    return DBRepository.get_event_participants(db, event_id)

@router.post("/registrations")
def register_to_event(payload: schemas.RegistrationCreate, db: Session = Depends(get_db)):
    return DBRepository.create_registration(
        db=db,
        user_id=payload.user_id,
        event_id=payload.event_id,
        team_name=payload.team_name,
        phone=payload.phone,
        email=payload.email,
        invited_user_ids=payload.invited_user_ids,
        external_team_info=payload.external_team_info,
        submissions_json=payload.submissions_json
    )

@router.patch("/registrations/{reg_id}/submissions")
def update_submissions(reg_id: int, payload: schemas.SubmissionUpdate, db: Session = Depends(get_db)):
    reg = DBRepository.update_registration_submissions(db, reg_id, payload.submissions_json)
    if not reg:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    return reg

@router.patch("/registrations/{reg_id}/stage")
def update_stage(reg_id: int, payload: schemas.StageUpdate, db: Session = Depends(get_db)):
    reg = DBRepository.update_registration_stage(
        db=db,
        reg_id=reg_id,
        status=payload.status,
        result_detail=payload.result_detail,
        progress_percent=payload.progress_percent,
        certificate_url=payload.certificate_url
    )
    if not reg:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    return reg

@router.get("/events/{event_id}/export-csv")
def export_participants_csv(event_id: int, db: Session = Depends(get_db)):
    participants = DBRepository.get_event_participants(db, event_id)
    
    output = io.StringIO()
    writer = csv.writer(output, delimiter=";")
    writer.writerow(["ID заявки", "ФИО капитана/участника", "Группа", "Команда", "Телефон", "Email", "Статус", "Результат"])
    
    for p in participants:
        writer.writerow([
            p.id,
            p.user.full_name if p.user else "",
            p.user.group_or_dept if p.user else "",
            p.team_name or "Соло",
            p.phone or "",
            p.email or "",
            p.status,
            p.result_detail or ""
        ])
    
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue().encode("utf-8-sig")]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=participants_event_{event_id}.csv"}
    )

@router.get("/banners")
def get_active_banners(user_id: int, user_group: Optional[str] = None, db: Session = Depends(get_db)):
    return DBRepository.get_active_banners(db, user_id)

@router.post("/banners/dismiss")
def dismiss_banner(payload: schemas.BannerDismiss, db: Session = Depends(get_db)):
    return DBRepository.dismiss_banner(db, payload.user_id, payload.event_id)

@router.post("/ai/parse-url")
async def ai_parse_external_event(payload: schemas.AIParseRequest):
    return {
        "title": "Спарсенный хакатон (Демо)",
        "description": f"Краткая выжимка ИИ по ссылке {payload.url}: призовой фонд, треки, дедлайны.",
        "deadline": "30 декабря"
    }

@router.post("/ai/generate-template")
async def ai_generate_event_block(payload: schemas.AIGenerateTextRequest):
    return {
        "generated_text": f"Структурированное описание мероприятия по запросу: {payload.keywords}"
    }
