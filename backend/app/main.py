from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.db import Base, engine
from app.api import auth, projects, students, dictionaries, tasks, admin, notifications

app = FastAPI(
    title="Лидер: Проекты API",
    version="1.0.0",
    description="API системы проектной деятельности гимназии",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["Авторизация"])
app.include_router(projects.router, prefix="/api/projects", tags=["Проекты"])
app.include_router(students.router, prefix="/api/students", tags=["Ученики"])
app.include_router(dictionaries.router, prefix="/api/dictionaries", tags=["Справочники"])
app.include_router(tasks.router, prefix="/api/tasks", tags=["Задачи"])
app.include_router(admin.router, prefix="/api/admin", tags=["Администратор"])
app.include_router(notifications.router, prefix="/api/notifications", tags=["Уведомления"])


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/health")
def health():
    return {"status": "ok", "service": "lider-projects"}
