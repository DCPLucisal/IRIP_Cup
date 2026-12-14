from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from core.database import Base

#все модели таблиц из бд 

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    role = Column(String, nullable=False) 
    group_or_dept = Column(String)
    email = Column(String)

    registrations = relationship("Registration", back_populates="user")


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    category = Column(String, nullable=False) 
    source_type = Column(String, nullable=False) 
    description = Column(Text)
    html_content = Column(Text, nullable=True) 
    deadline = Column(String)
    stages_list = Column(String, default="Регистрация,Отбор,Финал") 
    current_stage = Column(String, default="Регистрация")
    external_url = Column(String, nullable=True)
    is_banner = Column(Boolean, default=False)

    registrations = relationship("Registration", back_populates="event")


class Registration(Base):
    __tablename__ = "registrations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    event_id = Column(Integer, ForeignKey("events.id"))
    
    status = Column(String, default="registered")
    result_detail = Column(String, nullable=True)  
    progress_percent = Column(Integer, default=25) 
    certificate_url = Column(String, nullable=True)

    user = relationship("User", back_populates="registrations")
    event = relationship("Event", back_populates="registrations")


class DismissedBanner(Base):
    __tablename__ = "dismissed_banners"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    event_id = Column(Integer, ForeignKey("events.id"))
