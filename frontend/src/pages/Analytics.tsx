import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { BarChart3, PieChart, TrendingUp } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/layout/Card'
import { api } from '@/services/api'
import { StatsCard } from '@/components/analytics/StatsCard'
import { DailyChart } from '@/components/analytics/DailyChart'
import { CostDistributionChart } from '@/components/analytics/CostDistributionChart'
import { TopTablesChart } from '@/components/analytics/TopTablesChart'

export default function Analytics() {
  const { data, isLoading } = useQuery({
    queryKey: ['analytics'],
    queryFn: () => api.getAnalytics(),
    refetchInterval: 15000,
  })

  const overview = data?.overview

  return (
    <div className="space-y-6">
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <h1 className="text-3xl font-bold tracking-tight">Analytics</h1>
        <p className="text-muted-foreground mt-1">
          Query performance, usage patterns, and system metrics.
        </p>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="grid gap-4 md:grid-cols-2 lg:grid-cols-4"
      >
        <StatsCard title="Total Queries" value={overview?.total_queries ?? 0} icon={BarChart3} description="All time" />
        <StatsCard title="Avg Time" value={`${(overview?.avg_execution_time ?? 0).toFixed(2)}s`} icon={TrendingUp} description="Per query" />
        <StatsCard title="Blocked" value={overview?.blocked_queries ?? 0} icon={PieChart} description="Prevented" variant="warning" />
        <StatsCard title="Failed" value={overview?.failed_queries ?? 0} icon={PieChart} description="Errors" variant="destructive" />
      </motion.div>

      {isLoading ? (
        <p className="text-sm text-muted-foreground">Loading analytics...</p>
      ) : (
        <div className="grid gap-6 lg:grid-cols-2">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
          >
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <TrendingUp className="w-4 h-4" />
                  Daily Query Activity
                </CardTitle>
              </CardHeader>
              <CardContent>
                <DailyChart data={data?.daily_activity ?? []} />
              </CardContent>
            </Card>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
          >
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <PieChart className="w-4 h-4" />
                  Cost Distribution
                </CardTitle>
              </CardHeader>
              <CardContent>
                <CostDistributionChart data={data?.cost_distribution ?? []} />
              </CardContent>
            </Card>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
          >
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <BarChart3 className="w-4 h-4" />
                  Most Queried Tables
                </CardTitle>
              </CardHeader>
              <CardContent>
                <TopTablesChart data={data?.top_tables ?? []} />
              </CardContent>
            </Card>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.5 }}
          >
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <BarChart3 className="w-4 h-4" />
                  System Metrics
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {data?.metrics && (
                    <div className="grid grid-cols-2 gap-2 text-sm">
                      {Object.entries(data.metrics.counters || {}).map(([key, value]) => (
                        <div key={key} className="p-2 rounded bg-muted/50">
                          <span className="text-muted-foreground">{key}:</span>{' '}
                          <span className="font-medium">{String(value)}</span>
                        </div>
                      ))}
                    </div>
                  )}
                  {!data?.metrics?.counters && (
                    <p className="text-sm text-muted-foreground">No metric data available yet.</p>
                  )}
                </div>
              </CardContent>
            </Card>
          </motion.div>
        </div>
      )}
    </div>
  )
}
