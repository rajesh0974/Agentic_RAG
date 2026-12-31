"""Authenticated RAG and admin-only document ingestion routes."""
from __future__ import annotations

import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user, require_roles
from app.core.database import get_db
from app.models import User
from app.rag.pipeline import answer_question, get_embedding_model, ingest_pdf

router = APIRouter(prefix="/rag", tags=["RAG"])
MAX_UPLOAD_BYTES = 25 * 1024 * 1024
MAX_UPLOADS_PER_REQUEST = 10
SUPPORTED_ROLES = ("student", "faculty", "class_coordinator", "hod", "admin")


class RagAskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)
    regulation: str | None = Field(default=None, max_length=150)
    academic_year: str | None = Field(default=None, max_length=30)
    department: str | None = Field(default=None, max_length=100)
    college: str | None = Field(default=None, max_length=200)
    source_document: str | None = Field(default=None, max_length=255)

    @field_validator("question")
    @classmethod
    def strip_question(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("question must not be blank")
        return value

    @field_validator("regulation", "academic_year", "department", "college", "source_document")
    @classmethod
    def strip_filters(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None


class RagCitation(BaseModel):
    chunk_id: int
    source: str
    page: int
    similarity: float


class RagAskResponse(BaseModel):
    answer: str
    citations: list[RagCitation]
    retrieved_count: int
    abstained: bool
    confidence: float


@router.post("/ask", response_model=RagAskResponse)
def ask_rag(
    data: RagAskRequest,
    user: User = Depends(require_roles(*SUPPORTED_ROLES)),
    db: Session = Depends(get_db),
):
    return answer_for_user(data, user, db)


def answer_for_user(data, user, db, progress=None):
    if progress:
        progress("Searching permitted sources")
    filters = {
        "model": get_embedding_model(),
        "regulation": data.regulation,
        "academic_year": data.academic_year,
        "source_document": data.source_document,
    }
    if user.role != "admin":
        if data.department and data.department != user.department:
            raise HTTPException(status_code=403, detail="You can only query documents for your department")
        if data.college and data.college != user.college:
            raise HTTPException(status_code=403, detail="You can only query documents for your college")
        filters.update(department=user.department, college=user.college, include_general_documents=True)
    else:
        filters.update(department=data.department, college=data.college)

    try:
        from app.administration import retrieval_threshold
        filters["min_similarity"] = retrieval_threshold(db)
        if not any((data.regulation, data.academic_year, data.source_document, data.college, data.department)):
            from app.rag.notices import matching_notices
            filters["notice_chunks"] = matching_notices(db, user, data.question, filters["model"], filters["min_similarity"])
        return answer_question(db, data.question.strip(), progress=progress, **filters)
    except RuntimeError as error:
        if "OPENROUTER_API_KEY" in str(error):
            raise HTTPException(status_code=503, detail="RAG answer generation is not configured")
        raise HTTPException(status_code=503, detail="RAG service is unavailable")
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="RAG database query failed")
    except Exception:
        raise HTTPException(status_code=502, detail="RAG answer generation failed")


class IngestedDocument(BaseModel):
    source: str
    inserted: int
    reused: int


class DocumentIngestResponse(BaseModel):
    documents: list[IngestedDocument]


@router.post("/admin/documents", response_model=DocumentIngestResponse, status_code=status.HTTP_201_CREATED)
def ingest_documents(
    files: list[UploadFile] = File(...),
    regulation: str | None = Form(default=None, max_length=150),
    academic_year: str | None = Form(default=None, max_length=30),
    department: str | None = Form(default=None, max_length=100),
    college: str | None = Form(default=None, max_length=200),
    _: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    if not files or len(files) > MAX_UPLOADS_PER_REQUEST:
        raise HTTPException(status_code=422, detail=f"Upload between 1 and {MAX_UPLOADS_PER_REQUEST} PDF files")

    documents = []
    model = get_embedding_model()
    with tempfile.TemporaryDirectory(prefix="campus_iq_rag_") as temporary_dir:
        for index, upload in enumerate(files):
            filename = (upload.filename or "").replace("\\", "/").rsplit("/", 1)[-1]
            if not filename.lower().endswith(".pdf"):
                raise HTTPException(status_code=415, detail=f"Only PDF files are accepted: {filename or 'unnamed file'}")
            content = upload.file.read(MAX_UPLOAD_BYTES + 1)
            if len(content) > MAX_UPLOAD_BYTES:
                raise HTTPException(status_code=413, detail=f"{filename} exceeds the 25 MB upload limit")
            if not content:
                raise HTTPException(status_code=422, detail=f"{filename} is empty")

            safe_path = Path(temporary_dir) / f"{index}_{filename}"
            safe_path.write_bytes(content)
            try:
                inserted, reused = ingest_pdf(
                    db,
                    safe_path,
                    model,
                    source_document=filename,
                    regulation=regulation,
                    academic_year=academic_year,
                    department=department,
                    college=college,
                )
            except (ValueError, FileNotFoundError) as error:
                db.rollback()
                raise HTTPException(status_code=422, detail=f"Could not ingest {filename}: {error}")
            documents.append(IngestedDocument(source=filename, inserted=inserted, reused=reused))

    return DocumentIngestResponse(documents=documents)
