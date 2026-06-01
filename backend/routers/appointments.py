"""
Роутер для управления записями на прием.
"""

from datetime import date, time, datetime, timedelta
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from database.connection import get_db
from models.appointment import (
    Appointment, AppointmentCreate, AppointmentResponse, AvailableTimeResponse
)

router = APIRouter()

# Рабочие часы ветеринарной клиники
WORK_START_HOUR = 9
WORK_END_HOUR = 18
WORK_DAYS = [0, 1, 2, 3, 4, 5, 6]  # Все дни недели


@router.get("/appointments", response_model=List[AvailableTimeResponse])
async def get_available_appointments(
    days_ahead: int = 7,
    db: AsyncSession = Depends(get_db)
):
    """
    Получение доступного времени для записи.
    
    Args:
        days_ahead: Количество дней вперед для поиска свободного времени
        db: Сессия базы данных
        
    Returns:
        List[AvailableTimeResponse]: Список доступных дат и времени
    """
    try:
        available_slots = []
        start_date = date.today()
        
        for day_offset in range(days_ahead):
            current_date = start_date + timedelta(days=day_offset)
            
            # Проверяем, рабочий ли это день
            if current_date.weekday() not in WORK_DAYS:
                continue
            
            # Получаем существующие записи на эту дату
            existing_appointments = await db.execute(
                select(Appointment).where(
                    and_(
                        Appointment.appointment_date == current_date,
                        Appointment.is_active == True
                    )
                )
            )
            existing_times = {
                apt.appointment_time for apt in existing_appointments.scalars()
            }
            
            # Генерируем доступное время
            available_times = []
            for hour in range(WORK_START_HOUR, WORK_END_HOUR):
                for minute in [0, 30]:  # Записи каждые 30 минут
                    appointment_time = time(hour, minute)
                    if appointment_time not in existing_times:
                        available_times.append(appointment_time)
            
            if available_times:
                available_slots.append(
                    AvailableTimeResponse(
                        date=current_date,
                        available_times=available_times
                    )
                )
        
        return available_slots
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при получении доступного времени: {str(e)}")


@router.post("/appointment/create", response_model=AppointmentResponse)
async def create_appointment(
    appointment_data: AppointmentCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Создание новой записи на прием.
    
    Args:
        appointment_data: Данные для создания записи
        db: Сессия базы данных
        
    Returns:
        AppointmentResponse: Созданная запись
    """
    try:
        # Проверяем, что время не в прошлом
        appointment_datetime = datetime.combine(
            appointment_data.appointment_date,
            appointment_data.appointment_time
        )
        
        if appointment_datetime < datetime.now():
            raise HTTPException(
                status_code=400,
                detail="Нельзя записаться на время в прошлом"
            )
        
        # Проверяем, что время доступно
        existing_appointment = await db.execute(
            select(Appointment).where(
                and_(
                    Appointment.appointment_date == appointment_data.appointment_date,
                    Appointment.appointment_time == appointment_data.appointment_time,
                    Appointment.is_active == True
                )
            )
        )
        
        if existing_appointment.scalar_one_or_none():
            raise HTTPException(
                status_code=400,
                detail="Это время уже занято"
            )
        
        # Создаем новую запись
        appointment = Appointment(
            client_id=appointment_data.client_id,
            appointment_date=appointment_data.appointment_date,
            appointment_time=appointment_data.appointment_time,
            notes=appointment_data.notes,
            status="scheduled"
        )
        
        db.add(appointment)
        await db.commit()
        await db.refresh(appointment)
        
        return AppointmentResponse(
            id=appointment.id,
            client_id=appointment.client_id,
            appointment_date=appointment.appointment_date,
            appointment_time=appointment.appointment_time,
            status=appointment.status,
            notes=appointment.notes,
            created_at=appointment.created_at,
            is_active=appointment.is_active
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при создании записи: {str(e)}")