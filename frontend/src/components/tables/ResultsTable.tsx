interface ResultsTableProps {
  columns: string[]
  rows: Record<string, unknown>[]
}

export function ResultsTable({ columns, rows }: ResultsTableProps) {
  if (!columns.length) {
    return <p className="text-sm text-muted-foreground">No results to display.</p>
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-border">
            <th className="text-left py-2 px-3 font-medium text-muted-foreground text-xs uppercase tracking-wider">#</th>
            {columns.map((col) => (
              <th
                key={col}
                className="text-left py-2 px-3 font-medium text-muted-foreground text-xs uppercase tracking-wider"
              >
                {col}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, i) => (
            <tr key={i} className="border-b border-border/50 hover:bg-muted/30 transition-colors">
              <td className="py-2 px-3 text-muted-foreground text-xs">{i + 1}</td>
              {columns.map((col) => (
                <td key={col} className="py-2 px-3">
                  {row[col] !== null && row[col] !== undefined ? String(row[col]) : '-'}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      {rows.length === 0 && (
        <p className="text-sm text-muted-foreground py-4 text-center">No rows returned.</p>
      )}
    </div>
  )
}
