import asyncio
import json
import logging
import os
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from urllib.parse import urlsplit, urlunsplit

import httpx
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from pydantic import BaseModel, Field, field_validator

load_dotenv()
log = logging.getLogger("events_parser")

LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://openai.com").rstrip("/")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
LLM_JSON_MODE = os.getenv("LLM_JSON_MODE", "schema")

CONTACT = os.getenv("SCRAPER_CONTACT", "contact@example.com")
USER_AGENT = f"StudyEventsBot/1.0 (+{CONTACT})"
REQUEST_DELAY = float(os.getenv("REQUEST_DELAY", "0.5"))
MAX_NEW_PER_RUN = int(os.getenv("MAX_NEW_PER_RUN", "4"))
MAX_TEXT_CHARS = int(os.getenv("MAX_TEXT_CHARS", "7000"))

CATEGORIES = ["хакатон", "олимпиада", "конференция", "интенсив", "другое"]

def normalize_url(url: str) -> str:
    p = urlsplit(url.strip())
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/").lower(), "", ""))

def clean_date(value: str | None) -> str | None:
    if not value:
        return None
    try:
        d = date.fromisoformat(str(value).strip()[:10])
        if not (date.today() - timedelta(days=3650) <= d <= date.today() + timedelta(days=1095)):
            return None
        return d.isoformat()
    except ValueError:
        return None

class ScrapeError(Exception):
    pass

class UrlNotAllowed(ScrapeError):
    pass

class ScrapeBlocked(ScrapeError):
    pass

@dataclass
class RawEvent:
    source: str
    url: str
    title: str
    og_description: str
    text: str
    lastmod: str | None
    jsonld: dict | None = None
    stages_list: str = "Регистрация,Отбор,Финал"
    structure_json: dict | list | None = None
    deadline: str | None = None

def parse_robots(text: str) -> list[re.Pattern]:
    patterns: list[re.Pattern] = []
    agents: list[str] = []
    seen_rule = False
    for line in text.splitlines():
        line = line.split("#")[0].strip()
        if ":" not in line:
            continue
        key, value = (x.strip() for x in line.split(":", 1))
        key = key.lower()
        if key == "user-agent":
            if seen_rule:
                agents, seen_rule = [], False
            agents.append(value.lower())
        elif key in ("allow", "disallow"):
            seen_rule = True
            if key == "disallow" and value and "*" in agents:
                anchored = value.endswith("$")
                body = re.escape(value.rstrip("$")).replace(r"\*", ".*")
                patterns.append(re.compile("^" + body + ("$" if anchored else "")))
    return patterns

