from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Branch, SchoolClass, AcademicYear, Direction, User
from app.schemas import DictionaryCreate
from app.security import admin_required

router=APIRouter()


@router.get("")
def dictionaries(db:Session=Depends(get_db)):
    return {
        "branches": db.scalars(select(Branch).where(Branch.active == True)).all(),
        "classes": db.scalars(select(SchoolClass)).all(),
        "academic_years": db.scalars(select(AcademicYear)).all(),
        "directions": db.scalars(select(Direction).where(Direction.active == True)).all(),
    }


@router.post("/directions")
def add_direction(data:DictionaryCreate, db:Session=Depends(get_db), user:User=Depends(admin_required)):
    d=Direction(name=data.name)
    db.add(d);db.commit();db.refresh(d)
    return d


@router.post("/branches")
def add_branch(data:DictionaryCreate, db:Session=Depends(get_db), user:User=Depends(admin_required)):
    code=data.name.strip()
    b=Branch(code=code,name=code)
    db.add(b);db.commit();db.refresh(b)
    return b


@router.post("/classes")
def add_class(data:DictionaryCreate, db:Session=Depends(get_db), user:User=Depends(admin_required)):
    c=SchoolClass(name=data.name.strip())
    db.add(c);db.commit();db.refresh(c)
    return c


@router.post("/academic-years")
def add_year(data:DictionaryCreate, db:Session=Depends(get_db), user:User=Depends(admin_required)):
    y=AcademicYear(name=data.name.strip())
    db.add(y);db.commit();db.refresh(y)
    return y
