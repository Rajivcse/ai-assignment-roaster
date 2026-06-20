import api from './api'
import type { User } from '../types'

export const authService = {
  async register(email: string, password: string, full_name?: string): Promise<User> {
    const { data } = await api.post('/auth/register', { email, password, full_name })
    return data
  },

  async getMe(): Promise<User> {
    const { data } = await api.get('/auth/me')
    return data
  },

  async updateProfile(full_name: string): Promise<User> {
    const { data } = await api.put('/auth/me', { full_name })
    return data
  },
}
