import asyncio
import html
import logging
import os
from datetime import date
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import httpx

log = logging.getLogger("hackrus_parser")

# Лента «Ближайшие хакатоны» (feeduid из вашего JSON). Можно переопределить через env.
FEED_URL = os.getenv(
    "HACKRUS_FEED_URL",
    "https://feeds.tildacdn.com/api/getfeed/?feeduid=617755803461&size=16&getparts=true",
)
CONTACT = os.getenv("SCRAPER_CONTACT", "contact@example.com")
USER_AGENT = f"StudyEventsBot/1.0 (+{CONTACT})"
DELAY = float(os.getenv("REQUEST_DELAY", "1.0"))
MAX_PAGES = int(os.getenv("HACKRUS_MAX_PAGES", "10"))
STAGES = "Регистрация,Отбор,Финал"


def normalize_url(url: str) -> str:
    p = urlsplit(url.strip())
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/").lower(), "", ""))


def parse_date(value: str | None) -> str | None:
    """'2027-02-19 23:00' -> '2027-02-19'"""
    if not value:
        return None
    try:
        return date.fromisoformat(str(value).strip()[:10]).isoformat()
    except ValueError:
        return None


def guess_category(title: str, descr: str, tags: list[str]) -> str:
    text = f"{title} {descr} {' '.join(tags)}".lower()
    if "ctf" in text:
        return "ctf"
    if "олимпиад" in text:
        return "olympiad"
    if "конференц" in text:
        return "conference"
    return "hackathon"


def feed_page_url(base: str, page: int) -> str:
    """Подставляет номер страницы в slice, остальные параметры сохраняет."""
    p = urlsplit(base)
    query = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True) if k != "slice"]
    query.append(("slice", str(page)))
    return urlunsplit((p.scheme, p.netloc, p.path, urlencode(query), p.fragment))


async def fetch_feed_items(client: httpx.AsyncClient, base_url: str, max_pages: int) -> list[dict]:
    """Проходит страницы ленты по nextslice и возвращает нормализованные записи."""
    if not base_url.startswith(("http://", "https://")):
        raise RuntimeError(f"Адрес ленты должен начинаться с https://, сейчас: {base_url!r}")

    items: list[dict] = []
    page = 1
    for _ in range(max_pages):
        url = feed_page_url(base_url, page)
        r = await client.get(url)
        r.raise_for_status()
        data = r.json()
        posts = data.get("posts", [])
        log.info("Страница %d: записей %d, nextslice=%s", page, len(posts), data.get("nextslice"))

        for p in posts:
            items.append({
                "url": p.get("url", ""),
                "title": p.get("title", ""),
                "descr": p.get("descr", ""),
                "tags": [t.strip() for t in (p.get("parts") or "").split(",") if t.strip()],
                "date": parse_date(p.get("date")),
                "cover": p.get("image") or "",
            })

        nxt = data.get("nextslice")
        if not nxt:
            break
        page = nxt
        await asyncio.sleep(DELAY)
    return items


def to_event(item: dict) -> dict:
    title = html.unescape(item["title"]).strip()[:300]
    descr = html.unescape(item["descr"]).strip()[:500]
    return {
        "title": title,
        "category": guess_category(title, descr, item["tags"]),
        "source_type": "external",
        "description": descr,
        "event_date": item["date"],
        "deadline": None,
        "stages_list": STAGES,
        "external_url": item["url"],
        "cover_url": item["cover"],
        "tags": item["tags"],
        "is_team_event": True,
        "max_team_size": 5,
    }


async def get_actual_events(
    existing_urls: set[str] | None = None,
    max_pages: int = MAX_PAGES,
    skip_closed: bool = False,
) -> list[dict]:
    """Актуальные события: дата не раньше сегодня, без уже известных, по возрастанию даты."""
    known = {normalize_url(u) for u in (existing_urls or set()) if u}
    today = date.today().isoformat()

    async with httpx.AsyncClient(
        headers={"User-Agent": USER_AGENT}, timeout=20, follow_redirects=True
    ) as client:
        items = await fetch_feed_items(client, FEED_URL, max_pages)

    actual: list[dict] = []
    seen: set[str] = set()
    for item in items:
        if not item["url"] or not item["date"]:
            continue
        if item["date"] < today:
            continue
        if skip_closed and "Регистрация закрыта" in item["tags"]:
            continue
        key = normalize_url(item["url"])
        if key in known or key in seen:
            continue
        seen.add(key)
        actual.append(item)

    actual.sort(key=lambda i: i["date"])
    log.info("Всего записей: %d, актуальных: %d", len(items), len(actual))

    events = [to_event(i) for i in actual]
    return events  # обязательно возвращаем список