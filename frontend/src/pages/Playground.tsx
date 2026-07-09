import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { Send, Shield, AlertTriangle, CheckCircle, Loader2, Database, Code } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/layout/Card'
import { api, QueryResult } from '@/services/api'
import { ResultsTable } from '@/components/tables/ResultsTable'
import { ChartView } from '@/components/charts/ChartView'
import MonacoEditor from '@monaco-editor/react'

export default function Playground() {
  const [question, setQuestion] = useState('')
  const [result, setResult] = useState<QueryResult | null>(null)

  const queryMutation = useMutation({
    mutationFn: (q: string) => api.query({ question: q }),
    onSuccess: (data) => setResult(data),
  })

  const handleSubmit = () => {
    if (!question.trim()) return
    queryMutation.mutate(question)
  }

  const hasResults = result?.results?.rows && result.results.rows.length > 0
  const chartData = hasResults ? result!.results.rows : []

  return (
    <div className="space-y-6">
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <h1 className="text-3xl font-bold tracking-tight">Playground</h1>
        <p className="text-muted-foreground mt-1">
          Ask questions in natural language and get safe, validated SQL results.
        </p>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
      >
        <Card>
          <CardContent className="pt-6">
            <div className="flex gap-3">
              <input
                type="text"
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleSubmit()}
                placeholder='e.g., "Show total battery sales in Q1"'
                className="flex-1 px-4 py-3 rounded-lg border border-input bg-background text-sm focus:outline-none focus:ring-2 focus:ring-ring"
              />
              <button
                onClick={handleSubmit}
                disabled={queryMutation.isPending || !question.trim()}
                className="px-6 py-3 rounded-lg bg-primary text-primary-foreground font-medium text-sm hover:bg-primary/90 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2 transition-colors"
              >
                {queryMutation.isPending ? (
                  <Loader2 className="w-4 h-4 animate-spin" />
                ) : (
                  <Send className="w-4 h-4" />
                )}
                Ask
              </button>
            </div>
          </CardContent>
        </Card>
      </motion.div>

      {queryMutation.isPending && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="flex items-center justify-center py-12"
        >
          <div className="flex flex-col items-center gap-3">
            <Loader2 className="w-8 h-8 animate-spin text-primary" />
            <p className="text-sm text-muted-foreground">
              Generating SQL, validating, estimating cost, and executing...
            </p>
          </div>
        </motion.div>
      )}

      {queryMutation.isError && (
        <Card className="border-red-500/30">
          <CardContent className="pt-6">
            <div className="flex items-center gap-2 text-red-500">
              <AlertTriangle className="w-5 h-5" />
              <p className="text-sm font-medium">Error: {queryMutation.error.message}</p>
            </div>
          </CardContent>
        </Card>
      )}

      {result && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="space-y-6"
        >
          <div className="grid gap-6 lg:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Code className="w-4 h-4" />
                  Generated SQL
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="rounded-lg overflow-hidden border border-border">
                  <MonacoEditor
                    height="200px"
                    language="sql"
                    theme="vs-dark"
                    value={result.sql}
                    options={{
                      readOnly: true,
                      minimap: { enabled: false },
                      scrollBeyondLastLine: false,
                      fontSize: 13,
                      lineNumbers: 'off',
                      padding: { top: 8 },
                    }}
                  />
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Shield className="w-4 h-4" />
                  Validation & Cost
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center gap-3">
                  {result.safe ? (
                    <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-green-500/10 text-green-500 text-sm font-medium">
                      <CheckCircle className="w-4 h-4" />
                      SAFE
                    </div>
                  ) : (
                    <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-red-500/10 text-red-500 text-sm font-medium">
                      <AlertTriangle className="w-4 h-4" />
                      BLOCKED
                    </div>
                  )}
                  <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-blue-500/10 text-blue-500 text-sm font-medium">
                    <Database className="w-4 h-4" />
                    Cost: {typeof result.cost?.cost_level === 'string' ? result.cost.cost_level : 'N/A'}
                  </div>
                </div>

                <div className="space-y-2">
                  <p className="text-sm text-muted-foreground">{result.explanation}</p>
                </div>

                {result.cost && typeof result.cost === 'object' && (
                  <div className="grid grid-cols-2 gap-2 text-xs">
                    {'estimated_rows' in result.cost && (
                      <div className="p-2 rounded bg-muted/50">
                        <span className="text-muted-foreground">Est. Rows:</span>{' '}
                        <span className="font-medium">
                          {Number(result.cost.estimated_rows).toLocaleString()}
                        </span>
                      </div>
                    )}
                    {'joins' in result.cost && result.cost.joins !== undefined && (
                      <div className="p-2 rounded bg-muted/50">
                        <span className="text-muted-foreground">Joins:</span>{' '}
                        <span className="font-medium">{String(result.cost.joins)}</span>
                      </div>
                    )}
                    {'complexity_score' in result.cost && result.cost.complexity_score !== undefined && (
                      <div className="p-2 rounded bg-muted/50">
                        <span className="text-muted-foreground">Complexity:</span>{' '}
                        <span className="font-medium">{String(result.cost.complexity_score)}</span>
                      </div>
                    )}
                    {result.execution_time && (
                      <div className="p-2 rounded bg-muted/50">
                        <span className="text-muted-foreground">Exec Time:</span>{' '}
                        <span className="font-medium">
                          {(result.execution_time * 1000).toFixed(0)}ms
                        </span>
                      </div>
                    )}
                  </div>
                )}

                {result.guardrail_details && typeof result.guardrail_details === 'object' && (
                  <div>
                    <p className="text-xs font-medium text-muted-foreground mb-1">Guardrail Details:</p>
                    <p className="text-xs text-muted-foreground">
                      {String(result.guardrail_details.reason || 'No issues')}
                    </p>
                  </div>
                )}
              </CardContent>
            </Card>
          </div>

          {hasResults && (
            <>
              <Card>
                <CardHeader>
                  <CardTitle>Chart</CardTitle>
                </CardHeader>
                <CardContent>
                  <ChartView
                    data={chartData}
                    columns={result.results.columns}
                  />
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>
                    Results ({result.results.row_count} of {result.results.total_available})
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <ResultsTable
                    columns={result.results.columns}
                    rows={result.results.rows}
                  />
                </CardContent>
              </Card>
            </>
          )}

          {!result.safe && (
            <Card className="border-red-500/30">
              <CardContent className="pt-6">
                <div className="flex items-center gap-2 text-red-500">
                  <Shield className="w-5 h-5" />
                  <p className="text-sm font-medium">
                    Query blocked: {result.explanation}
                  </p>
                </div>
              </CardContent>
            </Card>
          )}
        </motion.div>
      )}
    </div>
  )
}
