"""Tests for auth endpoints: /api/v1/auth/*"""
import pytest


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def register(client, email: str = "test@example.com", password: str = "testpass123", full_name: str | None = None):
    payload = {"email": email, "password": password}
    if full_name:
        payload["full_name"] = full_name
    return client.post("/api/v1/auth/register", json=payload)


def login(client, email: str = "test@example.com", password: str = "testpass123"):
    return client.post(
        "/api/v1/auth/login",
        data={"username": email, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )


def get_auth_headers(client, email: str = "test@example.com", password: str = "testpass123") -> dict:
    register(client, email, password)
    resp = login(client, email, password)
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


# ---------------------------------------------------------------------------
# POST /api/v1/auth/register
# ---------------------------------------------------------------------------

class TestRegister:
    def test_register_new_user_returns_201(self, client):
        resp = register(client)
        assert resp.status_code == 201

    def test_register_returns_user_fields(self, client):
        resp = register(client, full_name="Alice")
        data = resp.json()
        assert data["email"] == "test@example.com"
        assert "id" in data
        assert "is_active" in data
        assert "role" in data
        assert "created_at" in data

    def test_register_full_name_stored(self, client):
        resp = register(client, full_name="Bob Smith")
        assert resp.json()["full_name"] == "Bob Smith"

    def test_register_duplicate_email_returns_409(self, client):
        register(client)
        resp = register(client)
        assert resp.status_code == 409

    def test_register_duplicate_email_error_message(self, client):
        register(client)
        resp = register(client)
        assert "already registered" in resp.json()["detail"].lower()

    def test_register_invalid_email_returns_422(self, client):
        resp = client.post("/api/v1/auth/register", json={"email": "not-an-email", "password": "pass123"})
        assert resp.status_code == 422

    def test_register_missing_password_returns_422(self, client):
        resp = client.post("/api/v1/auth/register", json={"email": "a@example.com"})
        assert resp.status_code == 422


# ---------------------------------------------------------------------------
# POST /api/v1/auth/login
# ---------------------------------------------------------------------------

class TestLogin:
    def test_login_valid_credentials_returns_200(self, client):
        register(client)
        resp = login(client)
        assert resp.status_code == 200

    def test_login_returns_tokens(self, client):
        register(client)
        resp = login(client)
        data = resp.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    def test_login_wrong_password_returns_401(self, client):
        register(client)
        resp = login(client, password="wrongpassword")
        assert resp.status_code == 401

    def test_login_nonexistent_user_returns_401(self, client):
        resp = login(client, email="nobody@example.com")
        assert resp.status_code == 401

    def test_login_invalid_credentials_error_message(self, client):
        register(client)
        resp = login(client, password="badpass")
        assert "invalid" in resp.json()["detail"].lower()

    def test_login_form_encoded_required(self, client):
        # JSON body should not work for OAuth2 form endpoint
        register(client)
        resp = client.post("/api/v1/auth/login", json={"username": "test@example.com", "password": "testpass123"})
        assert resp.status_code == 422


# ---------------------------------------------------------------------------
# POST /api/v1/auth/refresh
# ---------------------------------------------------------------------------

class TestRefresh:
    def test_refresh_with_valid_token_returns_200(self, client):
        register(client)
        login_resp = login(client)
        refresh_token = login_resp.json()["refresh_token"]

        resp = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
        assert resp.status_code == 200

    def test_refresh_returns_new_tokens(self, client):
        register(client)
        login_resp = login(client)
        refresh_token = login_resp.json()["refresh_token"]

        resp = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
        data = resp.json()
        assert "access_token" in data
        assert "refresh_token" in data

    def test_refresh_rotates_token(self, client):
        """The new refresh token must differ from the old one (token rotation)."""
        register(client)
        login_resp = login(client)
        old_refresh = login_resp.json()["refresh_token"]

        resp = client.post("/api/v1/auth/refresh", json={"refresh_token": old_refresh})
        new_refresh = resp.json()["refresh_token"]
        assert old_refresh != new_refresh

    def test_refresh_used_token_cannot_be_reused(self, client):
        register(client)
        login_resp = login(client)
        refresh_token = login_resp.json()["refresh_token"]

        client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
        # Using the same (now revoked) token again should fail
        resp = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
        assert resp.status_code == 401

    def test_refresh_invalid_token_returns_401(self, client):
        resp = client.post("/api/v1/auth/refresh", json={"refresh_token": "not.a.valid.jwt"})
        assert resp.status_code == 401

    def test_refresh_access_token_rejected(self, client):
        """An access token must not be accepted as a refresh token."""
        register(client)
        login_resp = login(client)
        access_token = login_resp.json()["access_token"]

        resp = client.post("/api/v1/auth/refresh", json={"refresh_token": access_token})
        assert resp.status_code == 401


# ---------------------------------------------------------------------------
# POST /api/v1/auth/logout
# ---------------------------------------------------------------------------

class TestLogout:
    def test_logout_returns_200(self, client):
        register(client)
        login_resp = login(client)
        refresh_token = login_resp.json()["refresh_token"]

        resp = client.post("/api/v1/auth/logout", json={"refresh_token": refresh_token})
        assert resp.status_code == 200

    def test_logout_returns_message(self, client):
        register(client)
        login_resp = login(client)
        refresh_token = login_resp.json()["refresh_token"]

        resp = client.post("/api/v1/auth/logout", json={"refresh_token": refresh_token})
        assert "message" in resp.json()

    def test_logout_invalidates_refresh_token(self, client):
        """After logout the refresh token should be revoked."""
        register(client)
        login_resp = login(client)
        refresh_token = login_resp.json()["refresh_token"]

        client.post("/api/v1/auth/logout", json={"refresh_token": refresh_token})
        resp = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
        assert resp.status_code == 401

    def test_logout_with_invalid_token_does_not_error(self, client):
        """Logging out with an unknown token is a no-op and should not crash."""
        resp = client.post("/api/v1/auth/logout", json={"refresh_token": "some.random.token"})
        assert resp.status_code == 200


# ---------------------------------------------------------------------------
# GET /api/v1/auth/me
# ---------------------------------------------------------------------------

class TestMe:
    def test_me_authenticated_returns_200(self, client):
        headers = get_auth_headers(client)
        resp = client.get("/api/v1/auth/me", headers=headers)
        assert resp.status_code == 200

    def test_me_returns_correct_email(self, client):
        headers = get_auth_headers(client, email="me@example.com")
        resp = client.get("/api/v1/auth/me", headers=headers)
        assert resp.json()["email"] == "me@example.com"

    def test_me_returns_user_fields(self, client):
        headers = get_auth_headers(client)
        resp = client.get("/api/v1/auth/me", headers=headers)
        data = resp.json()
        assert "id" in data
        assert "email" in data
        assert "is_active" in data
        assert "role" in data

    def test_me_unauthenticated_returns_401(self, client):
        resp = client.get("/api/v1/auth/me")
        assert resp.status_code == 401

    def test_me_invalid_token_returns_401(self, client):
        resp = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer invalid.token.here"})
        assert resp.status_code == 401

    def test_me_bearer_prefix_required(self, client):
        headers = get_auth_headers(client)
        # Strip the "Bearer " prefix — raw token should not work
        raw_token = headers["Authorization"].split(" ", 1)[1]
        resp = client.get("/api/v1/auth/me", headers={"Authorization": raw_token})
        assert resp.status_code == 401
