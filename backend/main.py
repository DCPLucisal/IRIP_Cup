from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session, joinedload
from core.database import engine, Base, SessionLocal, get_db
from models import models

#основной файл для работы FastApi (точка входа)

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
        ]
        events = [
            models.Event(
                id=1,
                title="Кубок ИРИП по продуктовому программированию",
                category="hackathon",
                source_type="university",
                description="Разработка цифровых сервисов для решения практических задач РТУ МИРЭА.",
                deadline="20 декабря",
                stages_list="Регистрация,Отбор,Квалификация,Очная защита",
                current_stage="Регистрация",
                is_banner=True
            ),
            models.Event(
                id=2,
                title="Олимпиада по высшей математике",
                category="olympiad",
                source_type="university",
                description="Внутривузовский отборочный тур среди студентов 1–3 курсов.",
                deadline="24 декабря",
                stages_list="Регистрация,Онлайн-тур,Итоги",
                current_stage="Итоги",
                is_banner=False
            ),
            models.Event(
                id=3,
                title="Осенний кейс-чемпионат МИРЭА",
                category="hackathon",
                source_type="university",
                description="Решение реальных бизнес-кейсов от индустриальных партнеров кафедры.",
                deadline="10 ноября",
                stages_list="Регистрация,Чекпоинт,Финал",
                current_stage="Финал",
                is_banner=False
            ),
            models.Event(
                id=4,
                title="Всероссийский AI-хакатон (AI-подборка)",
                category="hackathon",
                source_type="external_ai",
                description="Краткая выжимка ИИ: призовой фонд 1 млн ₽, треки по NLP и CV, онлайн-отбор.",
                deadline="28 декабря",
                stages_list="Внешний отбор,Финал",
                current_stage="Внешний отбор",
                external_url="https://example.com",
                is_banner=False
            )
        ]
        registrations = [
            models.Registration(
                user_id=1,
                event_id=1,
                status="registered",
                result_detail="Заявка подана, ожидание старта",
                progress_percent=25,
                certificate_url=None
            ),
            models.Registration(
                user_id=1,
                event_id=2,
                status="participant",
                result_detail="74/100 баллов (сертификат участника)",
                progress_percent=100,
                certificate_url="/certificates/cert_ivanov_math.pdf"
            ),
            models.Registration(
                user_id=1,
                event_id=3,
                status="winner",
                result_detail="2 место (призёр финала)",
                progress_percent=100,
                certificate_url="/certificates/diploma_ivanov_2place.pdf"
            )
        ]
        db.add_all(users)
        db.add_all(events)
        db.add_all(registrations)
        db.commit()
    db.close()

seed_data()

@app.get("/api/users")
def get_users(db: Session = Depends(get_db)):
    return db.query(models.User).all()

@app.get("/api/events")
def get_events(db: Session = Depends(get_db)):
    return db.query(models.Event).all()

@app.get("/api/users/{user_id}/registrations")
def get_user_registrations(user_id: int, db: Session = Depends(get_db)):
    return (
        db.query(models.Registration)
        .options(joinedload(models.Registration.event))
        .filter(models.Registration.user_id == user_id)
        .all()
    )
