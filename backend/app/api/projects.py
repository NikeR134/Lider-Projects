from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db import get_db
from app.models import Project, ProjectFile, ProjectHistory, ProjectComment, Student, User, Notification, Student
from app.schemas import ProjectCreate, ProjectUpdate, CommentCreate
from app.security import current_user, admin_required
from app.notification_manager import send_notification
import asyncio

router = APIRouter()


def accessible(project: Project, user: User):
    if user.role == "admin":
        return
    if project.mentor_id != user.id:
        raise HTTPException(status_code=403, detail="Нет доступа к проекту")


def validate_project_refs(data, db: Session):
    if not db.get(Student, data.student_id):
        raise HTTPException(400, "Ученик не найден")
    for model, field, label in [
        (__import__("app.models", fromlist=["Direction"]).Direction, data.direction_id, "Направление"),
        (__import__("app.models", fromlist=["AcademicYear"]).AcademicYear, data.academic_year_id, "Учебный год"),
    ]:
        if not db.get(model, field):
            raise HTTPException(400, f"{label} не найден")


@router.get("")
def list_projects(db: Session = Depends(get_db), user: User = Depends(current_user)):
    q = (
        select(Project)
        .join(Student)
        .where(Student.active == True)
        .order_by(Project.created_at.desc())
    )
    if user.role != "admin":
        q = q.where(Project.mentor_id == user.id)
    return db.scalars(q).all()


@router.post("")
def create_project(data: ProjectCreate, db: Session = Depends(get_db), user: User = Depends(current_user)):
    validate_project_refs(data, db)
    project = Project(**data.model_dump(), mentor_id=user.id, status="На проверке", completed_stage=0)
    db.add(project)
    db.flush()
    db.add(ProjectHistory(project_id=project.id, author_id=user.id,
                          action="Проект создан и автоматически отправлен на проверку"))
    db.commit()
    db.refresh(project)
    return project


@router.post("/{project_id}/comments")
def add_comment(project_id: int, data: CommentCreate, db: Session = Depends(get_db),
                user: User = Depends(admin_required)):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(404, "Проект не найден")

    comment = ProjectComment(
        project_id=project.id,
        author_id=user.id,
        text=data.text.strip()
    )
    db.add(comment)

    db.add(ProjectHistory(
        project_id=project.id,
        author_id=user.id,
        action="Администратор добавил комментарий"
    ))

    student = db.get(Student, project.student_id)

    db.add(Notification(
        user_id=project.mentor_id,
        title=f'Комментарий к проекту "{project.title}" ({student.full_name})',
        text=data.text.strip()
    ))

    db.commit()
    db.refresh(comment)

    return comment


@router.patch("/{project_id}")
def update_project(project_id: int, data: ProjectUpdate, db: Session = Depends(get_db),
                   user: User = Depends(current_user)):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(404, "Проект не найден")
    if user.role == "admin":
        raise HTTPException(403, "Администратор не может редактировать проект")
    accessible(project, user)
    validate_project_refs(data, db)

    for key, value in data.model_dump().items():
        setattr(project, key, value)

    # После исправлений проект снова попадает на проверку.
    if project.status == "Требуют правок":
        project.status = "На проверке"

    db.add(ProjectHistory(project_id=project.id, author_id=user.id,
                          action="Научный руководитель изменил проект; проект отправлен на проверку"))

    # Уведомляем администраторов о повторной отправке проекта
    if project.status == "На проверке":
        admins = db.scalars(
            select(User).where(User.role == "admin")
        ).all()

        for admin in admins:
            db.add(Notification(
                user_id=admin.id,
                title=f'Проект "{project.title}" отправлен на проверку',
                text=f'Научный руководитель отправил проект на повторную проверку'
            ))

    db.commit()
    db.refresh(project)
    return project


@router.get("/{project_id}")
def get_project(project_id: int, db: Session = Depends(get_db),
                user: User = Depends(current_user)):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(404, "Проект не найден")

    accessible(project, user)
    return project


