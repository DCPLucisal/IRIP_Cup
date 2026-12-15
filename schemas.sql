CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    role TEXT NOT NULL, -- 'student', 'teacher', 'organizer'
    group_or_dept TEXT,
    email TEXT
);

CREATE TABLE IF NOT EXISTS event_templates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    template_type TEXT NOT NULL, -- 'full_event' (всё мероприятие) или 'single_block' (отдельный блок)
    category TEXT,
    structure_json TEXT NOT NULL -- JSON-структура вкладок, блоков, полей и стилей
);

CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    category TEXT NOT NULL, 
    source_type TEXT NOT NULL, 
    description TEXT,
    html_content TEXT,
    structure_json TEXT, -- JSON конструктора: вкладки, блоки, поля и настройки стиля (ползунки/CSS)
    deadline TEXT,
    stages_list TEXT DEFAULT 'Регистрация,Отбор,Финал',
    current_stage TEXT DEFAULT 'Регистрация',
    external_url TEXT,
    is_banner INTEGER DEFAULT 0,
    is_team_event INTEGER DEFAULT 0,
    max_team_size INTEGER DEFAULT 1,
    target_groups TEXT DEFAULT '["ALL"]'
);

CREATE TABLE IF NOT EXISTS registrations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    event_id INTEGER NOT NULL,
    team_name TEXT,
    external_team_info TEXT,
    phone TEXT,               -- основной телефон (в колонку БД)
    email TEXT,               -- основная почта (в колонку БД)
    submissions_json TEXT,    -- JSON с ответами на доп. поля регистрации, декларацией и сдачей решения
    status TEXT DEFAULT 'registered',
    result_detail TEXT,
    progress_percent INTEGER DEFAULT 25,
    certificate_url TEXT,
    FOREIGN KEY (user_id) REFERENCES users (id),
    FOREIGN KEY (event_id) REFERENCES events (id)
);

CREATE TABLE IF NOT EXISTS team_members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    registration_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    is_captain INTEGER DEFAULT 0,
    invite_status TEXT DEFAULT 'invited', -- 'invited', 'accepted', 'declined'
    FOREIGN KEY (registration_id) REFERENCES registrations (id),
    FOREIGN KEY (user_id) REFERENCES users (id)
);

CREATE TABLE IF NOT EXISTS dismissed_banners (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    event_id INTEGER NOT NULL
);


INSERT INTO users (id, full_name, role, group_or_dept, email) VALUES
(1, 'Иванов Алексей Сергеевич', 'student', 'ИКБО-01-23', 'ivanov@edu.mirea.ru'),
(2, 'Смирнова Елена Викторовна', 'teacher', 'Кафедра индустриального программирования', 'smirnova@mirea.ru'),
(3, 'Петров Дмитрий Андреевич', 'organizer', 'СНО ИРИП / Оргкомитет', 'petrov@mirea.ru'),
(4, 'Козлова Мария Игоревна', 'student', 'ИКБО-01-23', 'kozlova@edu.mirea.ru'),
(5, 'Соколов Артем Павлович', 'student', 'ИКБО-02-23', 'sokolov@edu.mirea.ru');

INSERT INTO event_templates (id, name, template_type, category, structure_json) VALUES
(1, 'Хакатон (Регистрация + Декларация + Сдача решения)', 'full_event', 'hackathon', '{"tabs":[{"id":"main","title":"Курс","blocks":[{"type":"header","title":"Описание"},{"type":"registration","title":"Регистрация команды"}]},{"id":"declaration","title":"Декларация","blocks":[{"type":"form","title":"User Cases и стек"}]},{"id":"submit","title":"Сдача решения","blocks":[{"type":"submission","title":"Загрузка GitHub и презентации"}]}]}'),
(2, 'Олимпиада (Одиночная регистрация + Итоги)', 'full_event', 'olympiad', '{"tabs":[{"id":"main","title":"Курс","blocks":[{"type":"header","title":"Правила олимпиады"},{"type":"registration","title":"Запись на тур"}]}]}'),
(3, 'Блок: Декларация проекта (User Cases)', 'single_block', 'hackathon', '{"type":"form","title":"Декларация проекта","fields":[{"key":"user_cases","label":"User Cases","type":"textarea"},{"key":"ai_tools","label":"ИИ-инструменты","type":"text"}]}');

INSERT INTO events (id, title, category, source_type, description, deadline, stages_list, current_stage, external_url, is_banner, is_team_event, max_team_size) VALUES
(1, 'Кубок ИРИП по продуктовому программированию', 'hackathon', 'university', 'Разработка цифровых сервисов для решения практических задач РТУ МИРЭА.', '20 декабря', 'Регистрация,Отбор,Квалификация,Очная защита', 'Регистрация', NULL, 1, 1, 6),
(2, 'Олимпиада по высшей математике', 'olympiad', 'university', 'Внутривузовский отборочный тур среди студентов 1–3 курсов.', '24 декабря', 'Регистрация,Онлайн-тур,Итоги', 'Итоги', NULL, 0, 0, 1),
(3, 'Осенний кейс-чемпионат МИРЭА', 'hackathon', 'university', 'Решение реальных бизнес-кейсов от индустриальных партнеров кафедры.', '10 ноября', 'Регистрация,Чекпоинт,Финал', 'Финал', NULL, 0, 1, 5),
(4, 'Всероссийский AI-хакатон (AI-подборка)', 'hackathon', 'external_ai', 'Краткая выжимка ИИ: призовой фонд 1 млн ₽, треки по NLP и CV, онлайн-отбор.', '28 декабря', 'Внешний отбор,Финал', 'Внешний отбор', 'https://example.com', 0, 1, 4);

INSERT INTO registrations (id, user_id, event_id, team_name, phone, email, status, result_detail, progress_percent, certificate_url) VALUES
(1, 1, 1, 'Код ИРИП', '+7 (999) 123-45-67', 'ivanov@edu.mirea.ru', 'registered', 'Заявка подана, ожидание старта', 25, NULL),
(2, 1, 2, NULL, '+7 (999) 123-45-67', 'ivanov@edu.mirea.ru', 'participant', '74/100 баллов (сертификат участника)', 100, '/certificates/cert_ivanov_math.pdf'),
(3, 1, 3, 'МИРЭА Tech', '+7 (999) 123-45-67', 'ivanov@edu.mirea.ru', 'winner', '2 место (призёр финала)', 100, '/certificates/diploma_ivanov_2place.pdf');

INSERT INTO team_members (registration_id, user_id, is_captain, invite_status) VALUES
(1, 1, 1, 'accepted'),
(1, 4, 0, 'invited');
