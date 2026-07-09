import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { Clock, CheckCircle, XCircle } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/layout/Card'
import { api } from '@/services/api'

export default function History() {
  const { data, isLoading } = useQuery({
    queryKey: ['history'],
    queryFn: () => api.getHistory(100, 0),
  })

  return (
    <div className="space-y-6">
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <h1 className="text-3xl font-bold tracking-tight">Query History</h1>
        <p className="text-muted-foreground mt-1">
          View all past queries, execution times, and safety status.
        </p>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
      >
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Clock className="w-4 h-4" />
              Recent Activity
            </CardTitle>
          </CardHeader>
          <CardContent>
            {isLoading ? (
              <p className="text-sm text-muted-foreground">Loading...</p>
            ) : data?.items?.length ? (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-border">
                      <th className="text-left py-3 px-2 font-medium text-muted-foreground">Question</th>
                      <th className="text-left py-3 px-2 font-medium text-muted-foreground">Status</th>
                      <th className="text-left py-3 px-2 font-medium text-muted-foreground">Cost</th>
                      <th className="text-left py-3 px-2 font-medium text-muted-foreground">Time</th>
                      <th className="text-left py-3 px-2 font-medium text-muted-foreground">Results</th>
                      <th className="text-left py-3 px-2 font-medium text-muted-foreground">Date</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.items.map((item) => (
                      <tr key={item.id} className="border-b border-border/50 hover:bg-muted/30 transition-colors">
                        <td className="py-3 px-2">
                          <p className="font-medium truncate max-w-[250px]">{item.question}</p>
                          <p className="text-xs text-muted-foreground truncate max-w-[250px]">
                            {item.sql_query}
                          </p>
                        </td>
                        <td className="py-3 px-2">
                          <span
                            className={`inline-flex items-center gap-1 text-xs px-2 py-0.5 rounded-full font-medium ${
                              item.safe
                                ? 'bg-green-500/10 text-green-500'
                                : 'bg-red-500/10 text-red-500'
                            }`}
                          >
                            {item.safe ? (
                              <CheckCircle className="w-3 h-3" />
                            ) : (
                              <XCircle className="w-3 h-3" />
                            )}
                            {item.safe ? 'SAFE' : 'BLOCKED'}
                          </span>
                        </td>
                        <td className="py-3 px-2 text-muted-foreground">{item.cost || '-'}</td>
                        <td className="py-3 px-2 text-muted-foreground">
                          {item.execution_time ? `${(item.execution_time * 1000).toFixed(0)}ms` : '-'}
                        </td>
                        <td className="py-3 px-2 text-muted-foreground">{item.result_count ?? '-'}</td>
                        <td className="py-3 px-2 text-muted-foreground whitespace-nowrap">
                          {item.created_at
                            ? new Date(item.created_at).toLocaleDateString()
                            : '-'}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <p className="text-sm text-muted-foreground">No query history yet.</p>
            )}
          </CardContent>
        </Card>
      </motion.div>
    </div>
  )
}
