from pydantic import BaseModel, ConfigDict, EmailStr


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    full_name: str
    phone: str | None
    role: str
    branch_id: int | None
    active: bool


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    phone: str | None = None
    role: str = "mentor"
    branch_id: int | None = None


class UserUpdate(BaseModel):
    full_name: str | None = None
    phone: str | None = None
    branch_id: int | None = None
    active: bool | None = None
    password: str | None = None
    role: str | None = None


class StudentCreate(BaseModel):
    full_name: str
    class_id: int
    branch_id: int


class StudentUpdate(BaseModel):
    full_name: str | None = None
    class_id: int | None = None
    branch_id: int | None = None
    active: bool | None = None


class ProjectCreate(BaseModel):
    title: str
    student_id: int
    direction_id: int
    academic_year_id: int
    project_type: str | None = None
    description: str | None = None
    relevance: str | None = None
    goal: str | None = None
    tasks_text: str | None = None
    expected_result: str | None = None


class ProjectUpdate(ProjectCreate):
    pass


class CommentCreate(BaseModel):
    text: str


class TaskCreate(BaseModel):
    student_id: int
    text: str


class TaskUpdate(BaseModel):
    completed: bool


class DictionaryCreate(BaseModel):
    name: str
