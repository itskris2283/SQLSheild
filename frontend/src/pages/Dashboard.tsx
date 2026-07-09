import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { Terminal, ShieldCheck, BarChart3, History as HistoryIcon, AlertTriangle, Database } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/layout/Card'
import { api } from '@/services/api'
import { StatsCard } from '@/components/analytics/StatsCard'

const fadeIn = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0 },
}

export default function Dashboard() {
  const { data: analytics } = useQuery({
    queryKey: ['analytics'],
    queryFn: () => api.getAnalytics(),
    refetchInterval: 10000,
  })

  const { data: history } = useQuery({
    queryKey: ['history', 5],
    queryFn: () => api.getHistory(5, 0),
  })

  const { data: security } = useQuery({
    queryKey: ['security'],
    queryFn: () => api.getSecurity(),
  })

  const overview = analytics?.overview
  const blockedCount = security?.summary?.total_threats ?? overview?.blocked_queries ?? 0

  return (
    <div className="space-y-6">
      <motion.div {...fadeIn} transition={{ duration: 0.3 }}>
        <h1 className="text-3xl font-bold tracking-tight">Dashboard</h1>
        <p className="text-muted-foreground mt-1">
          SQLShield Enterprise — secure, explainable text-to-SQL
        </p>
      </motion.div>

      <motion.div
        {...fadeIn}
        transition={{ duration: 0.3, delay: 0.1 }}
        className="grid gap-4 md:grid-cols-2 lg:grid-cols-4"
      >
        <StatsCard
          title="Total Queries"
          value={overview?.total_queries ?? 0}
          icon={Terminal}
          description="All-time queries executed"
        />
        <StatsCard
          title="Avg. Execution Time"
          value={`${(overview?.avg_execution_time ?? 0).toFixed(2)}s`}
          icon={BarChart3}
          description="Average query duration"
        />
        <StatsCard
          title="Blocked Queries"
          value={blockedCount}
          icon={ShieldCheck}
          description="Threats prevented"
          variant="warning"
        />
        <StatsCard
          title="Failed Queries"
          value={overview?.failed_queries ?? 0}
          icon={AlertTriangle}
          description="Queries with errors"
          variant="destructive"
        />
      </motion.div>

      <div className="grid gap-6 lg:grid-cols-2">
        <motion.div {...fadeIn} transition={{ duration: 0.3, delay: 0.2 }}>
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <HistoryIcon className="w-4 h-4" />
                Recent Queries
              </CardTitle>
            </CardHeader>
            <CardContent>
              {history?.items?.length ? (
                <div className="space-y-3">
                  {history.items.slice(0, 5).map((item) => (
                    <div
                      key={item.id}
                      className="flex items-center justify-between p-3 rounded-lg bg-muted/50"
                    >
                      <div className="flex-1 min-w-0">
                        <p className="text-sm font-medium truncate">{item.question}</p>
                        <p className="text-xs text-muted-foreground truncate">
                          {item.sql_query}
                        </p>
                      </div>
                      <div className="flex items-center gap-2 ml-4">
                        <span
                          className={`text-xs px-2 py-0.5 rounded-full font-medium ${
                            item.safe
                              ? 'bg-green-500/10 text-green-500'
                              : 'bg-red-500/10 text-red-500'
                          }`}
                        >
                          {item.safe ? 'SAFE' : 'BLOCKED'}
                        </span>
                        {item.execution_time && (
                          <span className="text-xs text-muted-foreground">
                            {(item.execution_time * 1000).toFixed(0)}ms
                          </span>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-sm text-muted-foreground">No queries yet. Try the Playground!</p>
              )}
            </CardContent>
          </Card>
        </motion.div>

        <motion.div {...fadeIn} transition={{ duration: 0.3, delay: 0.3 }}>
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Database className="w-4 h-4" />
                Schema Overview
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div className="p-3 rounded-lg bg-muted/50">
                  <p className="text-sm font-medium">Tables Available</p>
                  <p className="text-xs text-muted-foreground mt-1">
                    customers, products, sales, inventory, suppliers, orders
                  </p>
                </div>
                <div className="p-3 rounded-lg bg-muted/50">
                  <p className="text-sm font-medium">Example Questions</p>
                  <ul className="text-xs text-muted-foreground mt-1 space-y-1">
                    <li>"Show battery sales in Q1"</li>
                    <li>"Top 10 customers by revenue"</li>
                    <li>"Products with low stock"</li>
                    <li>"Monthly sales trends"</li>
                  </ul>
                </div>
              </div>
            </CardContent>
          </Card>
        </motion.div>
      </div>
    </div>
  )
}
