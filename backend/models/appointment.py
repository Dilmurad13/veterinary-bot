"""
Модель записи на прием к ветеринару.
"""

from datetime import datetime, date, time
from sqlalchemy import Column, Integer, String, Date, Time, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from pydantic import BaseModel
from typing import Optional

from .client import Base


class Appointment(Base):
    """Модель записи на прием в базе данных."""
    
    __tablename__ = "appointments"
    
    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    appointment_date = Column(Date, nullable=False, comment="Дата приема")
    appointment_time = Column(Time, nullable=False, comment="Время приема")
    status = Column(String(20), default="scheduled", comment="Статус записи")
    notes = Column(String(500), comment="Дополнительные заметки")
    created_at = Column(DateTime, default=datetime.utcnow, comment="Дата создания записи")
    is_active = Column(Boolean, default=True, comment="Активна ли запись")
    
    # Связь с клиентом
    client = relationship("Client", back_populates="appointments")


class AppointmentCreate(BaseModel):
    """Схема для создания записи."""
    client_id: int
    appointment_date: date
    appointment_time: time
    notes: Optional[str] = None


class AppointmentResponse(BaseModel):
    """Схема для ответа с данными записи."""
    id: int
    client_id: int
    appointment_date: date
    appointment_time: time
    status: str
    notes: Optional[str]
    created_at: datetime
    is_active: bool
    
    class Config:
        from_attributes = True


class AvailableTimeResponse(BaseModel):
    """Схема для доступного времени записи."""
    date: date
    available_times: list[time]