@router.get("/{project_id}/comments")
def comments(project_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(404, "Проект не найден")
    accessible(project, user)
    return db.scalars(
        select(ProjectComment)
        .where(ProjectComment.project_id == project_id)
        .order_by(ProjectComment.created_at.desc())
    ).all()


@router.post("/{project_id}/comments")
def add_comment(project_id: int, data: CommentCreate, db: Session = Depends(get_db),
                user: User = Depends(admin_required)):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(404, "Проект не найден")

    student = db.get(Student, project.student_id)

    comment = ProjectComment(project_id=project.id, author_id=user.id, text=data.text.strip())
    db.add(comment)
    db.add(ProjectHistory(
   	 project_id=project.id,
    	author_id=user.id,
    	action="Администратор добавил комментарий"
    ))

    db.add(Notification(
    	user_id=project.mentor_id,
    	title=f'Комментарий к проекту "{project.title}" ({student.full_name})',
    	text=data.text.strip()
    ))

    db.commit()
    db.refresh(comment)
    return comment


@router.get("/{project_id}/files")
def files(project_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(404, "Проект не найден")
    accessible(project, user)
    return db.scalars(select(ProjectFile).where(ProjectFile.project_id == project_id)).all()


@router.post("/{project_id}/files")
async def upload_file(project_id: int, file: UploadFile = File(...),
                      db: Session = Depends(get_db), user: User = Depends(current_user)):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(404, "Проект не найден")
    accessible(project, user)

    original = Path(file.filename or "file").name
    ext = Path(original).suffix.lower()
    if ext not in settings.allowed_extensions:
        raise HTTPException(400, f"Тип файла {ext or '(без расширения)'} не разрешён")

    max_bytes = settings.max_file_size_mb * 1024 * 1024
    storage = Path(settings.storage_path)
    storage.mkdir(parents=True, exist_ok=True)

    stored = f"{uuid4().hex}{ext}"
    target = storage / stored
    size = 0

    try:
        with target.open("wb") as out:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                if size > max_bytes:
                    target.unlink(missing_ok=True)
                    raise HTTPException(413, f"Файл больше {settings.max_file_size_mb} МБ")
                out.write(chunk)
    except HTTPException:
        raise
    except Exception:
        target.unlink(missing_ok=True)
        raise HTTPException(500, "Не удалось сохранить файл")

    pf = ProjectFile(project_id=project.id, original_name=original, stored_name=stored,
                     mime_type=file.content_type, size=size)
    db.add(pf)
    db.add(ProjectHistory(project_id=project.id, author_id=user.id,
                          action=f"Добавлен файл: {original}"))
    db.commit()
    db.refresh(pf)
    return pf


@router.get("/{project_id}/files/{file_id}/download")
def download_file(project_id: int, file_id: int, db: Session = Depends(get_db),
                  user: User = Depends(current_user)):
    project = db.get(Project, project_id)
    pf = db.get(ProjectFile, file_id)
    if not project or not pf or pf.project_id != project_id:
        raise HTTPException(404, "Файл не найден")
    accessible(project, user)
    target = Path(settings.storage_path) / pf.stored_name
    if not target.exists():
        raise HTTPException(404, "Файл отсутствует на сервере")
    return FileResponse(target, filename=pf.original_name,
                        media_type=pf.mime_type or "application/octet-stream")


@router.delete("/{project_id}/files/{file_id}")
def delete_file(project_id: int, file_id: int, db: Session = Depends(get_db),
                user: User = Depends(current_user)):
    project = db.get(Project, project_id)
    pf = db.get(ProjectFile, file_id)
    if not project or not pf or pf.project_id != project_id:
        raise HTTPException(404, "Файл не найден")
    accessible(project, user)
    target = Path(settings.storage_path) / pf.stored_name
    target.unlink(missing_ok=True)
    db.delete(pf)
    db.add(ProjectHistory(project_id=project.id, author_id=user.id,
                          action=f"Удалён файл: {pf.original_name}"))
    db.commit()
    return {"ok": True}
