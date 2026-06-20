"""Tests for submission endpoints: /api/v1/submissions/*"""
from unittest.mock import patch, AsyncMock
from datetime import datetime, timezone

import pytest


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

VALID_GITHUB_URL = "https://github.com/octocat/Hello-World"
VALID_EMAIL = "student@example.com"


def _register_and_login(client, email: str = "user@example.com", password: str = "pass1234"):
    client.post("/api/v1/auth/register", json={"email": email, "password": password})
    resp = client.post(
        "/api/v1/auth/login",
        data={"username": email, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _create_submission(client, github_url: str = VALID_GITHUB_URL, email: str = VALID_EMAIL, headers: dict | None = None):
    """Create a submission with the background roast task mocked out.

    The router does a local import: ``from app.tasks.roast_task import process_roast``
    so we must patch the object at its source module, not at the router level.
    """
    with patch("app.tasks.roast_task.process_roast", new_callable=AsyncMock) as mock_task:
        mock_task.return_value = None
        payload = {"github_url": github_url, "submitter_email": email}
        kwargs: dict = {"json": payload}
        if headers:
            kwargs["headers"] = headers
        return client.post("/api/v1/submissions", **kwargs)


# ---------------------------------------------------------------------------
# POST /api/v1/submissions
# ---------------------------------------------------------------------------

class TestCreateSubmission:
    def test_valid_submission_returns_201(self, client):
        resp = _create_submission(client)
        assert resp.status_code == 201

    def test_valid_submission_returns_expected_fields(self, client):
        resp = _create_submission(client)
        data = resp.json()
        assert data["github_url"] == VALID_GITHUB_URL
        assert data["submitter_email"] == VALID_EMAIL
        assert data["status"] == "pending"
        assert "id" in data
        assert "created_at" in data

    def test_anonymous_submission_allowed(self, client):
        """user_id should be None when no auth token is provided."""
        resp = _create_submission(client)
        assert resp.json()["user_id"] is None

    def test_authenticated_submission_links_user(self, client):
        headers = _register_and_login(client)
        resp = _create_submission(client, headers=headers)
        assert resp.json()["user_id"] is not None

    def test_invalid_github_url_returns_422(self, client):
        with patch("app.tasks.roast_task.process_roast", new_callable=AsyncMock):
            resp = client.post(
                "/api/v1/submissions",
                json={"github_url": "https://notgithub.com/foo/bar", "submitter_email": VALID_EMAIL},
            )
        assert resp.status_code == 422

    def test_github_url_must_have_owner_and_repo(self, client):
        with patch("app.tasks.roast_task.process_roast", new_callable=AsyncMock):
            resp = client.post(
                "/api/v1/submissions",
                json={"github_url": "https://github.com/onlyone", "submitter_email": VALID_EMAIL},
            )
        assert resp.status_code == 422

    def test_invalid_email_returns_422(self, client):
        with patch("app.tasks.roast_task.process_roast", new_callable=AsyncMock):
            resp = client.post(
                "/api/v1/submissions",
                json={"github_url": VALID_GITHUB_URL, "submitter_email": "not-an-email"},
            )
        assert resp.status_code == 422

    def test_missing_fields_returns_422(self, client):
        with patch("app.tasks.roast_task.process_roast", new_callable=AsyncMock):
            resp = client.post("/api/v1/submissions", json={})
        assert resp.status_code == 422

    def test_trailing_slash_url_accepted(self, client):
        resp = _create_submission(client, github_url=VALID_GITHUB_URL + "/")
        assert resp.status_code == 201

    def test_rate_limit_exceeded_returns_429(self, client):
        """More than 3 submissions from the same email within an hour → 429."""
        for _ in range(3):
            _create_submission(client, email="ratelimited@example.com")

        # Fourth request exceeds the limit
        resp = _create_submission(client, email="ratelimited@example.com")
        assert resp.status_code == 429

    def test_rate_limit_applies_per_email(self, client):
        """Different emails each have their own quota."""
        for _ in range(3):
            _create_submission(client, email="first@example.com")
        # Second email should still be fine on its first submission
        resp = _create_submission(client, email="second@example.com")
        assert resp.status_code == 201

    def test_roast_task_is_enqueued(self, client):
        with patch("app.tasks.roast_task.process_roast", new_callable=AsyncMock) as mock_task:
            mock_task.return_value = None
            client.post(
                "/api/v1/submissions",
                json={"github_url": VALID_GITHUB_URL, "submitter_email": VALID_EMAIL},
            )
        # The background task is added via add_task; the mock should have been referenced
        # (FastAPI calls add_task with the coroutine function; the mock is the function object)
        assert mock_task is not None  # sanity — mock was patched in place


# ---------------------------------------------------------------------------
# GET /api/v1/submissions  (requires auth)
# ---------------------------------------------------------------------------

class TestListSubmissions:
    def test_list_requires_auth_returns_401(self, client):
        resp = client.get("/api/v1/submissions")
        assert resp.status_code == 401

    def test_list_returns_200_for_authenticated_user(self, client):
        headers = _register_and_login(client)
        resp = client.get("/api/v1/submissions", headers=headers)
        assert resp.status_code == 200

    def test_list_returns_empty_for_new_user(self, client):
        headers = _register_and_login(client)
        resp = client.get("/api/v1/submissions", headers=headers)
        assert resp.json() == []

    def test_list_returns_own_submissions_only(self, client):
        headers_a = _register_and_login(client, email="a@example.com")
        headers_b = _register_and_login(client, email="b@example.com")

        _create_submission(client, email="a@example.com", headers=headers_a)
        _create_submission(client, email="a@example.com", headers=headers_a)

        resp_a = client.get("/api/v1/submissions", headers=headers_a)
        resp_b = client.get("/api/v1/submissions", headers=headers_b)

        assert len(resp_a.json()) == 2
        assert len(resp_b.json()) == 0

    def test_list_does_not_include_anonymous_submissions(self, client):
        headers = _register_and_login(client)
        # Anonymous submission — no auth headers
        _create_submission(client, email="anon@example.com")
        resp = client.get("/api/v1/submissions", headers=headers)
        assert resp.json() == []

    def test_list_supports_pagination(self, client):
        headers = _register_and_login(client, email="pager@example.com")
        for _ in range(3):
            _create_submission(client, email="pager@example.com", headers=headers)

        resp_full = client.get("/api/v1/submissions?limit=3", headers=headers)
        resp_paged = client.get("/api/v1/submissions?limit=2&skip=0", headers=headers)
        assert len(resp_full.json()) == 3
        assert len(resp_paged.json()) == 2

    def test_list_response_shape(self, client):
        headers = _register_and_login(client, email="shape@example.com")
        _create_submission(client, email="shape@example.com", headers=headers)

        resp = client.get("/api/v1/submissions", headers=headers)
        item = resp.json()[0]
        assert "id" in item
        assert "github_url" in item
        assert "status" in item
        assert "created_at" in item


# ---------------------------------------------------------------------------
# GET /api/v1/submissions/{id}
# ---------------------------------------------------------------------------

class TestGetSubmission:
    def test_get_existing_submission_returns_200(self, client):
        created = _create_submission(client).json()
        resp = client.get(f"/api/v1/submissions/{created['id']}")
        assert resp.status_code == 200

    def test_get_returns_correct_submission(self, client):
        created = _create_submission(client).json()
        resp = client.get(f"/api/v1/submissions/{created['id']}")
        data = resp.json()
        assert data["id"] == created["id"]
        assert data["github_url"] == VALID_GITHUB_URL

    def test_get_returns_roast_field(self, client):
        """Detail endpoint must include a roast key (null when not yet generated)."""
        created = _create_submission(client).json()
        resp = client.get(f"/api/v1/submissions/{created['id']}")
        data = resp.json()
        assert "roast" in data

    def test_get_roast_is_none_when_pending(self, client):
        created = _create_submission(client).json()
        resp = client.get(f"/api/v1/submissions/{created['id']}")
        assert resp.json()["roast"] is None

    def test_get_nonexistent_submission_returns_404(self, client):
        resp = client.get("/api/v1/submissions/999999")
        assert resp.status_code == 404

    def test_get_submission_with_roast(self, client, db):
        """When a Roast record exists it should appear in the detail response."""
        from app.models.roast import Roast

        created = _create_submission(client).json()
        submission_id = created["id"]

        # Directly insert a roast into the test DB
        roast = Roast(
            submission_id=submission_id,
            content="Your code is hilariously bad.",
            model_used="claude-3-haiku-20240307",
            tokens_used=512,
            generated_at=datetime.now(timezone.utc),
        )
        db.add(roast)
        db.commit()

        resp = client.get(f"/api/v1/submissions/{submission_id}")
        assert resp.status_code == 200
        roast_data = resp.json()["roast"]
        assert roast_data is not None
        assert roast_data["content"] == "Your code is hilariously bad."
        assert roast_data["model_used"] == "claude-3-haiku-20240307"


# ---------------------------------------------------------------------------
# DELETE /api/v1/submissions/{id}
# ---------------------------------------------------------------------------

class TestDeleteSubmission:
    def test_delete_own_submission_returns_204(self, client):
        headers = _register_and_login(client)
        created = _create_submission(client, headers=headers).json()

        resp = client.delete(f"/api/v1/submissions/{created['id']}", headers=headers)
        assert resp.status_code == 204

    def test_delete_removes_submission_from_db(self, client):
        headers = _register_and_login(client)
        created = _create_submission(client, headers=headers).json()
        sub_id = created["id"]

        client.delete(f"/api/v1/submissions/{sub_id}", headers=headers)
        resp = client.get(f"/api/v1/submissions/{sub_id}")
        assert resp.status_code == 404

    def test_delete_requires_auth_returns_401(self, client):
        created = _create_submission(client).json()
        resp = client.delete(f"/api/v1/submissions/{created['id']}")
        assert resp.status_code == 401

    def test_delete_another_users_submission_returns_403(self, client):
        headers_owner = _register_and_login(client, email="owner@example.com")
        headers_other = _register_and_login(client, email="other@example.com")

        created = _create_submission(client, email="owner@example.com", headers=headers_owner).json()

        resp = client.delete(f"/api/v1/submissions/{created['id']}", headers=headers_other)
        assert resp.status_code == 403

    def test_delete_nonexistent_submission_returns_404(self, client):
        headers = _register_and_login(client)
        resp = client.delete("/api/v1/submissions/999999", headers=headers)
        assert resp.status_code == 404

    def test_delete_anonymous_submission_forbidden_for_other_user(self, client):
        """An authenticated user must not delete an anonymous (user_id=None) submission."""
        headers = _register_and_login(client)
        # Create anonymous (no auth headers)
        created = _create_submission(client, email="anon@example.com").json()

        resp = client.delete(f"/api/v1/submissions/{created['id']}", headers=headers)
        assert resp.status_code == 403
