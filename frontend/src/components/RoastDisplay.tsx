import { motion } from 'framer-motion'
import type { Roast } from '../types'

interface Props {
  roast: Roast
  githubUrl: string
}

export function RoastDisplay({ roast, githubUrl }: Props) {
  const paragraphs = roast.content.split('\n').filter(p => p.trim())

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-gradient-to-br from-purple-50 to-pink-50 rounded-2xl border border-purple-100 overflow-hidden"
    >
      <div className="bg-gradient-to-r from-purple-500 to-pink-500 p-6 text-white">
        <div className="text-4xl mb-2">🔥</div>
        <h2 className="text-2xl font-bold">Your Roast is Ready</h2>
        <a href={githubUrl} target="_blank" rel="noopener noreferrer" className="text-purple-200 text-sm hover:text-white">
          {githubUrl}
        </a>
      </div>
      <div className="p-6 space-y-3">
        <div className="bg-yellow-50 border-l-4 border-yellow-400 p-3 rounded-r-lg text-sm text-yellow-800 mb-4">
          ⚠️ Warning: May contain traces of brutal honesty. Reader discretion advised.
        </div>
        {paragraphs.map((para, i) => (
          <motion.p
            key={i}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.05 }}
            className={`text-gray-700 leading-relaxed ${para.startsWith('🔥') ? 'font-semibold text-purple-700 bg-purple-50 p-3 rounded-lg' : ''}`}
          >
            {para}
          </motion.p>
        ))}
        <div className="pt-4 border-t border-purple-100 flex items-center justify-between text-xs text-gray-400">
          <span>Model: {roast.model_used}</span>
          <span>{roast.tokens_used.toLocaleString()} tokens used</span>
        </div>
      </div>
    </motion.div>
  )
}
