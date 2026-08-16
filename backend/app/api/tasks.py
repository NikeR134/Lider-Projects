from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import MentorTask, Student, User
from app.schemas import TaskCreate, TaskUpdate
from app.security import current_user

router=APIRouter()


@router.get("")
def list_tasks(db:Session=Depends(get_db), user:User=Depends(current_user)):
    return db.scalars(select(MentorTask).where(MentorTask.mentor_id==user.id).order_by(MentorTask.completed, MentorTask.created_at.desc())).all()


@router.post("")
def create_task(data:TaskCreate, db:Session=Depends(get_db), user:User=Depends(current_user)):
    if not db.get(Student,data.student_id): raise HTTPException(404,"Ученик не найден")
    t=MentorTask(mentor_id=user.id,student_id=data.student_id,text=data.text)
    db.add(t);db.commit();db.refresh(t);return t


@router.patch("/{task_id}")
def update_task(task_id:int,data:TaskUpdate,db:Session=Depends(get_db),user:User=Depends(current_user)):
    t=db.get(MentorTask,task_id)
    if not t or t.mentor_id!=user.id: raise HTTPException(404,"Задача не найдена")
    t.completed=data.completed;t.completed_at=datetime.utcnow() if data.completed else None
    db.commit();db.refresh(t);return t


@router.delete("/{task_id}")
def delete_task(task_id:int,db:Session=Depends(get_db),user:User=Depends(current_user)):
    t=db.get(MentorTask,task_id)
    if not t or t.mentor_id!=user.id: raise HTTPException(404,"Задача не найдена")
    db.delete(t);db.commit();return {"ok":True}
