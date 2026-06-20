import { useQuery } from '@tanstack/react-query'
import api from '../services/api'

interface DashboardStats {
  total_submissions: number
  completed_roasts: number
  failed_submissions: number
  success_rate: number
  recent_submissions: Array<{
    id: number
    github_url: string
    status: string
    created_at: string
  }>
}

export function useDashboardStats() {
  return useQuery<DashboardStats>({
    queryKey: ['dashboard-stats'],
    queryFn: () => api.get('/dashboard/stats').then(r => r.data),
  })
}
