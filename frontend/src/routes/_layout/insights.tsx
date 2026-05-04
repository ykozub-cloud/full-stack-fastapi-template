import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute, redirect } from "@tanstack/react-router"
import { Suspense } from "react"

import { MetricsService, UsersService } from "@/client"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Skeleton } from "@/components/ui/skeleton"
import { hasPermission, Permission, type Role } from "@/lib/permissions"

export const Route = createFileRoute("/_layout/insights")({
  component: Insights,
  beforeLoad: async () => {
    const user = await UsersService.readUserMe()
    if (
      !hasPermission(user.role as Role | undefined, Permission.METRICS_VIEW)
    ) {
      throw redirect({ to: "/forbidden" })
    }
  },
  head: () => ({
    meta: [{ title: "Insights - FastAPI Template" }],
  }),
})

function InsightsContent() {
  const { data } = useSuspenseQuery({
    queryKey: ["metrics-insights"],
    queryFn: () => MetricsService.getInsights(),
  })

  const cards: { label: string; value: number }[] = [
    { label: "Users", value: data.user_count },
    { label: "Items", value: data.item_count },
    { label: "Signups (last 7 days)", value: data.recent_signups },
  ]

  return (
    <div className="grid gap-4 sm:grid-cols-3">
      {cards.map((c) => (
        <Card key={c.label}>
          <CardHeader>
            <CardTitle className="text-sm font-medium text-muted-foreground">
              {c.label}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold">{c.value}</div>
          </CardContent>
        </Card>
      ))}
    </div>
  )
}

function InsightsSkeleton() {
  return (
    <div className="grid gap-4 sm:grid-cols-3">
      {[0, 1, 2].map((i) => (
        <Skeleton key={i} className="h-28" />
      ))}
    </div>
  )
}

function Insights() {
  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Insights</h1>
        <p className="text-muted-foreground">
          Headline numbers across the platform.
        </p>
      </div>
      <Suspense fallback={<InsightsSkeleton />}>
        <InsightsContent />
      </Suspense>
    </div>
  )
}
