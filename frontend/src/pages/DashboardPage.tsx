import { Link } from 'react-router-dom'
import { PageWrapper } from '../components/layout/PageWrapper'
import { StatsCard } from '../components/StatsCard'
import { GradientButton } from '../components/ui/GradientButton'
import { useDashboardStats } from '../hooks/useDashboardStats'
import { useAuth } from '../context/AuthContext'

export default function DashboardPage() {
  const { data: stats, isLoading } = useDashboardStats()
  const { user } = useAuth()

  return (
    <PageWrapper>
      <div className="max-w-6xl mx-auto px-4 py-10">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
            <p className="text-gray-500 mt-1">Welcome back, {user?.full_name ?? user?.email} 👋</p>
          </div>
          <Link to="/"><GradientButton>+ New Roast</GradientButton></Link>
        </div>

        {isLoading ? (
          <div className="flex justify-center py-12"><div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-500" /></div>
        ) : (
          <>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
              <StatsCard label="Total Submissions" value={stats?.total_submissions ?? 0} emoji="📤" />
              <StatsCard label="Roasts Generated" value={stats?.completed_roasts ?? 0} emoji="🔥" />
              <StatsCard label="Failed" value={stats?.failed_submissions ?? 0} emoji="💀" />
              <StatsCard label="Success Rate" value={`${stats?.success_rate ?? 0}%`} emoji="✅" />
            </div>

            <h2 className="text-xl font-semibold text-gray-800 mb-4">Recent Submissions</h2>
            {stats?.recent_submissions?.length ? (
              <div className="space-y-3">
                {stats.recent_submissions.map(s => (
                  <div key={s.id} className="bg-white rounded-2xl border border-gray-100 shadow-sm p-4 flex items-center justify-between">
                    <div>
                      <p className="font-medium text-gray-800 text-sm">{s.github_url.replace('https://github.com/', '')}</p>
                      <p className="text-xs text-gray-400">{new Date(s.created_at).toLocaleDateString()}</p>
                    </div>
                    <Link to={`/submissions/${s.id}`} className="text-xs text-purple-600 hover:underline">View →</Link>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-12 bg-white rounded-2xl border border-gray-100">
                <p className="text-gray-500">No submissions yet. <Link to="/" className="text-purple-600 hover:underline">Submit your first repo!</Link></p>
              </div>
            )}
          </>
        )}
      </div>
    </PageWrapper>
  )
}
