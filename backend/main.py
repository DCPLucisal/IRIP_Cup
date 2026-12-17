import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from core.database import engine, Base, SessionLocal
from core.moodle import MOODLE_MODE, require_moodle_secret
from models import models
from api.router import router as main_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="СДО РТУ МИРЭА — Модуль мероприятий (Кубок ИРИП)")

os.makedirs("static/certificates", exist_ok=True)
app.mount("/certificates", StaticFiles(directory="static/certificates"), name="certificates")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if MOODLE_MODE:
    app.middleware("http")(require_moodle_secret)


def seed_data():
    db = SessionLocal()
    if db.query(models.EventTemplate).count() == 0:
        users = [
            models.User(
                id=1,
                full_name="Иванов Алексей Сергеевич",
                role="student",
                group_or_dept="ИКБО-01-23",
                email="ivanov@edu.mirea.ru"
            ),
            models.User(
                id=2,
                full_name="Козлова Мария Игоревна",
                role="student",
                group_or_dept="ИКБО-01-23",
                email="kozlova@edu.mirea.ru"
            ),
            models.User(
                id=3,
                full_name="Соколов Артем Павлович",
                role="student",
                group_or_dept="ИКБО-02-23",
                email="sokolov@edu.mirea.ru"
            ),
            models.User(
                id=4,
                full_name="Смирнова Елена Викторовна",
                role="teacher",
                group_or_dept="Кафедра индустриального программирования",
                email="smirnova@mirea.ru"
            ),
            models.User(
                id=5,
                full_name="Петров Дмитрий Андреевич",
                role="organizer",
                group_or_dept="СНО ИРИП / Оргкомитет",
                email="petrov@mirea.ru"
            ),
        ]

        templates = [
            models.EventTemplate(
                name="Хакатон (Регистрация + Декларация + Сдача решения)",
                template_type="full_event",
                category="hackathon",
                structure_json={
                    "tabs": [
                        {
                            "id": "main",
                            "title": "Курс",
                            "blocks": [
                                {"type": "header", "title": "Описание"},
                                {"type": "registration", "title": "Регистрация команды"}
                            ]
                        },
                        {
                            "id": "declaration",
                            "title": "Декларация",
                            "blocks": [
                                {"type": "form", "title": "User Cases и стек"}
                            ]
                        },
                        {
                            "id": "submit",
                            "title": "Сдача решения",
                            "blocks": [
                                {"type": "submission", "title": "Загрузка GitHub и презентации"}
                            ]
                        }
                    ]
                }
            ),
            models.EventTemplate(
                name="Блок: Декларация проекта (User Cases)",
                template_type="single_block",
                category="hackathon",
                structure_json={
                    "type": "form",
                    "title": "Декларация проекта",
                    "fields": [
                        {"key": "user_cases", "label": "User Cases", "type": "textarea"},
                        {"key": "ai_tools", "label": "ИИ-инструменты", "type": "text"}
                    ]
                }
            )
        ]

        if not MOODLE_MODE:
            db.add_all(users)
        db.add_all(templates)
        db.commit()
    db.close()


seed_data()

app.include_router(main_router)

if MOODLE_MODE:
    from api.moodle import router as moodle_router

    app.include_router(moodle_router)

