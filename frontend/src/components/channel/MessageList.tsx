import { useEffect, useRef } from 'react'
import MessageItem from './MessageItem'

interface Message {
  id: string
  author: { display_name: string; avatar_url: string | null } | null
  content: string
  is_ai_response: boolean
  ai_provider: string | null
  created_at: string
}

interface Props {
  messages: Message[]
  hasMore: boolean
  onLoadMore: () => void
}

export default function MessageList({ messages, hasMore, onLoadMore }: Props) {
  const bottomRef = useRef<HTMLDivElement>(null)
  const prevLengthRef = useRef(messages.length)

  useEffect(() => {
    // Auto-scroll when new messages arrive
    if (messages.length > prevLengthRef.current) {
      bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
    }
    prevLengthRef.current = messages.length
  }, [messages.length])

  return (
    <div className="px-6 py-4 space-y-1">
      {hasMore && (
        <div className="text-center py-2">
          <button onClick={onLoadMore} className="text-sm text-primary-600 hover:text-primary-800">
            Load earlier messages
          </button>
        </div>
      )}

      {messages.length === 0 ? (
        <div className="text-center py-12 text-gray-500">
          <p className="text-lg font-medium">No messages yet</p>
          <p className="text-sm mt-1">Start the discussion or ask the AI for insights.</p>
        </div>
      ) : (
        messages.map((message) => (
          <MessageItem key={message.id} message={message} />
        ))
      )}

      <div ref={bottomRef} />
    </div>
  )
}
