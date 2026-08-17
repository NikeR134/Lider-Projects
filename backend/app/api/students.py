
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Student, StudentPersonalData, StudentDocument, User
from app.schemas import StudentCreate, StudentUpdate, StudentPersonalDataCreate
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


@router.get("/{student_id}/personal-data")
def get_personal_data(
    student_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):
    student = db.get(Student, student_id)

    if not student:
        raise HTTPException(404, "Ученик не найден")

    if user.role != "admin" and student.created_by != user.id:
        raise HTTPException(403, "Нет доступа")

    data = db.scalar(
        select(StudentPersonalData)
        .where(StudentPersonalData.student_id == student_id)
    )

    return data


@router.put("/{student_id}/personal-data")
def save_personal_data(
    student_id: int,
    data: StudentPersonalDataCreate,
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):
    student = db.get(Student, student_id)

    if not student:
        raise HTTPException(404, "Ученик не найден")

    if user.role != "admin" and student.created_by != user.id:
        raise HTTPException(403, "Нет доступа")

    personal = db.scalar(
        select(StudentPersonalData)
        .where(StudentPersonalData.student_id == student_id)
    )

    if personal:
        for key, value in data.model_dump().items():
            setattr(personal, key, value)
    else:
        personal = StudentPersonalData(
            student_id=student_id,
            **data.model_dump()
        )
        db.add(personal)

    db.commit()
    db.refresh(personal)

    return personal


@router.get("/{student_id}/documents")
def list_documents(
    student_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):
    student = db.get(Student, student_id)

    if not student:
        raise HTTPException(404, "Ученик не найден")

    if user.role != "admin" and student.created_by != user.id:
        raise HTTPException(403, "Нет доступа")

    return db.scalars(
        select(StudentDocument)
        .where(StudentDocument.student_id == student_id)
        .order_by(StudentDocument.uploaded_at.desc())
    ).all()


@router.post("/{student_id}/documents")
async def upload_document(
    student_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):
    student = db.get(Student, student_id)

    if not student:
        raise HTTPException(404, "Ученик не найден")

    if user.role != "admin" and student.created_by != user.id:
        raise HTTPException(403, "Нет доступа")

    import uuid
    from pathlib import Path

    storage = Path("storage")
    storage.mkdir(exist_ok=True)

    stored_name = str(uuid.uuid4()) + "_" + file.filename

    content = await file.read()

    (storage / stored_name).write_bytes(content)

    doc = StudentDocument(
        student_id=student_id,
        original_name=file.filename,
        stored_name=stored_name,
        mime_type=file.content_type,
        size=len(content)
    )

    db.add(doc)
    db.commit()
    db.refresh(doc)

    return doc


@router.delete("/documents/{document_id}")
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):
    doc = db.get(StudentDocument, document_id)

    if not doc:
        raise HTTPException(404, "Документ не найден")

    student = db.get(Student, doc.student_id)

    if user.role != "admin" and student.created_by != user.id:
        raise HTTPException(403, "Нет доступа")

    from pathlib import Path

    path = Path("storage") / doc.stored_name

    if path.exists():
        path.unlink()

    db.delete(doc)
    db.commit()

    return {"ok": True}


@router.get("/documents/{document_id}/download")
def download_document(
    document_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(current_user)
):
    from fastapi.responses import FileResponse
    from pathlib import Path

    doc = db.get(StudentDocument, document_id)

    if not doc:
        raise HTTPException(404, "Документ не найден")

    student = db.get(Student, doc.student_id)

    if user.role != "admin" and student.created_by != user.id:
        raise HTTPException(403, "Нет доступа")

    path = Path("storage") / doc.stored_name

    if not path.exists():
        raise HTTPException(404, "Файл отсутствует")

    return FileResponse(
        path,
        filename=doc.original_name
    )
