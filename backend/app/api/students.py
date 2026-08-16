
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Student, User
from app.schemas import StudentCreate, StudentUpdate
from app.security import current_user

router = APIRouter()


@router.get("")
def list_students(db: Session = Depends(get_db), user: User = Depends(current_user)):
    q = select(Student).where(Student.active == True)
    if user.role != "admin":
        q = q.where(Student.created_by == user.id)
    return db.scalars(q).all()


@router.post("")
def create_student(
    data: StudentCreate,
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    if user.role != "admin" and data.branch_id != user.branch_id:
        raise HTTPException(status_code=403, detail="Нельзя добавить ученика другого филиала")

    student = Student(**data.model_dump(), created_by=user.id)
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


@router.patch("/{student_id}")
def update_student(
    student_id: int,
    data: StudentUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    student = db.get(Student, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Ученик не найден")

    if user.role != "admin" and student.created_by != user.id:
        raise HTTPException(status_code=403, detail="Нет доступа к ученику")

    if user.role != "admin" and data.branch_id is not None and data.branch_id != user.branch_id:
        raise HTTPException(status_code=403, detail="Нельзя изменить филиал на другой")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(student, key, value)

    db.commit()
    db.refresh(student)
    return student


@router.get("/{student_id}")
def get_student(
    student_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
):
    student = db.get(Student, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Ученик не найден")
    if user.role != "admin" and student.created_by != user.id:
        raise HTTPException(status_code=403, detail="Нет доступа к ученику")
    return student

@router.delete("/{student_id}")
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):
    student = db.get(Student, student_id)

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Ученик не найден"
        )

    if user.role != "admin" and student.created_by != user.id:
        raise HTTPException(
            status_code=403,
            detail="Нет доступа к ученику"
        )

    student.active = False

    db.commit()

    return {
        "status": "deleted"
    }
