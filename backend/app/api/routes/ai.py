"""
EISHERT BOT — AI Intelligence Routes (from Prompt 2, now wired with Prompt 3 context)
Chat, research, knowledge, assessments, memory.
"""
from __future__ import annotations

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai import engine as ai_engine
from app.ai.prompts import SYSTEM_CHAT, build_chat_prompt
from app.core.logging import get_logger
from app.database.connection import get_db
from app.database.models import ChatMessage, ResearchReport, AIAssessment
from app.knowledge.pdf_processor import process_document, save_upload, search_knowledge
from app.memory import (
    get_lessons,
    get_previous_assessments,
    get_research_history,
    record_lesson,
)
from app.research.engine import run_research
from app.security.auth import get_current_user_id

log = get_logger("ai_routes")
router = APIRouter(prefix="/ai", tags=["AI Intelligence"])


class ChatRequest(BaseModel):
    message: str


class LessonRequest(BaseModel):
    lesson_type: str
    description: str
    symbol: Optional[str] = None
    lesson_detail: Optional[str] = None
    severity: str = "medium"


@router.get("/status")
async def ai_status():
    return await ai_engine.get_ai_status()


@router.post("/chat")
async def chat(
    body: ChatRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    if not body.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    # Retrieve relevant knowledge context
    kb_results = await search_knowledge(db, query=body.message, user_id=user_id, top_k=3)
    context = "\n".join(
        f"[{r['category']}] {r['title']}: {r['content'][:400]}"
        for r in kb_results
    ) if kb_results else "No relevant knowledge found in uploaded documents."

    prompt = build_chat_prompt(body.message, context)
    response_text = await ai_engine.chat_completion(
        system_prompt=SYSTEM_CHAT,
        user_prompt=prompt,
        response_format="text",
    )

    # Save conversation
    user_msg = ChatMessage(
        user_id=user_id, role="user", content=body.message,
        context_sources=[r["id"] for r in kb_results]
    )
    assistant_msg = ChatMessage(
        user_id=user_id, role="assistant", content=response_text
    )
    db.add(user_msg)
    db.add(assistant_msg)
    await db.commit()

    return {"response": response_text, "sources_used": len(kb_results)}


@router.post("/research/{symbol}")
async def trigger_research(
    symbol: str,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    report = await run_research(db, symbol.upper(), triggered_by="user")
    return {
        "report_id": str(report.id),
        "symbol": report.symbol,
        "status": report.status,
        "final_assessment": report.final_assessment,
        "confidence_score": float(report.confidence_score) if report.confidence_score else None,
        "ai_explanation": report.ai_explanation,
    }


@router.get("/research/reports")
async def list_reports(
    symbol: Optional[str] = None,
    limit: int = 10,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    q = select(ResearchReport).where(
        ResearchReport.status == "completed"
    ).order_by(ResearchReport.research_date.desc()).limit(limit)
    if symbol:
        q = q.where(ResearchReport.symbol == symbol.upper())
    result = await db.execute(q)
    reports = result.scalars().all()
    return {"reports": [
        {
            "id": str(r.id),
            "symbol": r.symbol,
            "final_assessment": r.final_assessment,
            "confidence_score": float(r.confidence_score) if r.confidence_score else None,
            "research_date": r.research_date.isoformat() if r.research_date else None,
        }
        for r in reports
    ]}


@router.post("/knowledge/upload")
async def upload_pdf(
    file: UploadFile = File(...),
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    content = await file.read()
    try:
        doc = await save_upload(db, user_id, file.filename or "upload.pdf", content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    # Process in background (FastAPI BackgroundTasks would be cleaner in production)
    import asyncio
    asyncio.ensure_future(process_document(db, doc.id))

    return {
        "document_id": str(doc.id),
        "filename": doc.original_name,
        "size_bytes": doc.file_size_bytes,
        "status": doc.status,
        "message": "Document uploaded. Processing started in background.",
    }


@router.get("/knowledge/search")
async def search_knowledge_endpoint(
    query: str,
    category: Optional[str] = None,
    top_k: int = 5,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty.")
    results = await search_knowledge(db, query, user_id, top_k=top_k, category=category)
    return {"results": results, "count": len(results)}


@router.get("/memory/assessments/{symbol}")
async def memory_assessments(
    symbol: str,
    limit: int = 10,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    return {"assessments": await get_previous_assessments(db, symbol.upper(), limit=limit)}


@router.get("/memory/lessons")
async def memory_lessons(
    symbol: Optional[str] = None,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    return {"lessons": await get_lessons(db, symbol=symbol)}


@router.post("/memory/lessons")
async def add_lesson(
    body: LessonRequest,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    lesson = await record_lesson(
        db,
        lesson_type=body.lesson_type,
        description=body.description,
        symbol=body.symbol,
        lesson_detail=body.lesson_detail,
        severity=body.severity,
    )
    return {"lesson_id": str(lesson.id), "message": "Lesson recorded."}
