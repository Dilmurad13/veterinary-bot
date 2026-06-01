"""
Модель клиента для хранения данных о владельцах животных.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from pydantic import BaseModel
from typing import Optional

Base = declarative_base()


class Client(Base):
    """Модель клиента в базе данных."""
    
    __tablename__ = "clients"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, comment="Имя владельца")
    phone = Column(String(20), nullable=False, comment="Номер телефона")
    animal_type = Column(String(50), nullable=False, comment="Вид животного")
    animal_name = Column(String(50), comment="Кличка животного")
    symptoms = Column(Text, nullable=False, comment="Описание симптомов")
    ai_analysis = Column(Text, comment="Анализ от OpenAI")
    created_at = Column(DateTime, default=datetime.utcnow, comment="Дата создания")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="Дата обновления")
    is_processed = Column(Boolean, default=False, comment="Обработан ли запрос")
    
    # Связь с записями на прием
    appointments = relationship("Appointment", back_populates="client")


class ClientCreate(BaseModel):
    """Схема для создания клиента."""
    name: str
    phone: str
    animal_type: str
    animal_name: Optional[str] = None
    symptoms: str


class ClientResponse(BaseModel):
    """Схема для ответа с данными клиента."""
    id: int
    name: str
    phone: str
    animal_type: str
    animal_name: Optional[str]
    symptoms: str
    ai_analysis: Optional[str]
    created_at: datetime
    updated_at: datetime
    is_processed: bool
    
    class Config:
        from_attributes = True


class DialogRequest(BaseModel):
    """Схема для запроса диалога с анализом симптомов."""
    name: str
    phone: str
    animal_type: str
    animal_name: Optional[str] = None
    symptoms: str


class DialogResponse(BaseModel):
    """Схема для ответа диалога с анализом."""
    client_id: int
    ai_analysis: str
    message: str