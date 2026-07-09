import { useMemo } from 'react'
import { ResponsiveContainer, BarChart, Bar, LineChart, Line, PieChart, Pie, Cell, AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, Legend } from 'recharts'

const COLORS = ['hsl(var(--primary))', 'hsl(142, 76%, 36%)', 'hsl(38, 92%, 50%)', 'hsl(0, 84%, 60%)', 'hsl(270, 76%, 53%)']

type ChartType = 'bar' | 'line' | 'pie' | 'area'

interface ChartViewProps {
  data: Record<string, unknown>[]
  columns: string[]
}

function inferChartType(columns: string[], data: Record<string, unknown>[]): ChartType {
  if (columns.length <= 2) {
    const numericCol = columns.find((c) => data.some((row) => typeof row[c] === 'number'))
    const dateCol = columns.find((c) => {
      const val = data[0]?.[c]
      return typeof val === 'string' && !isNaN(Date.parse(val))
    })
    if (dateCol) return 'area'
    if (numericCol && columns.length === 2) return 'bar'
  }
  if (columns.length === 2) {
    const allNumeric = columns.every((c) => data.every((row) => typeof row[c] === 'number'))
    if (allNumeric) return 'pie'
    return 'bar'
  }
  if (columns.length > 2) {
    const dateCol = columns.find((c) => {
      const val = data[0]?.[c]
      return typeof val === 'string' && !isNaN(Date.parse(val))
    })
    return dateCol ? 'line' : 'bar'
  }
  return 'bar'
}

export function ChartView({ data, columns }: ChartViewProps) {
  const chartType = useMemo(() => inferChartType(columns, data), [columns, data])

  if (!data.length || !columns.length) return null

  const numericCol = columns.find((c) => data.some((row) => typeof row[c] === 'number'))
  const categoryCol = columns.find((c) => c !== numericCol && data.some((row) => typeof row[c] === 'string'))

  if (!numericCol) return null

  const renderChart = () => {
    switch (chartType) {
      case 'bar':
        return (
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
            <XAxis
              dataKey={categoryCol || columns[0]}
              tick={{ fontSize: 11, fill: 'hsl(var(--muted-foreground))' }}
            />
            <YAxis tick={{ fontSize: 11, fill: 'hsl(var(--muted-foreground))' }} />
            <Tooltip
              contentStyle={{
                background: 'hsl(var(--card))',
                border: '1px solid hsl(var(--border))',
                borderRadius: '8px',
                fontSize: '12px',
              }}
            />
            <Bar dataKey={numericCol} fill="hsl(var(--primary))" radius={[4, 4, 0, 0]} />
          </BarChart>
        )

      case 'line':
        return (
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
            <XAxis
              dataKey={categoryCol || columns[0]}
              tick={{ fontSize: 11, fill: 'hsl(var(--muted-foreground))' }}
            />
            <YAxis tick={{ fontSize: 11, fill: 'hsl(var(--muted-foreground))' }} />
            <Tooltip
              contentStyle={{
                background: 'hsl(var(--card))',
                border: '1px solid hsl(var(--border))',
                borderRadius: '8px',
                fontSize: '12px',
              }}
            />
            <Line type="monotone" dataKey={numericCol} stroke="hsl(var(--primary))" strokeWidth={2} />
          </LineChart>
        )

      case 'area':
        return (
          <AreaChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
            <XAxis
              dataKey={categoryCol || columns[0]}
              tick={{ fontSize: 11, fill: 'hsl(var(--muted-foreground))' }}
            />
            <YAxis tick={{ fontSize: 11, fill: 'hsl(var(--muted-foreground))' }} />
            <Tooltip
              contentStyle={{
                background: 'hsl(var(--card))',
                border: '1px solid hsl(var(--border))',
                borderRadius: '8px',
                fontSize: '12px',
              }}
            />
            <Area type="monotone" dataKey={numericCol} stroke="hsl(var(--primary))" fill="hsl(var(--primary) / 0.2)" />
          </AreaChart>
        )

      case 'pie':
        return (
          <PieChart>
            <Pie
              data={data}
              dataKey={numericCol}
              nameKey={categoryCol || columns[0]}
              cx="50%"
              cy="50%"
              outerRadius={80}
              label={({ [categoryCol || columns[0]]: name }: Record<string, unknown>) => String(name)}
            >
              {data.map((_, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip
              contentStyle={{
                background: 'hsl(var(--card))',
                border: '1px solid hsl(var(--border))',
                borderRadius: '8px',
                fontSize: '12px',
              }}
            />
            <Legend />
          </PieChart>
        )
    }
  }

  return (
    <div className="h-[300px]">
      <ResponsiveContainer width="100%" height="100%">
        {renderChart()}
      </ResponsiveContainer>
    </div>
  )
}
