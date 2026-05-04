import { createFileRoute, Link } from "@tanstack/react-router"
import { ShieldOff } from "lucide-react"

import { Button } from "@/components/ui/button"

export const Route = createFileRoute("/_layout/forbidden")({
  component: Forbidden,
  head: () => ({
    meta: [{ title: "Access Denied - FastAPI Template" }],
  }),
})

function Forbidden() {
  return (
    <div className="flex flex-col items-center justify-center gap-4 py-16 text-center">
      <ShieldOff className="size-12 text-muted-foreground" />
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Access denied</h1>
        <p className="text-muted-foreground max-w-md">
          You don&apos;t have permission to view this page. If you think this is
          a mistake, contact your administrator.
        </p>
      </div>
      <Button asChild>
        <Link to="/">Go to dashboard</Link>
      </Button>
    </div>
  )
}
