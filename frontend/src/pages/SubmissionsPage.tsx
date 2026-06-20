import { PageWrapper } from '../components/layout/PageWrapper'
import { SubmissionCard } from '../components/SubmissionCard'
import { AnimatedList } from '../components/ui/AnimatedList'
import { useSubmissions, useDeleteSubmission } from '../hooks/useSubmissions'
import { Link } from 'react-router-dom'
import { GradientButton } from '../components/ui/GradientButton'

export default function SubmissionsPage() {
  const { data: submissions, isLoading } = useSubmissions()
  const deleteMutation = useDeleteSubmission()

  if (isLoading) {
    return <div className="min-h-screen flex items-center justify-center"><div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-500" /></div>
  }

  return (
    <PageWrapper>
      <div className="max-w-3xl mx-auto px-4 py-10">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">My Roasts</h1>
            <p className="text-gray-500 mt-1">{submissions?.length ?? 0} submissions</p>
          </div>
          <Link to="/"><GradientButton>+ New Roast</GradientButton></Link>
        </div>

        {!submissions?.length ? (
          <div className="text-center py-20 bg-white rounded-2xl border border-gray-100">
            <div className="text-5xl mb-4">🔥</div>
            <h2 className="text-xl font-semibold text-gray-700 mb-2">No roasts yet</h2>
            <p className="text-gray-500 mb-6">Submit your first GitHub assignment to get started</p>
            <Link to="/"><GradientButton>Submit Now</GradientButton></Link>
          </div>
        ) : (
          <AnimatedList>
            {submissions.map(s => (
              <div key={s.id} className="mb-3">
                <SubmissionCard
                  submission={s}
                  onDelete={id => deleteMutation.mutate(id)}
                />
              </div>
            ))}
          </AnimatedList>
        )}
      </div>
    </PageWrapper>
  )
}
