from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from core.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    role = Column(String, nullable=False) # 'student', 'teacher', 'organizer'
    group_or_dept = Column(String)
    email = Column(String)

    registrations = relationship("Registration", back_populates="user")

class EventTemplate(Base):
    __tablename__ = "event_templates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    template_type = Column(String, nullable=False) # 'full_event' или 'single_block'
    category = Column(String, nullable=True)
    structure_json = Column(JSON, nullable=False) # Дерево вкладок, блоков, полей и стилей

class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    category = Column(String, nullable=False) # 'hackathon', 'olympiad', 'conference'
    source_type = Column(String, nullable=False) # 'university', 'external_ai'
    description = Column(Text)
    html_content = Column(Text, nullable=True)
    structure_json = Column(JSON, nullable=True) # JSON конструктора (вкладки, блоки, поля, стили)
    deadline = Column(String)
    stages_list = Column(String, default="Регистрация,Отбор,Финал")
    current_stage = Column(String, default="Регистрация")
    external_url = Column(String, nullable=True)
    is_banner = Column(Boolean, default=False)
    is_team_event = Column(Boolean, default=False)
    max_team_size = Column(Integer, default=1)
    target_groups = Column(JSON, default=lambda: ["ALL"]) 
    status = Column(String, default="published")
    event_date = Column(String, nullable=True)
    cover_url = Column(String, nullable=True)


    registrations = relationship("Registration", back_populates="event")

class Registration(Base):
    __tablename__ = "registrations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    event_id = Column(Integer, ForeignKey("events.id"))
    team_name = Column(String, nullable=True)
    external_team_info = Column(Text, nullable=True)
    phone = Column(String, nullable=True)
    email = Column(String, nullable=True)
    submissions_json = Column(JSON, nullable=True) 
    
    status = Column(String, default="registered")
    result_detail = Column(String, nullable=True)
    progress_percent = Column(Integer, default=25)
    certificate_url = Column(String, nullable=True)

    user = relationship("User", back_populates="registrations")
    event = relationship("Event", back_populates="registrations")
    members = relationship("TeamMember", back_populates="registration", cascade="all, delete-orphan")

class TeamMember(Base):
    __tablename__ = "team_members"

    id = Column(Integer, primary_key=True, index=True)
    registration_id = Column(Integer, ForeignKey("registrations.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    is_captain = Column(Boolean, default=False)
    
    invite_status = Column(String, default="invited")

    registration = relationship("Registration", back_populates="members")
    user = relationship("User")

class DismissedBanner(Base):
    __tablename__ = "dismissed_banners"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    event_id = Column(Integer, ForeignKey("events.id"))
