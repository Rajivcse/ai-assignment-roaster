import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { PageWrapper } from '../../components/layout/PageWrapper'
import { StatusBadge } from '../../components/ui/StatusBadge'
import api from '../../services/api'
import type { Submission } from '../../types'

export default function AdminSubmissionsPage() {
  const { data: submissions } = useQuery<Submission[]>({
    queryKey: ['admin-submissions'],
    queryFn: () => api.get('/admin/submissions?limit=100').then(r => r.data),
  })

  return (
    <PageWrapper>
      <div className="max-w-6xl mx-auto px-4 py-10">
        <h1 className="text-3xl font-bold mb-8">All Submissions ({submissions?.length ?? 0})</h1>
        <div className="bg-white rounded-2xl border border-gray-100 overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 text-gray-600">
              <tr>
                <th className="px-4 py-3 text-left">ID</th>
                <th className="px-4 py-3 text-left">GitHub URL</th>
                <th className="px-4 py-3 text-left">Email</th>
                <th className="px-4 py-3 text-left">Status</th>
                <th className="px-4 py-3 text-left">Date</th>
                <th className="px-4 py-3 text-left">Actions</th>
              </tr>
            </thead>
            <tbody>
              {submissions?.map(s => (
                <tr key={s.id} className="border-t border-gray-50 hover:bg-gray-50">
                  <td className="px-4 py-3 text-gray-400">#{s.id}</td>
                  <td className="px-4 py-3 max-w-xs truncate">
                    <a href={s.github_url} target="_blank" rel="noopener noreferrer" className="text-purple-600 hover:underline text-xs">
                      {s.github_url.replace('https://github.com/', '')}
                    </a>
                  </td>
                  <td className="px-4 py-3 text-gray-600 text-xs">{s.submitter_email}</td>
                  <td className="px-4 py-3"><StatusBadge status={s.status} /></td>
                  <td className="px-4 py-3 text-gray-400 text-xs">{new Date(s.created_at).toLocaleDateString()}</td>
                  <td className="px-4 py-3">
                    <Link to={`/submissions/${s.id}`} className="text-xs text-blue-500 hover:underline">View</Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </PageWrapper>
  )
}
