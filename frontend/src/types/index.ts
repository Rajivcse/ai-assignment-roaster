export interface User {
  id: number
  email: string
  full_name: string | null
  is_active: boolean
  is_verified: boolean
  role: 'admin' | 'user'
  created_at: string
}

export interface Submission {
  id: number
  user_id: number | null
  github_url: string
  submitter_email: string
  status: 'pending' | 'processing' | 'completed' | 'failed'
  created_at: string
  completed_at: string | null
}

export interface Roast {
  id: number
  submission_id: number
  content: string
  model_used: string
  tokens_used: number
  generated_at: string | null
}

export interface SubmissionWithRoast extends Submission {
  roast: Roast | null
}

export interface AuthTokens {
  access_token: string
  refresh_token: string
  token_type: string
}

export interface PaginatedResponse<T> {
  total: number
  page: number
  per_page: number
  pages: number
  items: T[]
}

export interface ApiError {
  detail: string
  code: string
}
