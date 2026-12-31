"""Manage class notices and mark scoped alerts read."""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy import delete, select
from sqlalchemy.orm import Session
from app.auth.dependencies import get_current_user
from app.auth.schemas import NoticeCreate, NoticeResponse
from app.auth.service import list_visible_notices
from app.core.database import get_db
from app.models import Notice, User, WorkspaceEntry
from app.push import notify_class

router = APIRouter(prefix="/workspace/notices", tags=["Class notices"])


def visible(db, user, notice_id, edit=False):
    notice = db.get(Notice, notice_id)
    if not notice or notice.college != user.college:
        raise HTTPException(404, "Notice unavailable")
    if edit:
        if user.role != "admin" and not (user.role == "class_coordinator" and notice.created_by == user.id
            and (notice.department, notice.class_assignment) == (user.department, user.class_assignment)):
            raise HTTPException(403, "Only the publishing coordinator or administrator can manage this notice")
    elif notice not in list_visible_notices(db, user):
        raise HTTPException(404, "Notice unavailable")
    return notice


@router.get("")
def inbox(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    notices = list_visible_notices(db, user)
    read = {entry["notice_id"] for entry in db.scalars(select(WorkspaceEntry.data).where(
        WorkspaceEntry.kind == "read", WorkspaceEntry.user_id == user.id))}
    return [{**NoticeResponse.model_validate(n).model_dump(), "read": n.id in read} for n in notices]


@router.post("/{notice_id}/read")
def mark_read(notice_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    visible(db, user, notice_id)
    # Serialize read markers per recipient.
    db.execute(select(User.id).where(User.id == user.id).with_for_update())
    found = db.scalar(select(WorkspaceEntry.id).where(WorkspaceEntry.kind == "read", WorkspaceEntry.user_id == user.id,
                                                      WorkspaceEntry.data["notice_id"].as_integer() == notice_id))
    if not found:
        db.add(WorkspaceEntry(user_id=user.id, kind="read", data={"notice_id": notice_id}))
        db.commit()
    return {"read": True}


@router.patch("/{notice_id}", response_model=NoticeResponse)
def edit(notice_id: int, data: NoticeCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    notice = visible(db, user, notice_id, edit=True)
    event = db.scalar(select(WorkspaceEntry).where(WorkspaceEntry.kind == "event",
                      WorkspaceEntry.data["notice_id"].as_integer() == notice_id))
    if event:
        event.data = {**event.data, "title": data.title}
    notice.title, notice.body = data.title, data.body
    db.commit()
    return notice


@router.post("/{notice_id}/resend")
def resend(notice_id: int, tasks: BackgroundTasks, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    from app.core.config import settings
    visible(db, user, notice_id, edit=True)
    if not settings.FCM_ENABLED:
        raise HTTPException(503, "Campus push is not configured")
    tasks.add_task(notify_class, notice_id)
    return {"queued": True}


@router.delete("/{notice_id}", status_code=204)
def remove(notice_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.execute(delete(WorkspaceEntry).where(WorkspaceEntry.kind.in_(["event", "read"]),
               WorkspaceEntry.data["notice_id"].as_integer() == notice_id))
    db.delete(visible(db, user, notice_id, edit=True))
    db.commit()

