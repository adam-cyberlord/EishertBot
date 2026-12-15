"""
EISHERT BOT — PDF Processing Pipeline
Upload → validate → extract text → chunk → embed → index → extract knowledge.
"""
from __future__ import annotations

import asyncio
import hashlib
import io
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import pdfplumber
import fitz  # PyMuPDF
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai import engine as ai_engine
from app.ai.prompts import (
    SYSTEM_KNOWLEDGE,
    build_knowledge_extraction_prompt,
)
from app.core.config import settings
from app.core.logging import get_logger
from app.database.models import Document, DocumentChunk, KnowledgeItem
from app.security.sanitise import (
    detect_injection,
    sanitise_text,
    validate_filename,
    wrap_document_content,
)

log = get_logger("pdf_processor")

# Chunk settings
CHUNK_SIZE_TOKENS = 400
CHUNK_OVERLAP_TOKENS = 60


# ── Helpers ───────────────────────────────────────────────────

def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _chunk_text(text: str, chunk_size: int = CHUNK_SIZE_TOKENS) -> list[str]:
    """Split text into overlapping chunks by approximate token count (4 chars ≈ 1 token)."""
    char_size = chunk_size * 4
    overlap   = CHUNK_OVERLAP_TOKENS * 4
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = start + char_size
        chunks.append(text[start:end].strip())
        start += char_size - overlap
    return [c for c in chunks if len(c) > 50]


async def _update_status(
    db: AsyncSession, doc_id: uuid.UUID, status: str, error: str | None = None
) -> None:
    await db.execute(
        update(Document)
        .where(Document.id == doc_id)
        .values(status=status, error_message=error,
                updated_at=datetime.now(tz=timezone.utc))
    )
    await db.commit()


# ── Core pipeline ─────────────────────────────────────────────

async def save_upload(
    db: AsyncSession,
    user_id: uuid.UUID,
    filename: str,
    file_data: bytes,
) -> Document:
    """Validate and persist an uploaded PDF. Returns the Document record."""

    # Validate extension
    suffix = Path(filename).suffix.lower()
    if suffix not in settings.allowed_extensions:
        raise ValueError(f"Only PDF files are accepted. Got: {suffix}")

    # Validate size
    if len(file_data) > settings.max_upload_size_bytes:
        raise ValueError(
            f"File exceeds maximum size of {settings.MAX_UPLOAD_SIZE_MB} MB"
        )

    # Validate it is actually a PDF (magic bytes)
    if not file_data.startswith(b"%PDF"):
        raise ValueError("File does not appear to be a valid PDF")

    safe_name   = validate_filename(filename)
    file_hash   = _sha256(file_data)
    stored_name = f"{uuid.uuid4().hex}_{safe_name}"
    upload_dir  = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_path   = upload_dir / stored_name

    file_path.write_bytes(file_data)

    doc = Document(
        user_id=user_id,
        filename=stored_name,
        original_name=safe_name,
        file_size_bytes=len(file_data),
        status="uploaded",
        file_path=str(file_path),
        sha256_hash=file_hash,
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)
    log.info("pdf_uploaded", doc_id=str(doc.id), filename=safe_name)
    return doc


async def process_document(db: AsyncSession, doc_id: uuid.UUID) -> None:
    """
    Full pipeline: extract → chunk → embed → store knowledge.
    Runs as a background task after upload.
    """
    result = await db.execute(select(Document).where(Document.id == doc_id))
    doc = result.scalar_one_or_none()
    if not doc:
        log.error("document_not_found", doc_id=str(doc_id))
        return

    try:
        # ── 1. Extract text ──────────────────────────────────
        await _update_status(db, doc_id, "extracting")
        pages = _extract_pages(doc.file_path)
        page_count = len(pages)
        full_text = "\n\n".join(p["text"] for p in pages)

        await db.execute(
            update(Document)
            .where(Document.id == doc_id)
            .values(page_count=page_count)
        )
        await db.commit()

        # Injection check on extracted content
        suspicious, pattern = detect_injection(full_text[:5000])
        if suspicious:
            log.warning(
                "injection_pattern_in_pdf",
                doc_id=str(doc_id),
                pattern=pattern,
            )

        # ── 2. Chunk ─────────────────────────────────────────
        await _update_status(db, doc_id, "analysing")
        all_chunks: list[tuple[int, str]] = []  # (page_number, chunk_text)
        for page in pages:
            for chunk in _chunk_text(page["text"]):
                all_chunks.append((page["page"], chunk))

        # ── 3. Embed + store chunks ───────────────────────────
        await _update_status(db, doc_id, "creating_embeddings")
        for idx, (page_num, chunk_text) in enumerate(all_chunks):
            embedding = await ai_engine.create_embedding(chunk_text)
            chunk_obj = DocumentChunk(
                document_id=doc_id,
                chunk_index=idx,
                page_number=page_num,
                content=sanitise_text(chunk_text),
                token_count=ai_engine.count_tokens(chunk_text),
                embedding=embedding,
            )
            db.add(chunk_obj)

        await db.commit()
        log.info("chunks_embedded", doc_id=str(doc_id), count=len(all_chunks))

        # ── 4. Extract knowledge via AI ───────────────────────
        await _update_status(db, doc_id, "extracting_knowledge")
        wrapped = wrap_document_content(
            full_text[:40_000],  # keep within token budget
            source=doc.original_name,
        )
        knowledge_prompt = build_knowledge_extraction_prompt(
            doc.original_name, wrapped
        )
        raw_items = await ai_engine.structured_chat(
            system_prompt=SYSTEM_KNOWLEDGE,
            user_prompt=knowledge_prompt,
            max_tokens=4096,
        )

        if isinstance(raw_items, list):
            for item in raw_items:
                content = sanitise_text(item.get("content", ""))
                if not content:
                    continue
                emb = await ai_engine.create_embedding(content)
                ki = KnowledgeItem(
                    document_id=doc_id,
                    category=item.get("category", "technical_analysis"),
                    title=sanitise_text(item.get("title", "Untitled"), 500),
                    content=content,
                    explanation=sanitise_text(item.get("explanation", ""), 2000),
                    page_number=item.get("page_number"),
                    section=sanitise_text(item.get("section", ""), 500),
                    importance=min(10, max(1, int(item.get("importance", 5)))),
                    embedding=emb,
                )
                db.add(ki)
            await db.commit()
            log.info("knowledge_extracted", doc_id=str(doc_id), items=len(raw_items))

        # ── 5. Mark complete ──────────────────────────────────
        await _update_status(db, doc_id, "completed")
        log.info("document_processing_complete", doc_id=str(doc_id))

    except Exception as exc:
        log.error("document_processing_failed", doc_id=str(doc_id), error=str(exc))
        await _update_status(db, doc_id, "failed", error=str(exc))
        raise


