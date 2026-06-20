import { cn } from '../../lib/utils'

type Status = 'pending' | 'processing' | 'completed' | 'failed'

interface Props {
  status: Status
}

const config: Record<Status, { label: string; className: string }> = {
  pending: { label: 'Pending', className: 'bg-yellow-100 text-yellow-700' },
  processing: { label: 'Processing...', className: 'bg-blue-100 text-blue-700 animate-pulse' },
  completed: { label: 'Completed ✓', className: 'bg-green-100 text-green-700' },
  failed: { label: 'Failed ✗', className: 'bg-red-100 text-red-700' },
}

export function StatusBadge({ status }: Props) {
  const { label, className } = config[status]
  return (
    <span className={cn('px-3 py-1 rounded-full text-xs font-semibold', className)}>
      {label}
    </span>
  )
}
