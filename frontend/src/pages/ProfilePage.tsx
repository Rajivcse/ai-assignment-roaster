import { useState } from 'react'
import { PageWrapper } from '../components/layout/PageWrapper'
import { GlassCard } from '../components/ui/GlassCard'
import { AnimatedInput } from '../components/ui/AnimatedInput'
import { GradientButton } from '../components/ui/GradientButton'
import { useAuth } from '../context/AuthContext'
import { authService } from '../services/authService'

export default function ProfilePage() {
  const { user } = useAuth()
  const [fullName, setFullName] = useState(user?.full_name ?? '')
  const [saved, setSaved] = useState(false)
  const [isLoading, setIsLoading] = useState(false)

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault()
    setIsLoading(true)
    try {
      await authService.updateProfile(fullName)
      setSaved(true)
      setTimeout(() => setSaved(false), 3000)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <PageWrapper>
      <div className="max-w-2xl mx-auto px-4 py-10">
        <h1 className="text-3xl font-bold mb-8">Profile</h1>
        <GlassCard>
          <form onSubmit={handleSave} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
              <p className="px-4 py-3 bg-gray-50 rounded-xl text-gray-600">{user?.email}</p>
            </div>
            <AnimatedInput label="Full Name" value={fullName} onChange={e => setFullName(e.target.value)} placeholder="Your name" />
            <GradientButton type="submit" isLoading={isLoading} className="w-full">
              {saved ? '✓ Saved!' : 'Save Changes'}
            </GradientButton>
          </form>
        </GlassCard>
      </div>
    </PageWrapper>
  )
}
