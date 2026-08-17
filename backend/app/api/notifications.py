from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Notification, User
from app.security import current_user

router=APIRouter()

@router.get("")
def list_notifications(db:Session=Depends(get_db), user:User=Depends(current_user)):
    return db.scalars(select(Notification).where(Notification.user_id==user.id).order_by(Notification.read, Notification.created_at.desc())).all()

@router.post("/{notification_id}/read")
def mark_read(notification_id:int, db:Session=Depends(get_db), user:User=Depends(current_user)):
    n=db.get(Notification, notification_id)
    if not n or n.user_id!=user.id: raise HTTPException(404,"Уведомление не найдено")
    n.read=True;db.commit();db.refresh(n);return n

@router.post("/read-all")
def read_all(db:Session=Depends(get_db), user:User=Depends(current_user)):
    items=db.scalars(select(Notification).where(Notification.user_id==user.id, Notification.read==False)).all()
    for n in items:n.read=True
    db.commit();return {"ok":True,"count":len(items)}


@router.get("/unread-count")
def unread_count(
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):
    count = db.scalar(
        select(func.count())
        .select_from(Notification)
        .where(
            Notification.user_id == user.id,
            Notification.read == False
        )
    )

    return {"count": count}
