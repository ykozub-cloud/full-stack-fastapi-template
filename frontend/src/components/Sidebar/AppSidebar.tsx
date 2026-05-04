import { BarChart3, Briefcase, Home, Users } from "lucide-react"

import { SidebarAppearance } from "@/components/Common/Appearance"
import { Logo } from "@/components/Common/Logo"
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarHeader,
} from "@/components/ui/sidebar"
import useAuth from "@/hooks/useAuth"
import { Permission, usePermissions } from "@/lib/permissions"
import { type Item, Main } from "./Main"
import { User } from "./User"

type GuardedItem = Item & { perm: Permission | null }

const ALL_ITEMS: GuardedItem[] = [
  { icon: Home, title: "Dashboard", path: "/", perm: null },
  { icon: Briefcase, title: "Items", path: "/items", perm: null },
  {
    icon: BarChart3,
    title: "Insights",
    path: "/insights",
    perm: Permission.METRICS_VIEW,
  },
  { icon: Users, title: "Admin", path: "/admin", perm: Permission.USERS_LIST },
]

export function AppSidebar() {
  const { user: currentUser } = useAuth()
  const { can } = usePermissions()

  const items: Item[] = ALL_ITEMS.filter(
    (i) => i.perm === null || can(i.perm),
  ).map(({ perm: _perm, ...item }) => item)

  return (
    <Sidebar collapsible="icon">
      <SidebarHeader className="px-4 py-6 group-data-[collapsible=icon]:px-0 group-data-[collapsible=icon]:items-center">
        <Logo variant="responsive" />
      </SidebarHeader>
      <SidebarContent>
        <Main items={items} />
      </SidebarContent>
      <SidebarFooter>
        <SidebarAppearance />
        <User user={currentUser} />
      </SidebarFooter>
    </Sidebar>
  )
}

export default AppSidebar
