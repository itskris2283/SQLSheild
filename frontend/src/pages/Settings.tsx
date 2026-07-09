import { motion } from 'framer-motion'
import { Settings as SettingsIcon, Shield, Database, Brain, Terminal, Server, Lock } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/layout/Card'

const sections = [
  {
    title: 'LLM Configuration',
    icon: Brain,
    items: [
      { label: 'Model', value: 'meta-llama/llama-3.2-3b-instruct:free' },
      { label: 'Fallback Model', value: 'qwen/qwen-3-32b:free' },
      { label: 'Provider', value: 'OpenRouter' },
    ],
  },
  {
    title: 'Database',
    icon: Database,
    items: [
      { label: 'Type', value: 'PostgreSQL' },
      { label: 'Schema', value: 'battery_sales, customers, products, orders, inventory, suppliers' },
    ],
  },
  {
    title: 'Security',
    icon: Shield,
    items: [
      { label: 'Read-Only Mode', value: 'Strictly enforced' },
      { label: 'Guardrails', value: 'DELETE, UPDATE, INSERT, ALTER, DROP, TRUNCATE, CREATE, GRANT, REVOKE blocked' },
      { label: 'AST Validation', value: 'SQLGlot AST parsing' },
    ],
  },
  {
    title: 'API',
    icon: Terminal,
    items: [
      { label: 'Framework', value: 'FastAPI (Async)' },
      { label: 'Port', value: '8000' },
      { label: 'CORS', value: 'localhost:5173, localhost:3000' },
    ],
  },
  {
    title: 'System',
    icon: Server,
    items: [
      { label: 'App', value: 'SQLShield v1.0.0' },
      { label: 'Architecture', value: 'Clean Architecture + Repository Pattern' },
      { label: 'Validation', value: 'SQLGlot + sqlparse' },
    ],
  },
]

export default function Settings() {
  return (
    <div className="space-y-6">
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <h1 className="text-3xl font-bold tracking-tight">Settings</h1>
        <p className="text-muted-foreground mt-1">
          System configuration and information.
        </p>
      </motion.div>

      <div className="grid gap-6 lg:grid-cols-2">
        {sections.map((section, i) => (
          <motion.div
            key={section.title}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 * i }}
          >
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <section.icon className="w-4 h-4" />
                  {section.title}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {section.items.map((item) => (
                    <div key={item.label} className="flex items-start justify-between">
                      <span className="text-sm text-muted-foreground">{item.label}</span>
                      <span className="text-sm font-medium text-right max-w-[60%]">{item.value}</span>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </motion.div>
        ))}
      </div>
    </div>
  )
}
