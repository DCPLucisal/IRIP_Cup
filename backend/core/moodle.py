"""Режим работы за Moodle.

Включается переменной окружения IRIP_MOODLE_SECRET. Пока она не задана, сервер работает как
обычный прототип. Когда задана:
  * любой запрос без заголовка X-IRIP-Secret с этим значением отклоняется (401), включая
    /certificates и /docs: обращаться к серверу может только плагин local_iripcup;
  * пользователи приходят из Moodle, тестовые профили не создаются.
"""
import hmac
import os

from dotenv import load_dotenv
from fastapi import Request
from fastapi.responses import JSONResponse

load_dotenv()

MOODLE_SECRET = os.getenv("IRIP_MOODLE_SECRET", "").strip()
MOODLE_MODE = bool(MOODLE_SECRET)
SECRET_HEADER = "X-IRIP-Secret"


async def require_moodle_secret(request: Request, call_next):
    given = request.headers.get(SECRET_HEADER, "")
    if not hmac.compare_digest(given.encode(), MOODLE_SECRET.encode()):
        return JSONResponse({"detail": "Неверный секрет Moodle"}, status_code=401)
    return await call_next(request)
