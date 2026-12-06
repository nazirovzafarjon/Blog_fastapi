from tests.conftest import USER


def test_register_success(client):
    res = client.post("/auth/register", json=USER)
    assert res.status_code == 201
    assert res.json()["email"] == USER["email"]
    assert "password" not in res.json()
    assert "password_hash" not in res.json()


def test_register_duplicate_email(client):
    client.post("/auth/register", json=USER)
    res = client.post("/auth/register", json={**USER, "username": "other"})
    assert res.status_code == 400


def test_register_duplicate_username(client):
    client.post("/auth/register", json=USER)
    res = client.post("/auth/register", json={**USER, "email": "other@example.com"})
    assert res.status_code == 400


def test_login_success(client):
    client.post("/auth/register", json=USER)
    res = client.post("/auth/login", json={"email": USER["email"], "password": USER["password"]})
    assert res.status_code == 200
    assert res.json()["token_type"] == "bearer"


def test_login_wrong_password(client):
    client.post("/auth/register", json=USER)
    res = client.post("/auth/login", json={"email": USER["email"], "password": "wrong-password"})
    assert res.status_code == 401


def test_login_unknown_email(client):
    res = client.post("/auth/login", json={"email": "nobody@example.com", "password": "secret123"})
    assert res.status_code == 401
