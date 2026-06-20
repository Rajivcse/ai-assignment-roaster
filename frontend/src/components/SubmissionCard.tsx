import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { StatusBadge } from './ui/StatusBadge'
import type { Submission } from '../types'

interface Props {
  submission: Submission
  onDelete?: (id: number) => void
}

export function SubmissionCard({ submission, onDelete }: Props) {
  const repoName = submission.github_url.replace('https://github.com/', '')
  const date = new Date(submission.created_at).toLocaleDateString()

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-white rounded-2xl border border-gray-100 shadow-sm hover:shadow-md transition-shadow p-5"
    >
      <div className="flex items-start justify-between gap-4">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1">
            <span className="text-lg">📦</span>
            <a
              href={submission.github_url}
              target="_blank"
              rel="noopener noreferrer"
              className="font-semibold text-gray-900 hover:text-purple-600 truncate"
            >
              {repoName}
            </a>
          </div>
          <p className="text-xs text-gray-400">{date}</p>
        </div>
        <div className="flex items-center gap-2 shrink-0">
          <StatusBadge status={submission.status} />
          {submission.status === 'completed' && (
            <Link
              to={`/submissions/${submission.id}`}
              className="text-xs text-purple-600 hover:underline font-medium"
            >
              View Roast →
            </Link>
          )}
          {onDelete && (
            <button
              onClick={() => onDelete(submission.id)}
              className="text-xs text-red-400 hover:text-red-600 transition-colors"
            >
              ✕
            </button>
          )}
        </div>
      </div>
    </motion.div>
  )
}
