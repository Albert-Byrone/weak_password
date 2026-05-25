import pytest
from fastapi.testclient import TestClient
from app.main import app, TOKENS

@pytest.fixture(autouse=True)
def reset_state():
    TOKENS.clear(); yield; TOKENS.clear()

@pytest.fixture
def client(): return TestClient(app)

def login(c, u, p): return c.post(f"/auth/login?username={u}&password={p}").json()["token"]

@pytest.fixture
def alice_token(client): return login(client, "alice", "pass-alice")
@pytest.fixture
def bob_token(client):   return login(client, "bob", "pass-bob")
@pytest.fixture
def admin_token(client): return login(client, "admin", "pass-admin")
