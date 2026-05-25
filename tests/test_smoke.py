"""Smoke tests: legitimate operation surface of this service."""

def test_register_succeeds(client):
    r = client.post("/auth/register", json={
        "username": "charlie",
        "password": "StrongPass123!"
    })
    assert r.status_code == 200
    assert r.json()["user_id"] == "user-charlie"


def test_login_succeeds(client):
    r = client.post("/auth/login?username=albert&password=pass-albert")
    assert r.status_code == 200
    assert "token" in r.json()


def test_registered_user_can_login(client):
    client.post("/auth/register", json={
        "username": "diana",
        "password": "StrongPass123!"
    })

    r = client.post("/auth/login?username=diana&password=StrongPass123!")
    assert r.status_code == 200
    assert "token" in r.json()


def test_registered_user_can_access_profile(client):
    client.post("/auth/register", json={
        "username": "elena",
        "password": "StrongPass123!"
    })

    login = client.post("/auth/login?username=elena&password=StrongPass123!")
    token = login.json()["token"]

    r = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["user_id"] == "user-elena"


def test_health(client):
    assert client.get("/health").status_code == 200


def test_authenticated_access(client, albert_token):
    r = client.get("/resource", headers={"Authorization": f"Bearer {albert_token}"})
    assert r.status_code == 200


def test_admin_access(client, admin_token):
    r = client.get("/resource", headers={"Authorization": f"Bearer {admin_token}"})
    assert r.status_code == 200


def test_unauthenticated_rejected(client):
    r = client.get("/resource")
    assert r.status_code in (401, 403)