import MarkdownRenderer from '../shared/MarkdownRenderer'

interface Props {
  message: {
    id: string
    author: { display_name: string; avatar_url: string | null } | null
    content: string
    is_ai_response: boolean
    ai_provider: string | null
    created_at: string
  }
}

export default function MessageItem({ message }: Props) {
  const isAI = message.is_ai_response

  return (
    <div className={`p-4 rounded-lg ${isAI ? 'ai-message' : 'human-message'}`}>
      <div className="flex items-center gap-2 mb-2">
        {isAI ? (
          <>
            <div className="w-6 h-6 rounded-full bg-blue-500 flex items-center justify-center text-white text-xs font-bold">
              AI
            </div>
            <span className="font-medium text-blue-700 text-sm">
              {message.ai_provider ?? 'AI'} Assistant
            </span>
          </>
        ) : (
          <>
            {message.author?.avatar_url ? (
              <img
                src={message.author.avatar_url}
                alt=""
                className="w-6 h-6 rounded-full"
              />
            ) : (
              <div className="w-6 h-6 rounded-full bg-gray-300 flex items-center justify-center text-gray-600 text-xs font-bold">
                {message.author?.display_name?.[0]?.toUpperCase() ?? '?'}
              </div>
            )}
            <span className="font-medium text-gray-900 text-sm">
              {message.author?.display_name ?? 'Unknown'}
            </span>
          </>
        )}
        <span className="text-xs text-gray-400">
          {new Date(message.created_at).toLocaleTimeString()}
        </span>
      </div>

      <div className="pl-8">
        <MarkdownRenderer content={message.content} />
      </div>
    </div>
  )
}
