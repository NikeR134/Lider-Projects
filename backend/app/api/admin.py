
from io import BytesIO

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from openpyxl import Workbook
from sqlalchemy import select, or_
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import (
    Notification,
    Project, ProjectHistory, User, Student, Branch, Direction,
    SchoolClass, AcademicYear
)
from app.schemas import UserCreate, UserUpdate, StudentCreate, StudentUpdate, ProjectResult
from app.security import admin_required, hash_password
from app.core.config import settings
from app.notification_manager import send_notification

router = APIRouter()


@router.get("/projects/review")
def review_queue(branch_id: int, stage: int, db: Session = Depends(get_db),
                 user: User = Depends(admin_required)):
    if stage not in (1, 2, 3):
        raise HTTPException(400, "Этап должен быть 1, 2 или 3")
    q = (
        select(Project)
        .join(Student, Project.student_id == Student.id)
        .where(
            Project.status == "На проверке",
            Project.completed_stage == stage - 1,
            Student.branch_id == branch_id,
        )
        .order_by(Project.created_at)
    )
    return db.scalars(q).all()


@router.post("/projects/{project_id}/complete-stage/{stage}")
def complete_stage(project_id: int, stage: int, db: Session = Depends(get_db),
                   user: User = Depends(admin_required)):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(404, "Проект не найден")
    if stage != project.completed_stage + 1 or stage not in (1, 2, 3):
        raise HTTPException(400, "Этапы должны проходить последовательно")
    project.completed_stage = stage
    project.status = "Одобрен" if stage == 3 else "На проверке"
    db.add(ProjectHistory(project_id=project.id, author_id=user.id,
                          action=f"Администратор отметил пройденным этап {stage}"))
    db.commit()
    db.refresh(project)
    return project



@router.post("/projects/{project_id}/result")
def set_project_result(
    project_id: int,
    data: ProjectResult,
    db: Session = Depends(get_db),
    user: User = Depends(admin_required)
):
    project = db.get(Project, project_id)

    if not project:
        raise HTTPException(404, "Проект не найден")

    if data.place not in (1, 2, 3):
        raise HTTPException(400, "Место может быть только 1, 2 или 3")

    project.result_place = data.place
    project.completed_stage = 3
    project.status = "Одобрен"

    db.add(ProjectHistory(
        project_id=project.id,
        author_id=user.id,
        action=f"Администратор присвоил проекту {data.place} место"
    ))

    db.commit()
    db.refresh(project)

    return project


@router.post("/projects/{project_id}/return")
def return_for_fix(project_id: int,
                   background_tasks: BackgroundTasks,
                   db: Session = Depends(get_db),
                   user: User = Depends(admin_required)):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(404, "Проект не найден")
    project.status = "Требуют правок"
    db.add(ProjectHistory(project_id=project.id, author_id=user.id,
                          action="Администратор вернул проект на исправление"))

    db.add(Notification(
        user_id=project.mentor_id,
        title=f'Проект "{project.title}" возвращён на исправление',
        text="Администратор отправил проект на доработку"
    ))

    background_tasks.add_task(
        send_notification,
        project.mentor_id,
        {
            "title": f'Проект "{project.title}" возвращён на исправление',
            "text": "Администратор отправил проект на доработку"
        }
    )

    db.commit()
    db.refresh(project)
    return project


@router.get("/users")
def list_users(db: Session = Depends(get_db), user: User = Depends(admin_required)):
    return db.scalars(
    select(User)
    .where(or_(User.active == True, User.active.is_(None)))
    .order_by(User.full_name)
).all()


@router.post("/users")
def create_user(data: UserCreate, db: Session = Depends(get_db),
                user: User = Depends(admin_required)):
    if data.role not in ("mentor", "admin"):
        raise HTTPException(400, "Недопустимая роль")
    if db.scalar(select(User).where(User.email == data.email)):
        raise HTTPException(409, "Пользователь с таким email уже существует")
    obj = User(email=data.email, password_hash=hash_password(data.password),
               full_name=data.full_name.strip(), phone=data.phone,
               role=data.role, branch_id=data.branch_id)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.patch("/users/{user_id}")
def update_user(user_id: int, data: UserUpdate, db: Session = Depends(get_db),
                user: User = Depends(admin_required)):
    obj = db.get(User, user_id)
    if not obj:
        raise HTTPException(404, "Пользователь не найден")
    owner_email = settings.owner_email.lower().strip()
    if obj.email.lower() == owner_email:
        obj.role = "admin"
        obj.active = True
    if data.full_name is not None: obj.full_name = data.full_name.strip()
    if data.phone is not None: obj.phone = data.phone
    if data.branch_id is not None: obj.branch_id = data.branch_id
    if data.active is not None and obj.email.lower() != owner_email: obj.active = data.active
    if data.password: obj.password_hash = hash_password(data.password)
    if data.role is not None and obj.email.lower() != owner_email:
        if data.role not in ("mentor", "admin"):
            raise HTTPException(400, "Недопустимая роль")
        obj.role = data.role
    db.commit(); db.refresh(obj)
    return obj






