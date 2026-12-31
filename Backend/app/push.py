"""FCM delivery to active devices within the class notice's scope."""
from functools import lru_cache
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
import jwt
from pydantic import BaseModel, Field
from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session
from app.auth.dependencies import bearer_scheme, get_current_user
from app.core.config import settings
from app.core.database import get_db, SessionLocal
from app.models import AuthKey, Notice, PushDevice, User
from sqlalchemy import func

router = APIRouter(prefix="/devices", tags=["Push notifications"])


@lru_cache
def messaging_app():
    import firebase_admin
    from firebase_admin import credentials
    return firebase_admin.initialize_app(credentials.ApplicationDefault(), name="campus-push")


class Device(BaseModel):
    token: str = Field(min_length=20, max_length=4096)


@router.post("/fcm-token")
def subscribe(data: Device, user: User = Depends(get_current_user),
              credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme), db: Session = Depends(get_db)):
    if not settings.FCM_ENABLED:
        raise HTTPException(503, "Campus push is not configured")
    sid = jwt.decode(credentials.credentials, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM]).get("sid")
    if not sid:
        raise HTTPException(401, "Sign in again to enable notifications")
    db.execute(insert(PushDevice).values(token=data.token, user_id=user.id, session_id=sid)
               .on_conflict_do_update(index_elements=["token"], set_={"user_id": user.id, "session_id": sid}))
    db.commit()
    return {"subscribed": True}


def notify_class(notice_id):
    if not settings.FCM_ENABLED:
        return
    from firebase_admin import messaging
    with SessionLocal() as db:
        notice = db.get(Notice, notice_id)
        if not notice:
            return
        devices = db.scalars(select(PushDevice).join(User, User.id == PushDevice.user_id)
                    .join(AuthKey, AuthKey.digest == PushDevice.session_id)
                    .where(User.is_active.is_(True), AuthKey.expires > func.now(), User.college == notice.college,
                           User.department == notice.department, User.class_assignment == notice.class_assignment))
        for device in devices:
            try:
                messaging.send(messaging.Message(token=device.token, data={"title": "Campus update",
                    "body": "A new class notice is available."}), app=messaging_app())
            except messaging.UnregisteredError:
                db.delete(device)
        db.commit()

