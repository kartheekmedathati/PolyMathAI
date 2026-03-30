import { useState, useEffect } from 'react'
import { promptAI, getProviders } from '../../api/ai'
import { useChannelStore } from '../../stores/channelStore'

interface Props {
  problemId: string
}

export default function AIPromptBar({ problemId }: Props) {
  const [prompt, setPrompt] = useState('')
  const [provider, setProvider] = useState('mock')
  const [providers, setProviders] = useState<string[]>(['mock'])
  const [loading, setLoading] = useState(false)
  const { appendMessage } = useChannelStore()

  useEffect(() => {
    getProviders()
      .then((data) => {
        const names = data.map((p: { name: string }) => p.name)
        setProviders(names)
        if (names.includes('claude')) setProvider('claude')
        else if (names.length > 0) setProvider(names[0])
      })
      .catch(() => {})
  }, [])

  const handleSubmit = async () => {
    const trimmed = prompt.trim()
    if (!trimmed || loading) return

    setLoading(true)
    try {
      const aiMessage = await promptAI(problemId, trimmed, provider)
      appendMessage(aiMessage)
      setPrompt('')
    } catch (err) {
      console.error('AI prompt failed:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit()
    }
  }

  return (
    <div className="px-4 py-2 bg-blue-50 border-t border-blue-200 flex gap-2 items-center">
      <div className="flex items-center gap-1 text-blue-600 text-sm font-medium shrink-0">
        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
        </svg>
        AI
      </div>

      <select
        value={provider}
        onChange={(e) => setProvider(e.target.value)}
        className="border border-blue-300 rounded px-2 py-1 text-sm bg-white"
      >
        {providers.map((p) => (
          <option key={p} value={p}>{p}</option>
        ))}
      </select>

      <input
        type="text"
        value={prompt}
        onChange={(e) => setPrompt(e.target.value)}
        onKeyDown={handleKeyDown}
        placeholder="Ask the AI assistant..."
        className="flex-1 border border-blue-300 rounded-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        disabled={loading}
      />

      <button
        onClick={handleSubmit}
        disabled={!prompt.trim() || loading}
        className="bg-blue-600 text-white px-4 py-1.5 rounded-lg text-sm font-medium hover:bg-blue-700 disabled:opacity-50 transition-colors"
      >
        {loading ? (
          <span className="flex items-center gap-1">
            <span className="animate-spin h-3 w-3 border-b-2 border-white rounded-full" />
            Thinking...
          </span>
        ) : (
          'Ask AI'
        )}
      </button>
    </div>
  )
}
