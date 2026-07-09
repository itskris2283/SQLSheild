import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { Shield, AlertTriangle, Ban } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/layout/Card'
import { api } from '@/services/api'
import { StatsCard } from '@/components/analytics/StatsCard'

export default function Security() {
  const { data, isLoading } = useQuery({
    queryKey: ['security'],
    queryFn: () => api.getSecurity(),
    refetchInterval: 5000,
  })

  const summary = data?.summary

  return (
    <div className="space-y-6">
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <h1 className="text-3xl font-bold tracking-tight">Security</h1>
        <p className="text-muted-foreground mt-1">
          Threats blocked, dangerous queries prevented, and security events.
        </p>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="grid gap-4 md:grid-cols-3"
      >
        <StatsCard
          title="Total Threats Blocked"
          value={summary?.total_threats ?? 0}
          icon={Shield}
          description="Blocked queries"
          variant="warning"
        />
        <StatsCard
          title="Unique Threat Types"
          value={summary?.unique_threat_types ?? 0}
          icon={AlertTriangle}
          description="Different attack patterns"
          variant="destructive"
        />
        <StatsCard
          title="Unique Attempts"
          value={summary?.unique_attempts ?? 0}
          icon={Ban}
          description="Distinct blocked questions"
          variant="destructive"
        />
      </motion.div>

      <div className="grid gap-6 lg:grid-cols-2">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
        >
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <AlertTriangle className="w-4 h-4" />
                Threats by Type
              </CardTitle>
            </CardHeader>
            <CardContent>
              {data?.threats_by_type?.length ? (
                <div className="space-y-2">
                  {data.threats_by_type.map((threat, i) => (
                    <div
                      key={i}
                      className="flex items-center justify-between p-3 rounded-lg bg-muted/50"
                    >
                      <span className="text-sm font-medium">{threat.reason}</span>
                      <span className="text-sm text-muted-foreground">{threat.count}</span>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-sm text-muted-foreground">No threats recorded yet.</p>
              )}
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
                <Ban className="w-4 h-4" />
                Recent Security Events
              </CardTitle>
            </CardHeader>
            <CardContent>
              {isLoading ? (
                <p className="text-sm text-muted-foreground">Loading...</p>
              ) : data?.logs?.length ? (
                <div className="space-y-3 max-h-[400px] overflow-y-auto">
                  {data.logs.map((log) => (
                    <div key={log.id} className="p-3 rounded-lg bg-red-500/5 border border-red-500/10">
                      <div className="flex items-center justify-between mb-1">
                        <span className="text-xs font-medium text-red-500">{log.risk_level}</span>
                        <span className="text-xs text-muted-foreground">
                          {log.created_at
                            ? new Date(log.created_at).toLocaleString()
                            : ''}
                        </span>
                      </div>
                      <p className="text-sm font-medium truncate">{log.question}</p>
                      <p className="text-xs text-muted-foreground truncate">{log.sql_query}</p>
                      <p className="text-xs text-red-400 mt-1">{log.reason}</p>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-sm text-muted-foreground">No security events yet. System is clean.</p>
              )}
            </CardContent>
          </Card>
        </motion.div>
      </div>
    </div>
  )
}