@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(admin_required)
):
    obj = db.get(User, user_id)

    if not obj:
        raise HTTPException(
            status_code=404,
            detail="Пользователь не найден"
        )

    if obj.id == user.id:
        raise HTTPException(
            status_code=400,
            detail="Нельзя удалить самого себя"
        )

    obj.active = False

    db.commit()

    return {"status": "deleted"}



def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(admin_required)
):
    obj = db.get(User, user_id)

    if not obj:
        raise HTTPException(
            status_code=404,
            detail="Пользователь не найден"
        )

    if obj.id == user.id:
        raise HTTPException(
            status_code=400,
            detail="Нельзя удалить самого себя"
        )

    obj.active = False

    db.commit()

    return {
        "status": "deleted"
    }




@router.get("/students")
def list_students(db: Session = Depends(get_db), user: User = Depends(admin_required)):
    return db.scalars(
        select(Student)
        .where(Student.active == True)
        .order_by(Student.full_name)
    ).all()


@router.post("/students")
def create_student(data: StudentCreate, db: Session = Depends(get_db),
                   user: User = Depends(admin_required)):
    if not db.get(SchoolClass, data.class_id):
        raise HTTPException(400, "Класс не найден")
    if not db.get(Branch, data.branch_id):
        raise HTTPException(400, "Филиал не найден")
    obj = Student(full_name=data.full_name.strip(), class_id=data.class_id,
                  branch_id=data.branch_id, created_by=user.id)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.patch("/students/{student_id}")
def update_student(student_id: int, data: StudentUpdate, db: Session = Depends(get_db),
                   user: User = Depends(admin_required)):
    obj = db.get(Student, student_id)
    if not obj:
        raise HTTPException(404, "Ученик не найден")
    if data.full_name is not None: obj.full_name = data.full_name.strip()
    if data.class_id is not None: obj.class_id = data.class_id
    if data.branch_id is not None: obj.branch_id = data.branch_id
    if data.active is not None: obj.active = data.active
    db.commit()
    db.refresh(obj)
    return obj


@router.get("/statistics")
def statistics(db: Session = Depends(get_db), user: User = Depends(admin_required)):
    projects = db.scalars(
        select(Project)
        .join(Student)
        .where(Student.active == True)
    ).all()
    students = db.scalars(select(Student)).all()
    branches = db.scalars(select(Branch)).all()
    directions = db.scalars(select(Direction)).all()
    return {
        "projects_total": len(projects),
        "students_total": len(students),
        "review": sum(p.status == "На проверке" for p in projects),
        "fix": sum(p.status == "Требуют правок" for p in projects),
        "approved": sum(p.status == "Одобрен" for p in projects),
        "stages": {
            "idea": sum(p.completed_stage >= 1 for p in projects),
            "predefense": sum(p.completed_stage >= 2 for p in projects),
            "defense": sum(p.completed_stage >= 3 for p in projects),
        },
        "by_branch": {
            b.code: sum(1 for p in projects
                        if (st := db.get(Student, p.student_id)) and st.branch_id == b.id)
            for b in branches
        },
        "by_direction": {
            d.name: sum(1 for p in projects if p.direction_id == d.id)
            for d in directions
        },
    }


@router.get("/statistics/export")
def export_statistics(db: Session = Depends(get_db),
                      user: User = Depends(admin_required)):
    wb = Workbook()
    ws = wb.active
    ws.title = "Проекты"
    ws.append(["ID", "Проект", "Ученик", "Филиал", "Класс", "Статус",
               "Пройденный этап", "Направление", "Учебный год"])
    stages = ["Не пройден", "Защита идеи", "Предзащита проекта", "Защита проекта"]
    branches = {x.id: x.code for x in db.scalars(select(Branch)).all()}
    classes = {x.id: x.name for x in db.scalars(select(SchoolClass)).all()}
    directions = {x.id: x.name for x in db.scalars(select(Direction)).all()}
    years = {x.id: x.name for x in db.scalars(select(AcademicYear)).all()}
    students = {x.id: x for x in db.scalars(select(Student)).all()}

    for p in db.scalars(select(Project).order_by(Project.created_at)).all():
        st = students.get(p.student_id)
        ws.append([
            p.id, p.title, st.full_name if st else "",
            branches.get(st.branch_id, "") if st else "",
            classes.get(st.class_id, "") if st else "",
            p.status, stages[p.completed_stage],
            directions.get(p.direction_id, ""),
            years.get(p.academic_year_id, ""),
        ])

    for col in ws.columns:
        letter = col[0].column_letter
        ws.column_dimensions[letter].width = min(
            max(max(len(str(c.value or "")) for c in col) + 2, 10), 45
        )

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=lider_statistics.xlsx"},
    )
