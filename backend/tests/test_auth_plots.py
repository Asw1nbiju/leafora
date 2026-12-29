import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

# Each test run uses a fresh in-memory database, so tests never touch real data.
engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def fresh_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


client = TestClient(app)
PLOT = {"plot_name": "Plot 1", "district": "Thiruvananthapuram", "soil_type": "Laterite", "area_cents": 50, "crop": "banana"}


def register_and_login(email="a@example.com"):
    client.post("/auth/register", json={"name": "Asha", "email": email, "password": "secret12"})
    r = client.post("/auth/login", data={"username": email, "password": "secret12"})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_register_and_duplicate():
    r = client.post("/auth/register", json={"name": "Asha", "email": "a@example.com", "password": "secret12"})
    assert r.status_code == 201 and "password" not in r.json()
    r = client.post("/auth/register", json={"name": "Asha", "email": "A@example.com", "password": "secret12"})
    assert r.status_code == 409


def test_login_wrong_password():
    register_and_login()
    r = client.post("/auth/login", data={"username": "a@example.com", "password": "wrong"})
    assert r.status_code == 401


def test_me_requires_token():
    assert client.get("/auth/me").status_code == 401
    h = register_and_login()
    assert client.get("/auth/me", headers=h).json()["email"] == "a@example.com"


def test_plot_crud():
    h = register_and_login()
    r = client.post("/plots", json=PLOT, headers=h)
    assert r.status_code == 201
    pid = r.json()["id"]
    assert len(client.get("/plots", headers=h).json()) == 1
    r = client.put(f"/plots/{pid}", json={"crop": "rice"}, headers=h)
    assert r.json()["crop"] == "rice" and r.json()["plot_name"] == "Plot 1"
    assert client.delete(f"/plots/{pid}", headers=h).status_code == 204
    assert client.get(f"/plots/{pid}", headers=h).status_code == 404


def test_invalid_crop_rejected():
    h = register_and_login()
    r = client.post("/plots", json={**PLOT, "crop": "mango"}, headers=h)
    assert r.status_code == 422


def test_farmer_cannot_see_another_farmers_plot():
    h1 = register_and_login("one@example.com")
    h2 = register_and_login("two@example.com")
    pid = client.post("/plots", json=PLOT, headers=h1).json()["id"]
    assert client.get(f"/plots/{pid}", headers=h2).status_code == 404
    assert client.delete(f"/plots/{pid}", headers=h2).status_code == 404
    assert client.get("/plots", headers=h2).json() == []
