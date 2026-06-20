import api from './api'
import type { Submission, SubmissionWithRoast } from '../types'

export const submissionService = {
  async create(github_url: string, submitter_email: string): Promise<Submission> {
    const { data } = await api.post('/submissions', { github_url, submitter_email })
    return data
  },

  async list(skip = 0, limit = 20): Promise<Submission[]> {
    const { data } = await api.get(`/submissions?skip=${skip}&limit=${limit}`)
    return data
  },

  async getOne(id: number): Promise<SubmissionWithRoast> {
    const { data } = await api.get(`/submissions/${id}`)
    return data
  },

  async delete(id: number): Promise<void> {
    await api.delete(`/submissions/${id}`)
  },
}