class BaseScraper(ABC):
    source: str
    site_name: str
    base_url: str
    sitemap_url: str
    probe_path: str
    content_selector = "main"
    junk_tags = ["script", "style", "noscript", "nav", "header", "footer", "svg", "form", "iframe"]
    delay = REQUEST_DELAY

    def __init__(self) -> None:
        self.client: httpx.AsyncClient | None = None
        self.rules: list[re.Pattern] = []
        self._last_request = 0.0

    async def __aenter__(self):
        self.client = httpx.AsyncClient(headers={"User-Agent": USER_AGENT}, timeout=20, follow_redirects=True)
        return self

    async def __aexit__(self, *exc):
        await self.client.aclose()

    @abstractmethod
    def is_event_url(self, url: str) -> bool:
        pass

    def allowed(self, url: str) -> bool:
        p = urlsplit(url)
        if p.netloc != urlsplit(self.base_url).netloc:
            return False
        target = p.path + (f"?{p.query}" if p.query else "")
        return not any(r.match(target) for r in self.rules)

    async def check_robots(self) -> None:
        r = None
        for attempt in range(3):
            try:
                r = await self.client.get(self.base_url + "/robots.txt")
                if r.status_code in (401, 403):
                    raise ScrapeBlocked(f"robots.txt запретил доступ: HTTP {r.status_code}")
                r.raise_for_status()
                break
            except ScrapeBlocked:
                raise
            except httpx.HTTPError as e:
                if attempt == 2:
                    log.warning("robots.txt недоступен (%s), продолжаем с задержкой", e)
                    return
                await asyncio.sleep(2.0 * (attempt + 1))

        self.rules = parse_robots(r.text)
        for probe in (self.base_url + self.probe_path, self.sitemap_url):
            if not self.allowed(probe):
                raise ScrapeBlocked(f"robots.txt запрещает {probe}")

    async def get(self, url: str) -> str:
        if not self.allowed(url):
            raise UrlNotAllowed(url)
        loop = asyncio.get_running_loop()
        last_err = ""
        for attempt in range(3):
            wait = self.delay - (loop.time() - self._last_request)
            if wait > 0:
                await asyncio.sleep(wait)
            self._last_request = loop.time()
            try:
                r = await self.client.get(url)
                if r.status_code == 429 or r.status_code >= 500:
                    last_err = f"HTTP {r.status_code}"
                    await asyncio.sleep(2 ** (attempt + 2))
                    continue
                r.raise_for_status()
                return r.text
            except httpx.HTTPStatusError as e:
                raise ScrapeError(f"HTTP {e.response.status_code}: {url}")
            except httpx.TransportError as e:
                last_err = str(e)
                await asyncio.sleep(2 ** attempt)
        raise ScrapeError(f"{url}: {last_err}")

    async def list_urls(self) -> list[tuple[str, str | None]]:
        found: dict[str, str | None] = {}
        queue = [(self.sitemap_url, 0)]
        while queue:
            loc, depth = queue.pop()
            soup = BeautifulSoup(await self.get(loc), "html.parser")
            for sm in soup.find_all("sitemap"):
                sub = sm.find("loc")
                if sub and depth < 2:
                    queue.append((sub.text.strip(), depth + 1))
            for u in soup.find_all("url"):
                loc_tag = u.find("loc")
                if not loc_tag:
                    continue
                url = normalize_url(loc_tag.text)
                if self.is_event_url(url):
                    lm = u.find("lastmod")
                    found[url] = lm.text.strip() if lm else None
        return sorted(found.items(), key=lambda kv: kv[1] or "", reverse=True)

    async def fetch_event(self, url: str, lastmod: str | None = None) -> RawEvent:
        return self.parse(url, await self.get(url), lastmod)

    def parse(self, url: str, html: str, lastmod: str | None) -> RawEvent:
        soup = BeautifulSoup(html, "html.parser")
        def meta(prop: str) -> str:
            tag = soup.find("meta", attrs={"property": prop}) or soup.find("meta", attrs={"name": prop})
            return (tag.get("content") or "").strip() if tag else ""

        jsonld = self._find_jsonld_event(soup)
        title = meta("og:title") or (jsonld or {}).get("name") or (soup.h1.get_text(strip=True) if soup.h1 else "")
        if not title:
            raise ScrapeError(f"не найден заголовок: {url}")
        root = soup.select_one(self.content_selector) or soup.body or soup
        for tag in root.find_all(self.junk_tags):
            tag.decompose()
        text = re.sub(r"\n{2,}", "\n", root.get_text("\n", strip=True))[:MAX_TEXT_CHARS]
        return RawEvent(self.source, url, title.strip(), meta("og:description"), text, lastmod, jsonld)

    @staticmethod
    def _find_jsonld_event(soup: BeautifulSoup) -> dict | None:
        for tag in soup.find_all("script", type="application/ld+json"):
            try:
                data = json.loads(tag.string or "")
            except ValueError:
                continue
            items = data if isinstance(data, list) else [data]
            for item in items:
                if isinstance(item, dict) and "Event" in str(item.get("@type", "")):
                    return item
        return None

class CodenrockScraper(BaseScraper):
    source = "codenrock"
    site_name = "Codenrock"
    base_url = "https://codenrock.com"
    sitemap_url = "https://codenrock.com/sitemap.xml"
    probe_path = "/contests"
    content_selector = "main"

    def is_event_url(self, url: str) -> bool:
        p = urlsplit(url)
        parts = [x for x in p.path.split("/") if x]
        return p.netloc.endswith("codenrock.com") and (
        (len(parts) == 2 and parts[0] == "contests")
        or (len(parts) == 3 and parts[1] == "contests")
)


    def parse(self, url: str, html: str, lastmod: str | None) -> RawEvent:
        soup = BeautifulSoup(html, "html.parser")
        raw = super().parse(url, html, lastmod)
        next_data = soup.find("script", id="__NEXT_DATA__")
        if next_data and next_data.string:
            try:
                data = json.loads(next_data.string)
                stack = [data]
                while stack:
                    curr = stack.pop()
                    if isinstance(curr, dict) and isinstance(curr.get("stages"), list):
                        stages = sorted(curr["stages"], key=lambda x: x.get("order", 0))
                        names = [s.get("name", "").strip() for s in stages if s.get("name") and not s.get("isHidden")]
                        if names:
                            raw.stages_list = ",".join(names)
                        break
                    elif isinstance(curr, dict):
                        stack.extend(curr.values())
                    elif isinstance(curr, list):
                        stack.extend(curr)
            except Exception:
                pass
        return raw

