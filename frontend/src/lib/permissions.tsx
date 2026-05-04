/**
 * Permission model — must mirror backend/app/core/permissions.py.
 *
 * If you change the backend map, change this file in the same PR.
 * Drift is caught early because TypeScript builds will fail anywhere
 * a removed permission is still referenced.
 */

import type { ReactNode } from "react"

import useAuth from "@/hooks/useAuth"

export type Role = "admin" | "manager" | "member"

export const Permission = {
  USERS_LIST: "users.list",
  USERS_CREATE: "users.create",
  USERS_READ_ANY: "users.read.any",
  USERS_UPDATE_ANY: "users.update.any",
  USERS_DELETE_ANY: "users.delete.any",
  METRICS_VIEW: "metrics.view",
  PROFILE_READ_OWN: "profile.read.own",
  PROFILE_UPDATE_OWN: "profile.update.own",
} as const
export type Permission = (typeof Permission)[keyof typeof Permission]

const ALL_PERMISSIONS: Permission[] = Object.values(Permission)

export const ROLE_PERMISSIONS: Record<Role, ReadonlySet<Permission>> = {
  admin: new Set(ALL_PERMISSIONS),
  manager: new Set([
    Permission.USERS_LIST,
    Permission.USERS_READ_ANY,
    Permission.METRICS_VIEW,
    Permission.PROFILE_READ_OWN,
    Permission.PROFILE_UPDATE_OWN,
  ]),
  member: new Set([Permission.PROFILE_READ_OWN, Permission.PROFILE_UPDATE_OWN]),
}

export function hasPermission(
  role: Role | undefined,
  perm: Permission,
): boolean {
  return ROLE_PERMISSIONS[role ?? "member"].has(perm)
}

/** Hook for components: derives role + a `can(perm)` helper from the auth state. */
export function usePermissions() {
  const { user } = useAuth()
  const role = (user?.role ?? "member") as Role
  return {
    role,
    can: (perm: Permission) => hasPermission(role, perm),
  }
}

interface AuthorizedProps {
  perm: Permission
  children: ReactNode
  fallback?: ReactNode
}

/** Gate a slice of UI on a permission. Renders `fallback` (default: nothing) when denied. */
export function Authorized({
  perm,
  children,
  fallback = null,
}: AuthorizedProps) {
  const { can } = usePermissions()
  return <>{can(perm) ? children : fallback}</>
}
