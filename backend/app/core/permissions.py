"""Permission model — single source of truth for authorization.

Roles map to a fixed set of permissions. Route handlers depend on
`require_permission(...)` (in `app.api.deps`) which calls `has_permission`
to decide whether a request is allowed.

Adding a new role means adding one line to `ROLE_PERMISSIONS`.
Adding a new permission means adding one entry to `Permission` and
listing it under each role that should have it.
"""

from enum import Enum


class Role(str, Enum):
    ADMIN = "admin"
    MANAGER = "manager"
    MEMBER = "member"


class Permission(str, Enum):
    USERS_LIST = "users.list"
    USERS_CREATE = "users.create"
    USERS_READ_ANY = "users.read.any"
    USERS_UPDATE_ANY = "users.update.any"
    USERS_DELETE_ANY = "users.delete.any"
    METRICS_VIEW = "metrics.view"
    PROFILE_READ_OWN = "profile.read.own"
    PROFILE_UPDATE_OWN = "profile.update.own"


ROLE_PERMISSIONS: dict[Role, frozenset[Permission]] = {
    Role.ADMIN: frozenset(Permission),
    Role.MANAGER: frozenset(
        {
            Permission.USERS_LIST,
            Permission.USERS_READ_ANY,
            Permission.METRICS_VIEW,
            Permission.PROFILE_READ_OWN,
            Permission.PROFILE_UPDATE_OWN,
        }
    ),
    Role.MEMBER: frozenset(
        {
            Permission.PROFILE_READ_OWN,
            Permission.PROFILE_UPDATE_OWN,
        }
    ),
}


def has_permission(role: Role, perm: Permission) -> bool:
    """Return True if `role` is granted `perm` by `ROLE_PERMISSIONS`."""
    return perm in ROLE_PERMISSIONS[role]
