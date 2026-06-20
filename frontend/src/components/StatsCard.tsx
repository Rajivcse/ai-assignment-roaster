import { motion } from 'framer-motion'
import { cn } from '../lib/utils'

interface Props {
  label: string
  value: string | number
  emoji: string
  className?: string
}

export function StatsCard({ label, value, emoji, className }: Props) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ scale: 1.03 }}
      className={cn(
        'bg-white rounded-2xl border border-gray-100 shadow-sm p-6',
        className
      )}
    >
      <div className="text-3xl mb-3">{emoji}</div>
      <div className="text-3xl font-bold text-gray-900">{value}</div>
      <div className="text-sm text-gray-500 mt-1">{label}</div>
    </motion.div>
  )
}
