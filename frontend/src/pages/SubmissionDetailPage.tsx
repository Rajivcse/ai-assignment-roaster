import { useParams, Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { PageWrapper } from '../components/layout/PageWrapper'
import { StatusBadge } from '../components/ui/StatusBadge'
import { RoastDisplay } from '../components/RoastDisplay'
import { useSubmission } from '../hooks/useSubmissions'

export default function SubmissionDetailPage() {
  const { id } = useParams<{ id: string }>()
  const { data: submission, isLoading, error } = useSubmission(Number(id))

  if (isLoading) return <div className="min-h-screen flex items-center justify-center"><div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-500" /></div>
  if (error || !submission) return <div className="min-h-screen flex items-center justify-center"><p className="text-gray-500">Submission not found.</p></div>

  return (
    <PageWrapper>
      <div className="max-w-3xl mx-auto px-4 py-10">
        <Link to="/submissions" className="text-sm text-purple-600 hover:underline mb-6 inline-block">← Back to My Roasts</Link>

        <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6 mb-6">
          <div className="flex items-start justify-between">
            <div>
              <h1 className="text-xl font-bold text-gray-900 mb-1">
                {submission.github_url.replace('https://github.com/', '')}
              </h1>
              <a href={submission.github_url} target="_blank" rel="noopener noreferrer" className="text-sm text-purple-500 hover:underline">
                {submission.github_url}
              </a>
            </div>
            <StatusBadge status={submission.status} />
          </div>
          <p className="text-xs text-gray-400 mt-2">
            Submitted {new Date(submission.created_at).toLocaleString()}
          </p>
        </div>

        {(submission.status === 'pending' || submission.status === 'processing') && (
          <motion.div
            animate={{ opacity: [1, 0.5, 1] }}
            transition={{ repeat: Infinity, duration: 1.5 }}
            className="bg-blue-50 border border-blue-200 rounded-2xl p-8 text-center"
          >
            <div className="text-5xl mb-4">⏳</div>
            <h2 className="text-xl font-semibold text-blue-700 mb-2">Your code is being roasted...</h2>
            <p className="text-blue-500 text-sm">This usually takes 30-60 seconds. We'll email you when it's ready.</p>
          </motion.div>
        )}

        {submission.status === 'failed' && (
          <div className="bg-red-50 border border-red-200 rounded-2xl p-8 text-center">
            <div className="text-5xl mb-4">💀</div>
            <h2 className="text-xl font-semibold text-red-700 mb-2">Roast failed</h2>
            <p className="text-red-500 text-sm">Something went wrong. The repo might be private or empty.</p>
          </div>
        )}

        {submission.status === 'completed' && submission.roast && (
          <RoastDisplay roast={submission.roast} githubUrl={submission.github_url} />
        )}
      </div>
    </PageWrapper>
  )
}
