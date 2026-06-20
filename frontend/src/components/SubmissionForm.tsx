import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { GradientButton } from './ui/GradientButton'
import { AnimatedInput } from './ui/AnimatedInput'
import { GlassCard } from './ui/GlassCard'
import { useCreateSubmission } from '../hooks/useSubmissions'
import { useAuth } from '../context/AuthContext'

export function SubmissionForm() {
  const [githubUrl, setGithubUrl] = useState('')
  const [email, setEmail] = useState('')
  const [errors, setErrors] = useState<{ github_url?: string; email?: string }>({})
  const [submitted, setSubmitted] = useState(false)
  const { user } = useAuth()
  const navigate = useNavigate()
  const createMutation = useCreateSubmission()

  const validate = () => {
    const errs: typeof errors = {}
    if (!githubUrl.match(/^https:\/\/github\.com\/[\w.-]+\/[\w.-]+\/?$/)) {
      errs.github_url = 'Enter a valid GitHub repo URL (e.g. https://github.com/user/repo)'
    }
    if (!user && !email.match(/^[^\s@]+@[^\s@]+\.[^\s@]+$/)) {
      errs.email = 'Enter a valid email address'
    }
    setErrors(errs)
    return Object.keys(errs).length === 0
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!validate()) return
    const effectiveEmail = user?.email ?? email
    try {
      const submission = await createMutation.mutateAsync({ github_url: githubUrl, email: effectiveEmail })
      setSubmitted(true)
      setTimeout(() => navigate(`/submissions/${submission.id}`), 2000)
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      if (msg?.includes('rate limit') || msg?.includes('Too many')) {
        setErrors({ email: 'Too many submissions. Try again in an hour.' })
      } else {
        setErrors({ github_url: msg ?? 'Submission failed. Try again.' })
      }
    }
  }

  if (submitted) {
    return (
      <GlassCard className="text-center py-12">
        <motion.div initial={{ scale: 0 }} animate={{ scale: 1 }} transition={{ type: 'spring' }}>
          <div className="text-6xl mb-4">🔥</div>
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Roast incoming!</h2>
          <p className="text-gray-600">Check your email in a minute or two. Taking you to the results page...</p>
        </motion.div>
      </GlassCard>
    )
  }

  return (
    <GlassCard className="w-full max-w-xl mx-auto">
      <h2 className="text-2xl font-bold text-gray-900 mb-2">Submit Your Assignment</h2>
      <p className="text-gray-500 mb-6 text-sm">Paste your GitHub repo link. Brace yourself.</p>
      <form onSubmit={handleSubmit} className="space-y-4">
        <AnimatedInput
          label="GitHub Repository URL"
          type="url"
          placeholder="https://github.com/yourusername/your-assignment"
          value={githubUrl}
          onChange={e => setGithubUrl(e.target.value)}
          error={errors.github_url}
        />
        {!user && (
          <AnimatedInput
            label="Your Email (we'll send the roast here)"
            type="email"
            placeholder="you@example.com"
            value={email}
            onChange={e => setEmail(e.target.value)}
            error={errors.email}
          />
        )}
        {user && (
          <p className="text-sm text-gray-500">
            Roast will be sent to: <span className="font-semibold text-purple-600">{user.email}</span>
          </p>
        )}
        <GradientButton
          type="submit"
          isLoading={createMutation.isPending}
          className="w-full"
        >
          🔥 Roast My Code
        </GradientButton>
      </form>
    </GlassCard>
  )
}
