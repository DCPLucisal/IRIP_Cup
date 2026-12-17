from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List, Optional, Union
from services.ai_services.ai_parsing import parse_single_url, scrape_new_events, LLM_API_KEY, LLM_BASE_URL, LLM_MODEL
import httpx
import io
import csv

from core.database import get_db
from schemas import schemas
from services.db_services.repository import DBRepository
import json
import os
import uuid
from fastapi import UploadFile, File, Form
from services.cert_service.generator import generate_certificate_pdf



STATUS_DEFAULT_LABELS = {
    "winner": "Победитель",
    "prize_winner": "Призёр",
    "finalist": "Финалист",
    "participant": "Участник",
}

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
    include_drafts: Optional[bool] = False,
    db: Session = Depends(get_db)
):
    return DBRepository.get_all_events(db, category, source_type, user_group, include_drafts)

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
    DBRepository.dismiss_banner(db, payload.user_id, payload.event_id)
    return {"status": "ok"}


@router.post("/ai/parse-url", response_model=schemas.EventOut)
async def ai_parse_external_event(payload: schemas.AIParseRequest, db: Session = Depends(get_db)):
    try:
        event_data = await parse_single_url(payload.url)
        return DBRepository.create_event(db, event_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка парсинга: {str(e)}")

@router.post("/ai/scrape/{source}")
async def ai_scrape_source(source: str, db: Session = Depends(get_db)):
    existing = {e.external_url for e in DBRepository.get_all_events(db) if e.external_url}
    new_events = await scrape_new_events(source, existing)
    created = [DBRepository.create_event(db, item) for item in new_events]
    return {"status": "ok", "created_count": len(created), "events": created}

@router.post("/ai/generate-template")
async def ai_generate_event_block(payload: schemas.AIGenerateTextRequest):
    if not LLM_API_KEY:
        return {"generated_text": f"Официальное описание мероприятия: {payload.keywords}"}
    
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.post(
            f"{LLM_BASE_URL}/chat/completions",
            headers={"Authorization": f"Bearer {LLM_API_KEY}"},
            json={
                "model": LLM_MODEL,
                "messages": [
                    {"role": "system", "content": "Ты помощник организатора студенческих мероприятий РТУ МИРЭА. Напиши краткий, структурированный и официальный текст для карточки мероприятия или диплома."},
                    {"role": "user", "content": payload.keywords}
                ]
            }
        )
        r.raise_for_status()
        text = r.json()["choices"][0]["message"]["content"]
        return {"generated_text": text.strip()}

@router.post("/events/{event_id}/issue-certificates")
async def issue_event_certificates(
    event_id: int,
    blocks_json: str = Form(...),
    participants_json: str = Form("[]"),
    bg_file: Union[UploadFile, str, None] = File(None),
    csv_table: Union[UploadFile, str, None] = File(None),
    db: Session = Depends(get_db),
):
    event = DBRepository.get_event_by_id(db, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")

    try:
        blocks = json.loads(blocks_json)
        participants_payload = json.loads(participants_json)
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail=f"Некорректный формат JSON: {e}")

    bg_path = None
    if isinstance(bg_file, UploadFile) and bg_file.filename:
        os.makedirs("static/cert_templates", exist_ok=True)
        ext = os.path.splitext(bg_file.filename)[1] or ".png"
        bg_path = os.path.join("static/cert_templates", f"bg_{event_id}_{uuid.uuid4().hex[:6]}{ext}")
        with open(bg_path, "wb") as f:
            f.write(await bg_file.read())

    if isinstance(csv_table, UploadFile) and csv_table.filename:
        raw_bytes = await csv_table.read()
        text_content = raw_bytes.decode("utf-8-sig", errors="ignore")
        lines = text_content.splitlines()
        if lines:
            delimiter = ";" if ";" in lines[0] else ","
            reader = csv.DictReader(io.StringIO(text_content), delimiter=delimiter)

            all_regs = DBRepository.get_event_participants(db, event_id)
            participants_payload = []

            for row in reader:
                row_name = (row.get("full_name") or row.get("ФИО") or "").strip().lower()
                row_email = (row.get("email") or row.get("Email") or "").strip().lower()
                raw_status = (row.get("status") or row.get("Статус") or "participant").strip().lower()

                status_map = {
                    "победитель": "winner",
                    "winner": "winner",
                    "призер": "prize_winner",
                    "призёр": "prize_winner",
                    "prize_winner": "prize_winner",
                    "финалист": "finalist",
                    "finalist": "finalist",
                    "участник": "participant",
                    "participant": "participant",
                }
                norm_status = status_map.get(raw_status, "participant")
                detail = (row.get("result_detail") or row.get("Результат") or STATUS_DEFAULT_LABELS[norm_status]).strip()

                for reg in all_regs:
                    u_name = (reg.user.full_name if reg.user else "").strip().lower()
                    u_email = (reg.user.email if reg.user else "").strip().lower()
                    if (row_email and row_email == u_email) or (row_name and row_name == u_name):
                        participants_payload.append({
                            "id": reg.id,
                            "status": norm_status,
                            "result_detail": detail,
                        })
                        break

    certs_output_dir = "static/certificates"
    issued_items = []
    all_regs = DBRepository.get_event_participants(db, event_id)

    for item in participants_payload:
        reg_id = item.get("id")
        status = item.get("status", "participant")
        result_detail = item.get("result_detail") or STATUS_DEFAULT_LABELS.get(status, "Участник")

        reg = next((r for r in all_regs if r.id == reg_id), None)
        if not reg or not reg.user:
            continue

        ctx = {
            "user_id": reg.user.id,
            "full_name": reg.user.full_name,
            "group": reg.user.group_or_dept or "",
            "team_name": reg.team_name or "Индивидуальное участие",
            "event_title": event.title,
            "result_detail": result_detail,
        }
        filename, _ = generate_certificate_pdf(certs_output_dir, blocks, ctx, bg_path)
        cert_url = f"/certificates/{filename}"

        member_certs = {}
        for member in reg.members:
            if member.user_id != reg.user_id and member.user:
                m_ctx = {
                    "user_id": member.user.id,
                    "full_name": member.user.full_name,
                    "group": member.user.group_or_dept or "",
                    "team_name": reg.team_name or "",
                    "event_title": event.title,
                    "result_detail": result_detail,
                }
                m_file, _ = generate_certificate_pdf(certs_output_dir, blocks, m_ctx, bg_path)
                member_certs[member.user_id] = f"/certificates/{m_file}"

        issued_items.append({
            "reg_id": reg.id,
            "status": status,
            "result_detail": result_detail,
            "certificate_url": cert_url,
            "member_certs": member_certs,
        })

    DBRepository.issue_certificates_for_event(db, event_id, issued_items)

    return {
        "status": "ok",
        "issued_count": len(issued_items),
        "items": issued_items,
    }




@router.get("/users/{user_id}/certificates")
def get_user_certificates(user_id: int, db: Session = Depends(get_db)):
    regs = DBRepository.get_user_registrations(db, user_id)
    return [
        {
            "registration_id": r.id,
            "event_id": r.event_id,
            "event_title": r.event.title if r.event else "Мероприятие",
            "category": r.event.category if r.event else "hackathon",
            "team_name": r.team_name,
            "status": r.status,
            "result_detail": r.result_detail,
            "certificate_url": r.certificate_url,
        }
        for r in regs
        if r.certificate_url
    ]

@router.patch("/events/{event_id}", response_model=schemas.EventOut)
def update_event(event_id: int, event_data: dict, db: Session = Depends(get_db)):
    updated = DBRepository.update_event(db, event_id, event_data)
    if not updated:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    return updated


import base64
import hashlib
import hmac
import time

@router.post("/auth/moodle-sso")
def verify_moodle_sso_token(payload: schemas.MoodleSSORequest, db: Session = Depends(get_db)):
    """
    Проверяет криптографическую подпись (HMAC-SHA256) и срок жизни JWT-токена,
    сформированного PHP-плагином Moodle (local_mirea_events).
    """
    parts = payload.token.strip().split(".")
    if len(parts) != 3:
        raise HTTPException(status_code=401, detail="Некорректный формат JWT-токена Moodle")

    header_b64, body_b64, sig_b64 = parts
    secret = os.getenv("MOODLE_JWT_SECRET", "mirea-sdo-moodle-bridge-secret-2026").encode("utf-8")

    # Проверяем подпись HMAC-SHA256 (защита от подделки роли и профиля)
    expected_sig = hmac.new(secret, f"{header_b64}.{body_b64}".encode("utf-8"), hashlib.sha256).digest()
    expected_sig_b64 = base64.urlsafe_b64encode(expected_sig).rstrip(b"=").decode("utf-8")

    if not hmac.compare_digest(sig_b64, expected_sig_b64):
        raise HTTPException(status_code=401, detail="Недействительная цифровая подпись токена Moodle")

    # Декодируем данные пользователя из payload
    padded_body = body_b64 + "=" * (-len(body_b64) % 4)
    try:
        user_claims = json.loads(base64.urlsafe_b64decode(padded_body).decode("utf-8"))
    except Exception:
        raise HTTPException(status_code=400, detail="Ошибка декодирования данных токена")

    # Проверяем срок действия токена (защита от перехвата и повторного использования)
    if user_claims.get("exp", 0) < int(time.time()):
        raise HTTPException(status_code=401, detail="Срок действия токена Moodle истёк")

    # Ищем пользователя в БД по email или создаём профиль из данных Moodle
    email = user_claims.get("email")
    user = db.query(models.User).filter(models.User.email == email).first() if email else None

    if not user:
        user = models.User(
            full_name=user_claims.get("full_name", "Пользователь СДО"),
            role=user_claims.get("role", "student"),
            group_or_dept=user_claims.get("group") or None,
            email=email,
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    return {
        "status": "authenticated",
        "source": "moodle_php_bridge",
        "user": {
            "id": user.id,
            "full_name": user.full_name,
            "role": user.role,
            "group_or_dept": user.group_or_dept,
            "email": user.email,
        },
    }
