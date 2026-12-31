"""Administrative actions for the campus workspace."""
import csv
import io
from datetime import datetime, timezone
from time import monotonic

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth.dependencies import require_roles
from app.auth.schemas import AdminUserCreate, StudentRegister
from app.auth.security import hash_password
from app.core.config import settings
from app.core.database import get_db
from app.models import User, WorkspaceEntry

router = APIRouter(prefix="/workspace/manage", tags=["Administration"])
admin = require_roles("admin")


class ImportFile(BaseModel):
    csv: str = Field(max_length=250000)
    confirm: bool = False


@router.post("/import")
def import_users(data: ImportFile, administrator: User = Depends(admin), db: Session = Depends(get_db)):
    rows, errors, seen = [], [], set()
    reader = csv.DictReader(io.StringIO(data.csv.lstrip("\ufeff")))
    for line, raw in enumerate(reader, 2):
        if line > 201:
            raise HTTPException(422, "Import up to 200 rows at once")
        role = raw.get("role", "student")
        try:
            if not raw.get("class_assignment"):
                raw.pop("class_assignment", None)
            account = (StudentRegister if role == "student" else AdminUserCreate).model_validate(raw)
            if role == "class_coordinator" and not account.class_assignment:
                raise ValueError("Class assignment is required")
            keys = {("email", account.email), ("reg_no", account.reg_no)}
            if seen & keys or db.scalar(select(User.id).where((User.email == account.email) | (User.reg_no == account.reg_no))):
                raise ValueError("Duplicate email or registration number")
            seen.update(keys)
            rows.append((role, account))
        except ValidationError as exc:
            errors.append({"row": line, "error": ", ".join(str(e["loc"][0]) + " " + e["msg"] for e in exc.errors())})
        except ValueError as exc:
            errors.append({"row": line, "error": str(exc)})
    if data.confirm and rows and not errors:
        for role, account in rows:
            db.add(User(**account.model_dump(exclude={"role", "password"}), role=role,
                        hashed_password=hash_password(account.password), must_change_password=True))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            raise HTTPException(409, "An account changed during import. Preview again.")
    return {"valid": len(rows), "errors": errors, "imported": len(rows) if data.confirm and not errors else 0}


class ReplaceDocument(BaseModel):
    previous: str = Field(pattern=r"^[a-f0-9]{64}$")
    replacement: str = Field(pattern=r"^[a-f0-9]{64}$")


@router.post("/supersede")
def supersede(data: ReplaceDocument, _: User = Depends(admin), db: Session = Depends(get_db)):
    from app.models import DocumentChunk, SupersededDocument
    # Serialize changes across both versions so simultaneous requests cannot form a cycle.
    scopes = {}
    for version in sorted({data.previous, data.replacement}):
        row = db.execute(select(DocumentChunk.college, DocumentChunk.department).where(
            DocumentChunk.document_hash == version).limit(1).with_for_update()).first()
        if not row or db.get(SupersededDocument, version):
            raise HTTPException(409, "Choose two currently indexed versions")
        scopes[version] = tuple(row)
    if len(scopes) != 2 or scopes[data.previous] != scopes[data.replacement]:
        raise HTTPException(422, "Choose distinct versions with matching access scopes")
    db.add(SupersededDocument(document_hash=data.previous, replacement_hash=data.replacement))
    db.commit()
    return {"superseded": data.previous}


class Triage(BaseModel):
    status: str = Field(pattern="^(New|Investigating|Fixed|Not an error)$")
    note: str = Field(default="", max_length=2000)


@router.patch("/feedback/{entry_id}")
def triage(entry_id: int, data: Triage, _: User = Depends(admin), db: Session = Depends(get_db)):
    item = db.scalar(select(WorkspaceEntry).where(WorkspaceEntry.id == entry_id, WorkspaceEntry.kind == "feedback").with_for_update())
    if not item:
        raise HTTPException(404, "Feedback unavailable")
    item.data = {**item.data, **data.model_dump()}
    db.commit()
    return {"status": data.status}


class RetrievalSettings(BaseModel):
    min_similarity: float = Field(ge=0, le=1)


def retrieval_threshold(db):
    latest = db.scalar(select(WorkspaceEntry).where(WorkspaceEntry.kind == "settings").order_by(WorkspaceEntry.id.desc()).limit(1))
    return latest.data["min_similarity"] if latest else settings.RAG_MIN_SIMILARITY


@router.get("/settings")
def configuration(_: User = Depends(admin), db: Session = Depends(get_db)):
    return {"min_similarity": retrieval_threshold(db), "max_file_mb": 25, "max_files": 10,
            "recovery_enabled": bool(settings.SMTP_FROM and settings.SMTP_HOST), "push_enabled": settings.FCM_ENABLED}


@router.post("/settings")
def save_settings(data: RetrievalSettings, user: User = Depends(admin), db: Session = Depends(get_db)):
    db.add(WorkspaceEntry(user_id=user.id, kind="settings", data=data.model_dump()))
    db.commit()
    return data


class EvaluationCase(BaseModel):
    question: str = Field(min_length=3, max_length=1000)
    expected_source: str = Field(max_length=255)


class EvaluationSet(BaseModel):
    cases: list[EvaluationCase] = Field(min_length=1, max_length=20)


@router.post("/evaluation")
def evaluate(data: EvaluationSet, user: User = Depends(admin), db: Session = Depends(get_db)):
    from app.rag.router import RagAskRequest, ask_rag
    results = []
    for case in data.cases:
        start = monotonic()
        answer = ask_rag(RagAskRequest(question=case.question), user, db)
        sources = [c["source"] for c in answer["citations"]]
        passed = case.expected_source in sources if case.expected_source else answer["abstained"]
        results.append({**case.model_dump(), "sources": sources, "abstained": answer["abstained"],
                        "passed": passed, "latency_ms": round((monotonic()-start)*1000)})
    report = {"ran_at": datetime.now(timezone.utc).isoformat(), "results": results}
    db.add(WorkspaceEntry(user_id=user.id, kind="evaluation", data=report))
    db.commit()
    return report


@router.get("/evaluation")
def latest_evaluation(_: User = Depends(admin), db: Session = Depends(get_db)):
    item = db.scalar(select(WorkspaceEntry).where(WorkspaceEntry.kind == "evaluation").order_by(WorkspaceEntry.id.desc()).limit(1))
    return item.data if item else None

