CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    role TEXT NOT NULL, 
    group_or_dept TEXT,
    email TEXT
);

CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    category TEXT NOT NULL, 
    source_type TEXT NOT NULL, 
    description TEXT,
    html_content TEXT,
    deadline TEXT,
    stages_list TEXT DEFAULT 'Регистрация,Отбор,Финал',
    current_stage TEXT DEFAULT 'Регистрация',
    external_url TEXT,
    is_banner INTEGER DEFAULT 0,
    is_team_event INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS registrations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    event_id INTEGER NOT NULL,
    team_name TEXT,
    external_team_info TEXT,  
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
    invite_status TEXT DEFAULT 'invited', 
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
(3, 'Петров Дмитрий Андреевич', 'organizer', 'СНО ИРИП / Оргкомитет', 'petrov@mirea.ru');

INSERT INTO events (id, title, category, source_type, description, deadline, stages_list, current_stage, external_url, is_banner) VALUES
(1, 'Кубок ИРИП по продуктовому программированию', 'hackathon', 'university', 'Разработка цифровых сервисов для решения практических задач РТУ МИРЭА.', '20 декабря', 'Регистрация,Отбор,Квалификация,Очная защита', 'Регистрация', NULL, 1),
(2, 'Олимпиада по высшей математике', 'olympiad', 'university', 'Внутривузовский отборочный тур среди студентов 1–3 курсов.', '24 декабря', 'Регистрация,Онлайн-тур,Итоги', 'Итоги', NULL, 0),
(3, 'Осенний кейс-чемпионат МИРЭА', 'hackathon', 'university', 'Решение реальных бизнес-кейсов от индустриальных партнеров кафедры.', '10 ноября', 'Регистрация,Чекпоинт,Финал', 'Финал', NULL, 0),
(4, 'Всероссийский AI-хакатон (AI-подборка)', 'hackathon', 'external_ai', 'Краткая выжимка ИИ: призовой фонд 1 млн ₽, треки по NLP и CV, онлайн-отбор.', '28 декабря', 'Внешний отбор,Финал', 'Внешний отбор', 'https://example.com', 0);

INSERT INTO registrations (user_id, event_id, status, result_detail, progress_percent, certificate_url) VALUES
(1, 1, 'registered', 'Заявка подана, ожидание старта', 25, NULL),
(1, 2, 'participant', '74/100 баллов (сертификат участника)', 100, '/certificates/cert_ivanov_math.pdf'),
(1, 3, 'winner', '2 место (призёр финала)', 100, '/certificates/diploma_ivanov_2place.pdf');
