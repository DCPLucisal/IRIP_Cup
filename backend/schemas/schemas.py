
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import re
from pydantic import field_validator


class UserOut(BaseModel):
    id: int
    full_name: str
    role: str
    group_or_dept: Optional[str] = None
    email: Optional[str] = None

    class Config:
        from_attributes = True

class InviteRespond(BaseModel):
    accept: bool 


class TemplateCreate(BaseModel):
    name: str
    template_type: str 
    category: Optional[str] = None
    structure_json: Dict[str, Any]

class TemplateOut(TemplateCreate):
    id: int

    class Config:
        from_attributes = True


class EventCreate(BaseModel):
    title: str
    category: str 
    source_type: str = "university" 
    description: Optional[str] = None
    html_content: Optional[str] = None
    structure_json: Optional[Dict[str, Any]] = None
    target_groups: List[str] = Field(default_factory=lambda: ["ALL"]) 
    deadline: Optional[str] = None
    stages_list: str = "Регистрация,Отбор,Финал"
    current_stage: str = "Регистрация"
    external_url: Optional[str] = None
    is_banner: bool = False
    is_team_event: bool = False
    max_team_size: int = 1
    status: str = "published"
    

class EventOut(EventCreate):
    id: int
    structure_json: Optional[Any] = None
    status: str = "published"

    class Config:
        from_attributes = True


class RegistrationCreate(BaseModel):
    user_id: int
    event_id: int
    team_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    invited_user_ids: Optional[List[int]] = None
    external_team_info: Optional[str] = None     
    submissions_json: Optional[Dict[str, Any]] = None 

class SubmissionUpdate(BaseModel):
    submissions_json: Dict[str, Any]

class StageUpdate(BaseModel):
    status: str # 'registered', 'participant', 'finalist', 'winner'
    result_detail: str 
    progress_percent: int 
    certificate_url: Optional[str] = None


class BannerDismiss(BaseModel):
    user_id: int
    event_id: int

class AIParseRequest(BaseModel):
    url: str 

class AIGenerateTextRequest(BaseModel):
    keywords: str 



def strip_html(text: str | None) -> str | None:
    if not text:
        return text
    # Вырезаем любые HTML-теги (<script>, <iframe> и т.д.) до сохранения в БД
    return re.sub(r"<[^>]*?>", "", text).strip()

class EventCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=250)
    category: str = Field(..., max_length=50)
    source_type: str = Field(default="university", max_length=30)
    description: Optional[str] = Field(default=None, max_length=3000)
    # ... остальные поля без изменений

    @field_validator("title", "description")
    @classmethod
    def clean_text_fields(cls, v: Optional[str]) -> Optional[str]:
        return strip_html(v)

class MoodleSSORequest(BaseModel):
    token: str
