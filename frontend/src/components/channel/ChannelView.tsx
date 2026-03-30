import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { getProblem } from '../../api/problems'
import { useChannel } from '../../hooks/useChannel'
import MarkdownRenderer from '../shared/MarkdownRenderer'
import LoadingSpinner from '../shared/LoadingSpinner'
import MessageList from './MessageList'
import MessageInput from './MessageInput'
import AIPromptBar from './AIPromptBar'

interface Problem {
  id: string
  title: string
  statement: string
  domain: string
  difficulty_label: string | null
  status: string
}

export default function ChannelView() {
  const { problemId } = useParams<{ problemId: string }>()
  const [problem, setProblem] = useState<Problem | null>(null)
  const [showStatement, setShowStatement] = useState(true)
  const { messages, isLoading, sendMessage, loadMore, hasMore } = useChannel(problemId!)

  useEffect(() => {
    if (problemId) {
      getProblem(problemId).then(setProblem).catch(() => {})
    }
  }, [problemId])

  if (!problem) return <LoadingSpinner />

  return (
    <div className="flex flex-col h-[calc(100vh-3.5rem)]">
      {/* Problem Header */}
      <div className="border-b border-gray-200 bg-white">
        <div className="px-6 py-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <h1 className="text-lg font-semibold text-gray-900">{problem.title}</h1>
              <span className="badge badge-domain">{problem.domain}</span>
              <span className={`badge badge-${problem.status}`}>{problem.status}</span>
            </div>
            <button
              onClick={() => setShowStatement(!showStatement)}
              className="text-sm text-primary-600 hover:text-primary-800"
            >
              {showStatement ? 'Hide' : 'Show'} Problem Statement
            </button>
          </div>

          {showStatement && (
            <div className="mt-3 p-4 bg-gray-50 rounded-lg border border-gray-200">
              <MarkdownRenderer content={problem.statement} />
            </div>
          )}
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto">
        {isLoading ? (
          <LoadingSpinner />
        ) : (
          <MessageList
            messages={messages}
            hasMore={hasMore}
            onLoadMore={loadMore}
          />
        )}
      </div>

      {/* Input Area */}
      <div className="border-t border-gray-200 bg-white">
        <MessageInput onSend={sendMessage} />
        <AIPromptBar problemId={problemId!} />
      </div>
    </div>
  )
}
