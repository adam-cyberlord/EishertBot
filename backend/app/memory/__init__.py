"""
EISHERT BOT — Market Memory Service
Stores and retrieves past research, assessments and lessons learned.
Supports continuous self-evaluation without uncontrolled self-modification.
"""
from __future__ import annotations

from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.database.models import AIAssessment, MemoryLesson, ResearchReport

log = get_logger("memory")


async def get_previous_assessments(
    db: AsyncSession,
    symbol: str,
    limit: int = 10,
) -> list[dict]:
    """Return the most recent AI assessments for a symbol."""
    result = await db.execute(
        select(AIAssessment)
        .where(AIAssessment.symbol == symbol.upper())
        .order_by(AIAssessment.assessed_at.desc())
        .limit(limit)
    )
    assessments = result.scalars().all()
    return [
        {
            "id": str(a.id),
            "symbol": a.symbol,
            "assessment": a.assessment,
            "confidence_score": float(a.confidence_score) if a.confidence_score else None,
            "market_conditions": a.market_conditions,
            "technical_summary": a.technical_summary,
            "risk_factors": a.risk_factors,
            "final_reasoning": a.final_reasoning,
            "assessed_at": a.assessed_at.isoformat() if a.assessed_at else None,
            "outcome_observed": a.outcome_observed,
            "actual_outcome": a.actual_outcome,
            "outcome_notes": a.outcome_notes,
        }
        for a in assessments
    ]


async def get_research_history(
    db: AsyncSession,
    symbol: str,
    limit: int = 5,
) -> list[dict]:
    """Return the most recent completed research reports for a symbol."""
    result = await db.execute(
        select(ResearchReport)
        .where(
            ResearchReport.symbol == symbol.upper(),
            ResearchReport.status == "completed",
        )
        .order_by(ResearchReport.research_date.desc())
        .limit(limit)
    )
    reports = result.scalars().all()
    return [
        {
            "id": str(r.id),
            "symbol": r.symbol,
            "report_type": r.report_type,
            "final_assessment": r.final_assessment,
            "confidence_score": float(r.confidence_score) if r.confidence_score else None,
            "positive_findings": r.positive_findings,
            "negative_findings": r.negative_findings,
            "ai_explanation": r.ai_explanation,
            "research_date": r.research_date.isoformat() if r.research_date else None,
        }
        for r in reports
    ]


async def record_lesson(
    db: AsyncSession,
    lesson_type: str,
    description: str,
    symbol: Optional[str] = None,
    original_assessment_id: Optional[UUID] = None,
    lesson_detail: Optional[str] = None,
    severity: str = "medium",
) -> MemoryLesson:
    """
    Record a lesson from a previous analysis or trading outcome.
    Lessons are reviewed — they do not automatically change production behaviour.
    """
    lesson = MemoryLesson(
        lesson_type=lesson_type,
        symbol=symbol.upper() if symbol else None,
        description=description,
        original_assessment_id=original_assessment_id,
        lesson_detail=lesson_detail,
        severity=severity,
    )
    db.add(lesson)
    await db.commit()
    await db.refresh(lesson)
    log.info("lesson_recorded", lesson_type=lesson_type, symbol=symbol)
    return lesson


async def get_lessons(
    db: AsyncSession,
    symbol: Optional[str] = None,
    limit: int = 20,
) -> list[dict]:
    """Return recorded lessons, optionally filtered by symbol."""
    q = select(MemoryLesson).order_by(MemoryLesson.created_at.desc()).limit(limit)
    if symbol:
        q = q.where(MemoryLesson.symbol == symbol.upper())
    result = await db.execute(q)
    lessons = result.scalars().all()
    return [
        {
            "id": str(l.id),
            "lesson_type": l.lesson_type,
            "symbol": l.symbol,
            "description": l.description,
            "lesson_detail": l.lesson_detail,
            "severity": l.severity,
            "applied": l.applied,
            "created_at": l.created_at.isoformat() if l.created_at else None,
        }
        for l in lessons
    ]


async def update_assessment_outcome(
    db: AsyncSession,
    assessment_id: UUID,
    actual_outcome: str,
    outcome_notes: str = "",
) -> bool:
    """
    Record what actually happened after an assessment was made.
    Used for the continuous self-evaluation loop.
    """
    from datetime import datetime, timezone
    result = await db.execute(
        select(AIAssessment).where(AIAssessment.id == assessment_id)
    )
    assessment = result.scalar_one_or_none()
    if not assessment:
        return False
    assessment.outcome_observed = True
    assessment.actual_outcome = actual_outcome
    assessment.outcome_observed_at = datetime.now(tz=timezone.utc)
    assessment.outcome_notes = outcome_notes
    await db.commit()
    return True


async def get_memory_summary(db: AsyncSession) -> dict:
    """High-level summary of what is stored in memory."""
    total_assessments = (await db.execute(
        select(AIAssessment).limit(1)
    )).scalar_one_or_none()

    total_reports = (await db.execute(
        select(ResearchReport).where(ResearchReport.status == "completed").limit(1)
    )).scalar_one_or_none()

    total_lessons = (await db.execute(
        select(MemoryLesson).limit(1)
    )).scalar_one_or_none()

    return {
        "has_assessments": total_assessments is not None,
        "has_reports": total_reports is not None,
        "has_lessons": total_lessons is not None,
        "note": "Use /api/memory/assessments, /api/memory/reports and /api/memory/lessons for full data.",
    }
