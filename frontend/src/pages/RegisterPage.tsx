import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { PageWrapper } from '../components/layout/PageWrapper'
import { MeshBackground } from '../components/layout/MeshBackground'
import { GlassCard } from '../components/ui/GlassCard'
import { AnimatedInput } from '../components/ui/AnimatedInput'
import { GradientButton } from '../components/ui/GradientButton'
import { authService } from '../services/authService'
import { useAuth } from '../context/AuthContext'

export default function RegisterPage() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [fullName, setFullName] = useState('')
  const [error, setError] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const { login } = useAuth()
  const navigate = useNavigate()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    if (password.length < 8) { setError('Password must be at least 8 characters'); return }
    setIsLoading(true)
    try {
      await authService.register(email, password, fullName || undefined)
      await login(email, password)
      navigate('/dashboard')
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(msg ?? 'Registration failed. Try again.')
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <PageWrapper>
      <MeshBackground />
      <div className="min-h-screen flex items-center justify-center px-4">
        <div className="w-full max-w-md">
          <div className="text-center mb-8">
            <div className="text-5xl mb-3">🔥</div>
            <h1 className="text-3xl font-bold text-gray-900">Create account</h1>
            <p className="text-gray-500 mt-1">Start tracking your roast history</p>
          </div>
          <GlassCard>
            <form onSubmit={handleSubmit} className="space-y-4">
              <AnimatedInput label="Full Name (optional)" type="text" placeholder="Your Name" value={fullName} onChange={e => setFullName(e.target.value)} />
              <AnimatedInput label="Email" type="email" placeholder="you@example.com" value={email} onChange={e => setEmail(e.target.value)} required />
              <AnimatedInput label="Password (min 8 chars)" type="password" placeholder="••••••••" value={password} onChange={e => setPassword(e.target.value)} required />
              {error && <p className="text-red-500 text-sm">{error}</p>}
              <GradientButton type="submit" isLoading={isLoading} className="w-full">Create Account</GradientButton>
            </form>
            <div className="mt-4 text-center text-sm text-gray-500">
              Already have an account?{' '}
              <Link to="/login" className="text-purple-600 hover:underline font-medium">Log in</Link>
            </div>
          </GlassCard>
        </div>
      </div>
    </PageWrapper>
  )
}
