import { motion } from 'framer-motion'
import { DivideIcon as LucideIcon } from 'lucide-react'
import { cn } from '@/lib/utils'

interface StatsCardProps {
  title: string
  value: string | number
  icon: typeof LucideIcon
  description: string
  variant?: 'default' | 'warning' | 'destructive'
}

export function StatsCard({ title, value, icon: Icon, description, variant = 'default' }: StatsCardProps) {
  return (
    <motion.div
      whileHover={{ scale: 1.02 }}
      className={cn(
        'rounded-xl border border-border bg-card p-5 transition-colors',
        variant === 'warning' && 'border-yellow-500/20',
        variant === 'destructive' && 'border-red-500/20'
      )}
    >
      <div className="flex items-center justify-between">
        <div className="space-y-1">
          <p className="text-sm text-muted-foreground">{title}</p>
          <p className="text-2xl font-bold">{value}</p>
        </div>
        <div
          className={cn(
            'p-2 rounded-lg',
            variant === 'default' && 'bg-primary/10 text-primary',
            variant === 'warning' && 'bg-yellow-500/10 text-yellow-500',
            variant === 'destructive' && 'bg-red-500/10 text-red-500'
          )}
        >
          <Icon className="w-5 h-5" />
        </div>
      </div>
      <p className="text-xs text-muted-foreground mt-2">{description}</p>
    </motion.div>
  )
}
