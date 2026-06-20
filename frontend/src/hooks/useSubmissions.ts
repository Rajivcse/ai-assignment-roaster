import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { submissionService } from '../services/submissionService'

export function useSubmissions() {
  return useQuery({
    queryKey: ['submissions'],
    queryFn: () => submissionService.list(),
  })
}

export function useSubmission(id: number) {
  return useQuery({
    queryKey: ['submission', id],
    queryFn: () => submissionService.getOne(id),
    refetchInterval: (query) => {
      const status = query.state.data?.status
      return status === 'pending' || status === 'processing' ? 3000 : false
    },
  })
}

export function useCreateSubmission() {
  return useMutation({
    mutationFn: ({ github_url, email }: { github_url: string; email: string }) =>
      submissionService.create(github_url, email),
  })
}

export function useDeleteSubmission() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (id: number) => submissionService.delete(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['submissions'] }),
  })
}
