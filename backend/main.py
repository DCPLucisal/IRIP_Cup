import os
from fastapi.staticfiles import StaticFiles
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from core.database import engine, Base, SessionLocal
from models import models
from api.router import router as main_router

# Основной файл для работы FastAPI (точка входа)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="СДО РТУ МИРЭА — Модуль мероприятий (Кубок ИРИП)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def seed_data():
    db = SessionLocal()
    if db.query(models.User).count() == 0:
        users = [
            models.User(id=1, full_name="Иванов Алексей Сергеевич", role="student", group_or_dept="ИКБО-01-23", email="ivanov@edu.mirea.ru"),
            models.User(id=2, full_name="Смирнова Елена Викторовна", role="teacher", group_or_dept="Кафедра индустриального программирования", email="smirnova@mirea.ru"),
            models.User(id=3, full_name="Петров Дмитрий Андреевич", role="organizer", group_or_dept="СНО ИРИП / Оргкомитет", email="petrov@mirea.ru"),
            models.User(id=4, full_name="Козлова Мария Игоревна", role="student", group_or_dept="ИКБО-01-23", email="kozlova@edu.mirea.ru"),
            models.User(id=5, full_name="Соколов Артем Павлович", role="student", group_or_dept="ИКБО-02-23", email="sokolov@edu.mirea.ru"),
        ]

        templates = [
            models.EventTemplate(
                id=1,
                name="Хакатон (Регистрация + Декларация + Сдача решения)",
                template_type="full_event",
                category="hackathon",
                structure_json={
                    "tabs": [
                        {"id": "main", "title": "Курс", "blocks": [{"type": "header", "title": "Описание"}, {"type": "registration", "title": "Регистрация команды"}]},
                        {"id": "declaration", "title": "Декларация", "blocks": [{"type": "form", "title": "User Cases и стек"}]},
                        {"id": "submit", "title": "Сдача решения", "blocks": [{"type": "submission", "title": "Загрузка GitHub и презентации"}]}
                    ]
                }
            ),
            models.EventTemplate(
                id=2,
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

        events = [
            models.Event(
                id=1,
                title="Кубок ИРИП по продуктовому программированию",
                category="hackathon",
                source_type="university",
                description="Разработка цифровых сервисов для решения практических задач РТУ МИРЭА.",
                target_groups=["ИКБО", "ЭПБО", "ЭФБО"],
                deadline="20 декабря",
                stages_list="Регистрация,Отбор,Квалификация,Очная защита",
                current_stage="Регистрация",
                is_banner=True,
                is_team_event=True,
                max_team_size=6
            ),
            models.Event(
                id=2,
                title="Олимпиада по высшей математике",
                category="olympiad",
                source_type="university",
                description="Внутривузовский отборочный тур среди студентов 1–3 курсов.",
                target_groups=["ALL"],
                deadline="24 декабря",
                stages_list="Регистрация,Онлайн-тур,Итоги",
                current_stage="Итоги",
                is_banner=False,
                is_team_event=False,
                max_team_size=1
            ),
            models.Event(
                id=3,
                title="Осенний кейс-чемпионат МИРЭА",
                category="hackathon",
                source_type="university",
                description="Решение реальных бизнес-кейсов от индустриальных партнеров кафедры.",
                target_groups=["ALL"],
                deadline="10 ноября",
                stages_list="Регистрация,Чекпоинт,Финал",
                current_stage="Финал",
                is_banner=False,
                is_team_event=True,
                max_team_size=5
            ),
            models.Event(
                id=4,
                title="Всероссийский AI-хакатон (AI-подборка)",
                category="hackathon",
                source_type="external_ai",
                description="Краткая выжимка ИИ: призовой фонд 1 млн ₽, треки по NLP и CV, онлайн-отбор.",
                target_groups=["ALL"],
                deadline="28 декабря",
                stages_list="Внешний отбор,Финал",
                current_stage="Внешний отбор",
                external_url="https://example.com",
                is_banner=False,
                is_team_event=True,
                max_team_size=4
            )
        ]

        registrations = [
            models.Registration(
                id=1,
                user_id=1,
                event_id=1,
                team_name="Код ИРИП",
                phone="+7 (999) 123-45-67",
                email="ivanov@edu.mirea.ru",
                status="registered",
                result_detail="Заявка подана, ожидание старта",
                progress_percent=25,
                certificate_url=None
            ),
            models.Registration(
                id=2,
                user_id=1,
                event_id=2,
                phone="+7 (999) 123-45-67",
                email="ivanov@edu.mirea.ru",
                status="participant",
                result_detail="74/100 баллов (сертификат участника)",
                progress_percent=100,
                certificate_url="/certificates/cert_ivanov_math.pdf"
            ),
            models.Registration(
                id=3,
                user_id=1,
                event_id=3,
                team_name="МИРЭА Tech",
                phone="+7 (999) 123-45-67",
                email="ivanov@edu.mirea.ru",
                status="winner",
                result_detail="2 место (призёр финала)",
                progress_percent=100,
                certificate_url="/certificates/diploma_ivanov_2place.pdf"
            )
        ]

        team_members = [
            models.TeamMember(registration_id=1, user_id=1, is_captain=True, invite_status="accepted"),
            models.TeamMember(registration_id=1, user_id=4, is_captain=False, invite_status="invited"),
        ]

        db.add_all(users)
        db.add_all(templates)
        db.add_all(events)
        db.add_all(registrations)
        db.add_all(team_members)
        db.commit()
    db.close()

seed_data()

app.include_router(main_router)
os.makedirs("static/certificates", exist_ok=True)
app.mount("/certificates", StaticFiles(directory="static/certificates"), name="certificates")

app.include_router(main_router)