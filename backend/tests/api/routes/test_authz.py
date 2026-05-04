"""Authorization matrix — verifies the documented permission matrix end-to-end.

Each case logs in as one of the three seeded users and hits a protected
route, asserting the expected status code. This file is the authoritative
ground truth for the README's permission matrix; the matrix and this file
must stay in lockstep.
"""

from __future__ import annotations

from collections.abc import Generator
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from app import crud
from app.core.config import settings
from app.models import User, UserCreate
from tests.utils.utils import random_email, random_lower_string

# (auth_fixture, method, path, body_provider, expected_status)
# body_provider is a callable so each case constructs a fresh body.
GLOBAL_MATRIX: list[tuple[str, str, str, Any, int]] = [
    # GET /users/  — list users (admin + manager only)
    ("superuser_token_headers",   "GET",   f"{settings.API_V1_STR}/users/",           None, 200),
    ("manager_token_headers",     "GET",   f"{settings.API_V1_STR}/users/",           None, 200),
    ("normal_user_token_headers", "GET",   f"{settings.API_V1_STR}/users/",           None, 403),

    # POST /users/ — create user (admin only)
    ("superuser_token_headers",   "POST",  f"{settings.API_V1_STR}/users/",
        lambda: {"email": "matrix-admin-create@example.com", "password": "12345678"}, 200),
    ("manager_token_headers",     "POST",  f"{settings.API_V1_STR}/users/",
        lambda: {"email": "matrix-manager-create@example.com", "password": "12345678"}, 403),
    ("normal_user_token_headers", "POST",  f"{settings.API_V1_STR}/users/",
        lambda: {"email": "matrix-member-create@example.com", "password": "12345678"}, 403),

    # GET /metrics/insights — admin + manager
    ("superuser_token_headers",   "GET",   f"{settings.API_V1_STR}/metrics/insights", None, 200),
    ("manager_token_headers",     "GET",   f"{settings.API_V1_STR}/metrics/insights", None, 200),
    ("normal_user_token_headers", "GET",   f"{settings.API_V1_STR}/metrics/insights", None, 403),

    # /users/me — all roles can read; member can update their own profile
    ("superuser_token_headers",   "GET",   f"{settings.API_V1_STR}/users/me",         None, 200),
    ("manager_token_headers",     "GET",   f"{settings.API_V1_STR}/users/me",         None, 200),
    ("normal_user_token_headers", "GET",   f"{settings.API_V1_STR}/users/me",         None, 200),
    ("normal_user_token_headers", "PATCH", f"{settings.API_V1_STR}/users/me",
        lambda: {"full_name": "Member Updated"}, 200),
]


@pytest.mark.parametrize("auth_fixture,method,path,body_provider,expected", GLOBAL_MATRIX)
def test_authz_matrix_global(
    request: pytest.FixtureRequest,
    client: TestClient,
    auth_fixture: str,
    method: str,
    path: str,
    body_provider: Any,
    expected: int,
) -> None:
    headers = request.getfixturevalue(auth_fixture)
    body = body_provider() if callable(body_provider) else None
    response = client.request(method, path, headers=headers, json=body)
    assert response.status_code == expected, (
        f"{auth_fixture} {method} {path} -> {response.status_code} "
        f"(expected {expected}): {response.text}"
    )


# --- Per-user-id matrix ----------------------------------------------------
#
# These cases need a target user that is *not* the requesting user, so a
# fixture builds one and we parametrize against its id.

@pytest.fixture
def target_user_id(db: Session) -> Generator[str, None, None]:
    """Create a fresh target user for /users/{id} authorization tests."""
    target = crud.create_user(
        session=db,
        user_create=UserCreate(
            email=random_email(),
            password=random_lower_string(),
            full_name="Authz Matrix Target",
        ),
    )
    yield str(target.id)
    db_user = db.get(User, target.id)
    if db_user is not None:
        db.delete(db_user)
        db.commit()


# (auth_fixture, method, expected_status_for_other_user)
USER_ID_MATRIX: list[tuple[str, str, int]] = [
    # GET /users/{id} — read another user
    ("superuser_token_headers",   "GET",    200),
    ("manager_token_headers",     "GET",    200),
    ("normal_user_token_headers", "GET",    403),

    # PATCH /users/{id} — update another user (admin only)
    ("superuser_token_headers",   "PATCH",  200),
    ("manager_token_headers",     "PATCH",  403),
    ("normal_user_token_headers", "PATCH",  403),

    # DELETE /users/{id} — delete another user (admin only)
    # Note: admin-delete is intentionally excluded here because deleting the
    # target user would invalidate the fixture for the next case in the same
    # session-scoped DB. It is exercised by `test_delete_user_super_user`
    # in test_users.py which runs in isolation.
    ("manager_token_headers",     "DELETE", 403),
    ("normal_user_token_headers", "DELETE", 403),
]


@pytest.mark.parametrize("auth_fixture,method,expected", USER_ID_MATRIX)
def test_authz_matrix_user_id(
    request: pytest.FixtureRequest,
    client: TestClient,
    target_user_id: str,
    auth_fixture: str,
    method: str,
    expected: int,
) -> None:
    headers = request.getfixturevalue(auth_fixture)
    body: dict[str, Any] | None = (
        {"full_name": "Patched by matrix"} if method == "PATCH" else None
    )
    response = client.request(
        method,
        f"{settings.API_V1_STR}/users/{target_user_id}",
        headers=headers,
        json=body,
    )
    assert response.status_code == expected, (
        f"{auth_fixture} {method} /users/{{id}} -> {response.status_code} "
        f"(expected {expected}): {response.text}"
    )


def test_member_can_read_own_profile_via_id(
    client: TestClient,
    normal_user_token_headers: dict[str, str],
) -> None:
    """A member without USERS_READ_ANY can still GET /users/{their_own_id}."""
    me = client.get(
        f"{settings.API_V1_STR}/users/me", headers=normal_user_token_headers
    ).json()
    response = client.get(
        f"{settings.API_V1_STR}/users/{me['id']}", headers=normal_user_token_headers
    )
    assert response.status_code == 200
    assert response.json()["id"] == me["id"]


def test_member_cannot_self_elevate_via_patch_me(
    client: TestClient,
    normal_user_token_headers: dict[str, str],
) -> None:
    """PATCH /users/me uses UserUpdateMe, which has no `role` field. Even if
    the client sends one, the user's role on the server must not change."""
    response = client.patch(
        f"{settings.API_V1_STR}/users/me",
        headers=normal_user_token_headers,
        json={"full_name": "Sneaky", "role": "admin"},
    )
    assert response.status_code == 200
    me = client.get(
        f"{settings.API_V1_STR}/users/me", headers=normal_user_token_headers
    ).json()
    assert me["role"] == "member", (
        f"Member self-elevated via PATCH /users/me — got role={me['role']}"
    )