def _extract_pages(file_path: str) -> list[dict]:
    """Extract text from each page. Try pdfplumber first, fall back to PyMuPDF."""
    pages: list[dict] = []
    try:
        with pdfplumber.open(file_path) as pdf:
            for i, page in enumerate(pdf.pages, start=1):
                text = page.extract_text() or ""
                pages.append({"page": i, "text": text.strip()})
        if any(p["text"] for p in pages):
            return pages
    except Exception as e:
        log.warning("pdfplumber_failed", error=str(e))

    # Fallback to PyMuPDF
    pages = []
    doc = fitz.open(file_path)
    for i, page in enumerate(doc, start=1):
        text = page.get_text("text") or ""
        pages.append({"page": i, "text": text.strip()})
    doc.close()
    return pages


# ── RAG vector search ─────────────────────────────────────────

async def search_knowledge(
    db: AsyncSession,
    query: str,
    user_id: uuid.UUID,
    top_k: int = 5,
    category: Optional[str] = None,
) -> list[dict]:
    """
    Semantic search over knowledge items using pgvector cosine similarity.
    Returns the top_k most relevant items with source references.
    """
    query_embedding = await ai_engine.create_embedding(query)

    # Build the query — pgvector cosine distance operator: <=>
    sql = """
        SELECT
            ki.id, ki.title, ki.content, ki.explanation,
            ki.category, ki.page_number, ki.section, ki.importance,
            d.original_name AS document_name,
            1 - (ki.embedding <=> :embedding) AS similarity
        FROM knowledge_items ki
        JOIN documents d ON ki.document_id = d.id
        WHERE d.user_id = :user_id
          AND d.status = 'completed'
    """
    params: dict = {
        "embedding": str(query_embedding),
        "user_id": str(user_id),
    }
    if category:
        sql += " AND ki.category = :category"
        params["category"] = category

    sql += " ORDER BY ki.embedding <=> :embedding LIMIT :top_k"
    params["top_k"] = top_k

    from sqlalchemy import text as sa_text
    result = await db.execute(sa_text(sql), params)
    rows = result.fetchall()

    return [
        {
            "id": str(row.id),
            "title": row.title,
            "content": row.content,
            "explanation": row.explanation,
            "category": row.category,
            "page_number": row.page_number,
            "section": row.section,
            "importance": row.importance,
            "document_name": row.document_name,
            "similarity": float(row.similarity),
        }
        for row in rows
    ]


async def search_chunks(
    db: AsyncSession,
    query: str,
    user_id: uuid.UUID,
    top_k: int = 6,
) -> list[dict]:
    """Semantic search over raw document chunks (for chat RAG context)."""
    query_embedding = await ai_engine.create_embedding(query)

    sql = """
        SELECT
            dc.content, dc.page_number,
            d.original_name AS document_name,
            1 - (dc.embedding <=> :embedding) AS similarity
        FROM document_chunks dc
        JOIN documents d ON dc.document_id = d.id
        WHERE d.user_id = :user_id
          AND d.status = 'completed'
        ORDER BY dc.embedding <=> :embedding
        LIMIT :top_k
    """
    from sqlalchemy import text as sa_text
    result = await db.execute(
        sa_text(sql),
        {"embedding": str(query_embedding), "user_id": str(user_id), "top_k": top_k},
    )
    rows = result.fetchall()
    return [
        {
            "content": row.content,
            "page_number": row.page_number,
            "document_name": row.document_name,
            "similarity": float(row.similarity),
        }
        for row in rows
    ]