SCRAPERS: dict[str, type[BaseScraper]] = {c.source: c for c in (CodenrockScraper,)}

class AIError(Exception):
    pass

class AIResult(BaseModel):
    summary: str
    partners: list[str] = Field(default_factory=list)
    event_date: str | None = None
    registration_deadline: str | None = None
    category: str = "другое"

    @field_validator("summary")
    @classmethod
    def _summary(cls, v: str) -> str:
        return v.strip()[:600]

    @field_validator("event_date", "registration_deadline")
    @classmethod
    def _dates(cls, v: str | None) -> str | None:
        return clean_date(v)

    @field_validator("category")
    @classmethod
    def _category(cls, v: str) -> str:
        v = v.strip().lower()
        return v if v in CATEGORIES else "другое"


async def ai_process(title: str, snippet: str, text: str) -> AIResult:
    if not LLM_API_KEY:
        raise AIError("LLM_API_KEY не задан")
    body = "\n".join(x for x in (title, snippet, text) if x)[:MAX_TEXT_CHARS]
    payload = {
        "model": LLM_MODEL,
        "temperature": 0.1,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Извлеки данные о мероприятии в JSON: summary (2-3 предложения по-русски), "
                    "partners (список компаний), event_date (YYYY-MM-DD или null), "
                    f"registration_deadline (YYYY-MM-DD или null), category (одно из {CATEGORIES})."
                )
            },
            {"role": "user", "content": body}
        ],
        "response_format": {"type": "json_object"},
    }
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(
            f"{LLM_BASE_URL}/chat/completions",
            json=payload,
            headers={"Authorization": f"Bearer {LLM_API_KEY}"}
        )
        r.raise_for_status()
    content = r.json()["choices"][0]["message"]["content"]
    return AIResult.model_validate(json.loads(content))


async def parse_single_url(url: str) -> dict:
    """Парсит одну конкретную ссылку (для кнопки в конструкторе/модерации) и возвращает словарь для EventCreate"""
    scraper = CodenrockScraper()
    async with scraper:
        raw = await scraper.fetch_event(url)
        try:
            ai = await ai_process(raw.title, raw.og_description, raw.text)
            summary = ai.summary
            deadline = ai.registration_deadline or ai.event_date
            category = "hackathon" if ai.category == "хакатон" else ("olympiad" if ai.category == "олимпиада" else "conference")
        except Exception:
            summary = raw.og_description[:500] or raw.text[:300]
            deadline = raw.deadline
            category = "hackathon"

    return {
        "title": raw.title[:300],
        "category": category,
        "source_type": "external_ai",
        "description": summary,
        "deadline": deadline,
        "stages_list": raw.stages_list,
        "external_url": raw.url,
        "is_team_event": True,
        "max_team_size": 5
    }


async def scrape_new_events(source: str, existing_urls: set[str]) -> list[dict]:
    """Собирает новые события с сайта, пропуская already existing_urls (передаются из роутера)"""
    if source == "all":
        all_results = list()
        for src in SCRAPERS.keys():
            all_results.extend(await scrape_new_events(src, existing_urls))
        return all_results

    if source not in SCRAPERS:
        raise ValueError(f"Неизвестный источник: {source}")

    norm_existing = {normalize_url(u) for u in existing_urls if u}
    results = list()
    scraper_cls = SCRAPERS.get(source)
    async with scraper_cls() as scraper:
        await scraper.check_robots()
        items = await scraper.list_urls()
        new_items = [(u, lm) for u, lm in items if normalize_url(u) not in norm_existing]

        for url, lastmod in new_items[:MAX_NEW_PER_RUN]:
            try:
                raw = await scraper.fetch_event(url, lastmod)
                try:
                    ai = await ai_process(raw.title, raw.og_description, raw.text)
                    summary = ai.summary
                    deadline = ai.registration_deadline or ai.event_date
                except Exception:
                    summary = raw.og_description[:500] or raw.text[:300]
                    deadline = None

                results.append({
                    "title": raw.title[:300],
                    "category": "hackathon",
                    "source_type": "external_ai",
                    "description": summary,
                    "deadline": deadline,
                    "stages_list": raw.stages_list,
                    "external_url": raw.url,
                    "is_team_event": True,
                    "max_team_size": 5
                })
            except Exception as e:
                log.warning("Ошибка парсинга %s: %s", url, e)
    return results
