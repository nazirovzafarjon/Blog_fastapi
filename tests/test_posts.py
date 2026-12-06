import uuid

from tests.conftest import register_and_login

POST = {"title": "My First Post", "content": "Hello world, this is my first post.", "image_url": None}


def test_create_post_requires_auth(client):
    assert client.post("/posts", json=POST).status_code == 401


def test_create_and_read_post(client, auth_headers):
    created = client.post("/posts", json=POST, headers=auth_headers)
    assert created.status_code == 201

    res = client.get(f"/posts/{created.json()['id']}")
    assert res.status_code == 200
    assert res.json()["title"] == POST["title"]


def test_duplicate_titles_are_allowed(client, auth_headers):
    first = client.post("/posts", json=POST, headers=auth_headers)
    second = client.post("/posts", json=POST, headers=auth_headers)
    assert first.status_code == second.status_code == 201
    assert first.json()["id"] != second.json()["id"]


def test_owner_can_update_post(client, auth_headers):
    post_id = client.post("/posts", json=POST, headers=auth_headers).json()["id"]
    res = client.patch(f"/posts/{post_id}", json={"title": "Updated"}, headers=auth_headers)
    assert res.status_code == 200
    assert res.json()["title"] == "Updated"


def test_other_user_cannot_modify_post(client, auth_headers):
    post_id = client.post("/posts", json=POST, headers=auth_headers).json()["id"]
    other = register_and_login(client, username="other", email="other@example.com")

    assert client.patch(f"/posts/{post_id}", json={"title": "Hacked"}, headers=other).status_code == 403
    assert client.delete(f"/posts/{post_id}", headers=other).status_code == 403


def test_soft_deleted_post_is_hidden(client, auth_headers):
    post_id = client.post("/posts", json=POST, headers=auth_headers).json()["id"]

    assert client.delete(f"/posts/{post_id}", headers=auth_headers).status_code == 204
    assert client.get(f"/posts/{post_id}").status_code == 404


def test_get_missing_post(client):
    assert client.get(f"/posts/{uuid.uuid4()}").status_code == 404
