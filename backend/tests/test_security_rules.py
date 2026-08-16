import os
os.environ["DATABASE_URL"] = "sqlite:///./test_lider.db"
os.environ["JWT_SECRET"] = "test-secret"
os.environ["OWNER_EMAIL"] = "putinzena@gmail.com"

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

def test_owner_and_regular_registration_roles():
    owner = client.post("/api/auth/register", json={
        "full_name": "Owner", "email": "putinzena@gmail.com",
        "password": "StrongPass123!"
    })
    assert owner.status_code in (200, 409)

    mentor = client.post("/api/auth/register", json={
        "full_name": "Mentor", "email": "mentor-test@example.com",
        "password": "StrongPass123!"
    })
    assert mentor.status_code in (200, 409)

    for email, expected in [
        ("putinzena@gmail.com", "admin"),
        ("mentor-test@example.com", "mentor"),
    ]:
        login = client.post("/api/auth/login", json={
            "email": email, "password": "StrongPass123!"
        })
        assert login.status_code == 200
        token = login.json()["access_token"]
        me = client.get("/api/auth/me",
                        headers={"Authorization": f"Bearer {token}"})
        assert me.status_code == 200
        assert me.json()["role"] == expected
