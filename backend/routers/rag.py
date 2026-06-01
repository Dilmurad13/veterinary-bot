"""
Роутер для RAG API.
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict
from ..services.openai_service import OpenAIService
from ..services.rag_service import RAGService
from openai import AsyncOpenAI
import os

router = APIRouter(prefix="/rag", tags=["RAG"])

# Глобальные переменные для сервисов
rag_service = None
openai_service = None


def get_rag_service() -> RAGService:
    """Получение RAG сервиса."""
    global rag_service
    if rag_service is None:
        rag_service = RAGService()
    return rag_service


def get_openai_service() -> OpenAIService:
    """Получение OpenAI сервиса."""
    global openai_service
    if openai_service is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise HTTPException(status_code=500, detail="OPENAI_API_KEY не найден")
        
        client = AsyncOpenAI(api_key=api_key)
        rag_svc = get_rag_service()
        openai_service = OpenAIService(client, rag_svc)
    return openai_service


class QueryRequest(BaseModel):
    """Запрос для поиска."""
    query: str
    k: Optional[int] = 3


class SymptomsRequest(BaseModel):
    """Запрос для поиска по симптомам."""
    symptoms: List[str]
    species: Optional[str] = None
    k: Optional[int] = 3


class DiseaseRequest(BaseModel):
    """Запрос для поиска информации о болезни."""
    disease_name: str
    species: Optional[str] = None
    k: Optional[int] = 3


class RAGResponse(BaseModel):
    """Ответ RAG системы."""
    answer: str
    sources: List[str]
    chunks: List[Dict]


@router.post("/search", response_model=RAGResponse)
async def search_knowledge(
    request: QueryRequest,
    service: OpenAIService = Depends(get_openai_service)
):
    """
    Поиск в базе знаний по запросу.
    
    Args:
        request: Запрос с текстом поиска
        service: OpenAI сервис
        
    Returns:
        Ответ с найденной информацией
    """
    try:
        result = await service.analyze_with_rag(request.query, request.k)
        return RAGResponse(
            answer=result["answer"],
            sources=result["sources"],
            chunks=result["chunks"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка поиска: {str(e)}")


@router.post("/search-by-symptoms", response_model=RAGResponse)
async def search_by_symptoms(
    request: SymptomsRequest,
    service: OpenAIService = Depends(get_openai_service)
):
    """
    Поиск болезней по симптомам.
    
    Args:
        request: Запрос с симптомами
        service: OpenAI сервис
        
    Returns:
        Ответ с найденными болезнями
    """
    try:
        result = await service.search_by_symptoms(
            request.symptoms, 
            request.species
        )
        return RAGResponse(
            answer=result["answer"],
            sources=result["sources"],
            chunks=result["chunks"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка поиска: {str(e)}")


@router.post("/disease-info", response_model=RAGResponse)
async def get_disease_info(
    request: DiseaseRequest,
    service: OpenAIService = Depends(get_openai_service)
):
    """
    Получение информации о конкретной болезни.
    
    Args:
        request: Запрос с названием болезни
        service: OpenAI сервис
        
    Returns:
        Информация о болезни
    """
    try:
        result = await service.get_disease_info(
            request.disease_name,
            request.species
        )
        return RAGResponse(
            answer=result["answer"],
            sources=result["sources"],
            chunks=result["chunks"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка поиска: {str(e)}")


@router.get("/chunks/{chunk_id}")
async def get_chunk_by_id(
    chunk_id: str,
    rag_service: RAGService = Depends(get_rag_service)
):
    """
    Получение чанка по ID.
    
    Args:
        chunk_id: ID чанка
        rag_service: RAG сервис
        
    Returns:
        Чанк с полной информацией
    """
    try:
        chunk = await rag_service.get_chunk_by_id(chunk_id)
        if not chunk:
            raise HTTPException(status_code=404, detail="Чанк не найден")
        return chunk
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения чанка: {str(e)}")


@router.get("/stats")
async def get_knowledge_stats(
    rag_service: RAGService = Depends(get_rag_service)
):
    """
    Получение статистики базы знаний.
    
    Args:
        rag_service: RAG сервис
        
    Returns:
        Статистика базы знаний
    """
    try:
        # Получение информации о базе данных
        info = rag_service.get_database_info()
        
        if info["status"] == "not_ready":
            return {
                "status": "not_ready",
                "message": "База данных не загружена",
                "total_chunks": 0,
                "species_distribution": {},
                "index_initialized": False
            }
        
        return {
            "status": "ready",
            "total_chunks": info.get("num_chunks", 0),
            "species_distribution": info.get("species_distribution", {}),
            "index_initialized": info.get("index_initialized", False),
            "model_name": info.get("model_name", "N/A"),
            "embedding_dim": info.get("embedding_dim", "N/A"),
            "storage_dir": info.get("storage_dir", "N/A")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения статистики: {str(e)}")


@router.post("/initialize")
async def initialize_rag(
    rag_service: RAGService = Depends(get_rag_service)
):
    """
    Инициализация RAG системы (загрузка эмбеддингов).
    
    Args:
        rag_service: RAG сервис
        
    Returns:
        Статус инициализации
    """
    try:
        await rag_service.initialize_embeddings()
        return {
            "status": "success",
            "message": "RAG система успешно инициализирована",
            "chunks_loaded": len(rag_service.chunks)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка инициализации: {str(e)}")
