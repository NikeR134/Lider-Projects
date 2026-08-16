from app.db import SessionLocal
from app.models import Branch, SchoolClass, AcademicYear, Direction, User
from app.security import hash_password
from app.core.config import settings

db = SessionLocal()

try:
    # Seed reference data first and commit it before using generated IDs.
    for code in ["КС", "ПМ", "СТС", "РС", "КПС", "КПМ"]:
        obj = db.query(Branch).filter_by(code=code).first()
        if not obj:
            db.add(Branch(code=code, name=code))

    for name in ["5А", "5Б", "6А", "6Б", "7А", "7Б", "8А", "8Б", "8В", "9А", "9Б"]:
        if not db.query(SchoolClass).filter_by(name=name).first():
            db.add(SchoolClass(name=name))

    for name in ["2025–2026", "2026–2027"]:
        if not db.query(AcademicYear).filter_by(name=name).first():
            db.add(AcademicYear(name=name))

    for name in ["IT", "Исследовательское", "Инженерное", "Робототехника", "Техническое", "Химия"]:
        if not db.query(Direction).filter_by(name=name).first():
            db.add(Direction(name=name))

    db.commit()

    owner_email = settings.owner_email.lower().strip()
    owner = db.query(User).filter_by(email=owner_email).first()
    if owner:
        owner.role = "admin"
        owner.active = True
    else:
        db.add(User(
            email=owner_email,
            password_hash=hash_password("ChangeMe123!"),
            full_name="Владелец системы",
            role="admin",
            active=True,
        ))

    db.commit()

    # Demo mentor is only created if it does not exist.
    mentor = db.query(User).filter_by(email="mentor@lider.local").first()
    if not mentor:
        branch = db.query(Branch).filter_by(code="КС").first()
        if branch is None:
            raise RuntimeError("Не удалось создать/найти филиал КС")
        db.add(User(
            email="mentor@lider.local",
            password_hash=hash_password("Mentor123!"),
            full_name="Научный руководитель",
            role="mentor",
            branch_id=branch.id,
            active=True,
        ))
        db.commit()

    print("Seed complete")
finally:
    db.close()
