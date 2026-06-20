import { motion } from 'framer-motion'
import { PageWrapper } from '../components/layout/PageWrapper'
import { MeshBackground } from '../components/layout/MeshBackground'
import { SubmissionForm } from '../components/SubmissionForm'

export default function HomePage() {
  return (
    <PageWrapper>
      <MeshBackground />
      <div className="max-w-5xl mx-auto px-4 py-16">
        <div className="text-center mb-12">
          <motion.div
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            transition={{ type: 'spring', stiffness: 200 }}
            className="text-7xl mb-6"
          >
            🔥
          </motion.div>
          <motion.h1
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="text-5xl md:text-6xl font-bold text-gray-900 mb-4"
          >
            AI Assignment{' '}
            <span className="bg-gradient-to-r from-purple-500 to-pink-500 bg-clip-text text-transparent">
              Roaster
            </span>
          </motion.h1>
          <motion.p
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="text-xl text-gray-600 max-w-2xl mx-auto mb-8"
          >
            Submit your GitHub assignment. Get roasted by AI. Learn from the pain.
          </motion.p>
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.3 }}
            className="flex justify-center gap-6 text-sm text-gray-500 mb-12"
          >
            <span>⚡ Instant results</span>
            <span>📧 Sent to your email</span>
            <span>🤖 Powered by Claude AI</span>
          </motion.div>
        </div>

        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
        >
          <SubmissionForm />
        </motion.div>

        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.6 }}
          className="mt-16 grid grid-cols-1 md:grid-cols-3 gap-6 text-center"
        >
          {[
            { emoji: '📤', title: 'Submit', desc: 'Paste your GitHub repo URL and email' },
            { emoji: '🤖', title: 'AI Analyzes', desc: 'Claude reads your code and prepares the roast' },
            { emoji: '📧', title: 'Get Roasted', desc: 'Receive your personalized roast via email' },
          ].map((step, i) => (
            <div key={i} className="bg-white/60 backdrop-blur-sm rounded-2xl p-6 border border-white/40">
              <div className="text-4xl mb-3">{step.emoji}</div>
              <h3 className="font-semibold text-gray-900 mb-1">{step.title}</h3>
              <p className="text-sm text-gray-500">{step.desc}</p>
            </div>
          ))}
        </motion.div>
      </div>
    </PageWrapper>
  )
}
