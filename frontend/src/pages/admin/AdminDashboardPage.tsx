import { useQuery } from '@tanstack/react-query'
import { PageWrapper } from '../../components/layout/PageWrapper'
import { StatsCard } from '../../components/StatsCard'
import api from '../../services/api'
import { Link } from 'react-router-dom'

export default function AdminDashboardPage() {
  const { data: stats } = useQuery({
    queryKey: ['admin-stats'],
    queryFn: () => api.get('/admin/stats').then(r => r.data),
  })

  return (
    <PageWrapper>
      <div className="max-w-6xl mx-auto px-4 py-10">
        <h1 className="text-3xl font-bold mb-2">Admin Dashboard</h1>
        <p className="text-gray-500 mb-8">Platform-wide statistics</p>
        <div className="grid grid-cols-2 md:grid-cols-3 gap-4 mb-8">
          <StatsCard label="Total Users" value={stats?.total_users ?? 0} emoji="👥" />
          <StatsCard label="Total Submissions" value={stats?.total_submissions ?? 0} emoji="📤" />
          <StatsCard label="Roasts Generated" value={stats?.total_roasts_generated ?? 0} emoji="🔥" />
          <StatsCard label="Completed" value={stats?.completed_roasts ?? 0} emoji="✅" />
          <StatsCard label="Failed" value={stats?.failed_submissions ?? 0} emoji="💀" />
          <StatsCard label="Emails Sent" value={stats?.total_emails_sent ?? 0} emoji="📧" />
        </div>
        <div className="flex gap-4">
          <Link to="/admin/users" className="px-4 py-2 bg-purple-100 text-purple-700 rounded-lg hover:bg-purple-200 transition-colors text-sm font-medium">Manage Users →</Link>
          <Link to="/admin/submissions" className="px-4 py-2 bg-pink-100 text-pink-700 rounded-lg hover:bg-pink-200 transition-colors text-sm font-medium">All Submissions →</Link>
        </div>
      </div>
    </PageWrapper>
  )
}
