"""Persistent conversations, feedback and academic events."""
from datetime import datetime
from typing import Literal
from uuid import UUID, uuid4

from fastapi.responses import Response
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user, require_roles
from app.core.database import get_db
from app.models import Notice, SupersededDocument, SourceFile, DocumentChunk, User, WorkspaceEntry
from app.rag.router import RagAskRequest, ask_rag

router = APIRouter(prefix="/workspace", tags=["Workspace"])


def record(db, user, kind, data):
    entry = WorkspaceEntry(user_id=user.id, kind=kind, data=data)
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return serialize(entry)


def serialize(entry):
    return {"id": entry.id, "created_at": entry.created_at, **entry.data}


def entries(db, kind, user_id=None):
    q = select(WorkspaceEntry).where(WorkspaceEntry.kind == kind)
    if user_id is not None:
        q = q.where(WorkspaceEntry.user_id == user_id)
    return [serialize(e) for e in db.scalars(q.order_by(WorkspaceEntry.id.desc()))]


class Question(RagAskRequest):
    session_id: UUID | None = None


@router.post("/messages")
def ask(data: Question, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return save_answer(data, user, db)


def save_answer(data, user, db, progress=None):
    from app.rag.router import answer_for_user
    from time import monotonic
    start = monotonic()
    trace = []
    def step(label):
        trace.append({"step": label, "elapsed_ms": round((monotonic()-start)*1000)})
        if progress:
            progress(label)
    query = data
    if data.session_id:
        previous = db.scalar(select(WorkspaceEntry).where(WorkspaceEntry.kind == "message",
            WorkspaceEntry.user_id == user.id, WorkspaceEntry.data["session_id"].as_string() == str(data.session_id))
            .order_by(WorkspaceEntry.id.desc()).limit(1))
        if previous and len(data.question.split()) < 12:
            query = data.model_copy(update={"question": f"Previous question: {previous.data['question'][:300]}\nCurrent question: {data.question}"})
    answer = answer_for_user(query, user, db, step)
    step("Abstained" if answer["abstained"] else "Validated citations")
    for citation in answer["citations"]:
        if citation["chunk_id"] < 0:
            notice = db.get(Notice, -citation["chunk_id"])
            citation.update(passage=notice.body, indexed=notice.created_at.isoformat())
            continue
        row = db.execute(select(DocumentChunk.content, DocumentChunk.document_hash, DocumentChunk.created_at)
                         .where(DocumentChunk.id == citation["chunk_id"])).one()
        citation.update(passage=row.content, indexed=row.created_at.isoformat())
        if db.scalar(select(SourceFile.document_hash).where(SourceFile.document_hash == row.document_hash)):
            citation["url"] = f"/api/workspace/sources/{citation['chunk_id']}#page={citation['page']}"
    message = record(db, user, "message", {"session_id": str(data.session_id or uuid4()),
                                         "question": data.question, "trace": trace, "role": user.role, **answer})
    if user.role != "admin":
        message.pop("trace", None)
    return message


@router.post("/stream")
def stream(data: Question, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    import json
    from queue import Queue
    from threading import Thread
    from fastapi.encoders import jsonable_encoder
    from fastapi.responses import StreamingResponse

    events = Queue()
    def work():
        try:
            result = save_answer(data, user, db, lambda label: events.put(("step", label)))
            events.put(("answer", result))
        except HTTPException as exc:
            events.put(("error", exc.detail))
        except Exception:
            events.put(("error", "The campus assistant could not complete this request"))
        finally:
            events.put(None)

    def generate():
        worker = Thread(target=work)
        worker.start()
        try:
            while (item := events.get()) is not None:
                yield "data: " + json.dumps(jsonable_encoder(item)) + "\n\n"
        finally:
            worker.join()
    return StreamingResponse(generate(), media_type="text/event-stream", headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"})


@router.get("/messages")
def history(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    messages = entries(db, "message", user.id)
    if user.role != "admin":
        for message in messages:
            message.pop("trace", None)
    return messages


class Feedback(BaseModel):
    message_id: int
    rating: Literal["helpful", "incorrect", "missing source"]
    comment: str = Field(default="", max_length=2000)


@router.post("/feedback")
def feedback(data: Feedback, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    message = db.get(WorkspaceEntry, data.message_id)
    if not message or message.kind != "message" or message.user_id != user.id:
        raise HTTPException(404, "Message unavailable")
    return record(db, user, "feedback", {**data.model_dump(), "question": message.data["question"],
                                         "citations": message.data["citations"]})


class Event(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    starts: datetime
    category: Literal["Exam", "Deadline", "Workshop", "Seminar", "Assignment", "Event", "Notice", "Announcement", "Timetable"]


@router.post("/events")
def add_event(data: Event, user: User = Depends(require_roles("admin", "hod", "class_coordinator")), db: Session = Depends(get_db)):
    if user.role == "class_coordinator" and not user.class_assignment:
        raise HTTPException(422, "Class assignment required")
    return record(db, user, "event", {**data.model_dump(mode="json"), "college": user.college,
                                      "department": user.department if user.role != "admin" else None,
                                      "class_assignment": user.class_assignment if user.role == "class_coordinator" else None})


@router.patch("/events/{event_id}")
def edit_event(event_id: int, data: Event, user: User = Depends(require_roles("admin", "hod", "class_coordinator")), db: Session = Depends(get_db)):
    event = db.scalar(select(WorkspaceEntry).where(WorkspaceEntry.id == event_id, WorkspaceEntry.kind == "event").with_for_update())
    if not event or event.data["college"] != user.college:
        raise HTTPException(404, "Event unavailable")
    if user.role != "admin" and (event.data["department"] != user.department or
            (user.role == "class_coordinator" and (event.user_id != user.id or event.data["class_assignment"] != user.class_assignment))):
        raise HTTPException(403, "Event is outside your campus scope")
    event.data = {**event.data, **data.model_dump(mode="json")}
    db.commit()
    return serialize(event)


@router.get("/events")
def calendar(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return [e for e in entries(db, "event") if e["college"] == user.college
            and (user.role == "admin" or (e["department"] in (None, user.department)
                 and (user.role in ("hod", "faculty") or e["class_assignment"] in (None, user.class_assignment))))]


@router.get("/department")
def department(user: User = Depends(require_roles("faculty", "hod", "admin")), db: Session = Depends(get_db)):
    chunk = DocumentChunk
    sources = db.execute(select(chunk.source, func.min(chunk.id), chunk.document_hash)
        .where((chunk.college.is_(None) | (chunk.college == user.college)),
               (chunk.department.is_(None) | (chunk.department == user.department)),
               chunk.document_hash.not_in(select(SupersededDocument.document_hash)))
        .group_by(chunk.source, chunk.document_hash).order_by(chunk.source))
    documents = [{"source": name, "version": version,
                  "url": f"/api/workspace/sources/{chunk_id}" if db.scalar(select(SourceFile.document_hash)
                                            .where(SourceFile.document_hash == version)) else None}
                 for name, chunk_id, version in sources]
    counts = []
    if user.role in ("hod", "admin"):
        question = WorkspaceEntry.data["question"].as_string()
        counts = [{"question": q, "count": n} for q, n in db.execute(select(question, func.count())
                  .join(User, WorkspaceEntry.user_id == User.id)
                  .where(WorkspaceEntry.kind == "message", User.college == user.college, User.department == user.department)
                  .group_by(question).order_by(func.count().desc()).limit(10))]
    return {"documents": documents, "questions": counts}


@router.get("/admin/{kind}")
def reports(kind: Literal["queries", "feedback", "documents"], _: User = Depends(require_roles("admin")), db: Session = Depends(get_db)):
    if kind == "documents":
        rows = db.execute(select(DocumentChunk.source, DocumentChunk.document_hash, func.count(DocumentChunk.id),
                                 func.min(DocumentChunk.created_at)).group_by(DocumentChunk.source, DocumentChunk.document_hash))
        archived = set(db.scalars(select(SupersededDocument.document_hash)))
        return [{"source": s, "version": h, "passages": n, "indexed": t, "superseded": h in archived} for s, h, n, t in rows]
    return entries(db, "message" if kind == "queries" else "feedback")



@router.get("/sources/{chunk_id}")
def source_pdf(chunk_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = select(SourceFile.content).join(DocumentChunk, SourceFile.document_hash == DocumentChunk.document_hash).where(DocumentChunk.id == chunk_id)
    if user.role != "admin":
        query = query.where((DocumentChunk.college.is_(None) | (DocumentChunk.college == user.college)),
                            (DocumentChunk.department.is_(None) | (DocumentChunk.department == user.department)))
    pdf = db.scalar(query)
    if pdf is None:
        raise HTTPException(404, "Original PDF unavailable")
    return Response(content=pdf, media_type="application/pdf", headers={"Cache-Control": "private, no-store"})
