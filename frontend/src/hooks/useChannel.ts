import { useCallback, useEffect, useRef } from 'react'
import { useChannelStore } from '../stores/channelStore'
import { getMessages, sendMessage as sendMessageApi } from '../api/messages'

export function useChannel(problemId: string) {
  const {
    messages,
    isLoading,
    nextCursor,
    setMessages,
    appendMessage,
    prependMessages,
    setLoading,
    setActiveProblem,
  } = useChannelStore()
  const pollRef = useRef<ReturnType<typeof setInterval>>()

  const loadMessages = useCallback(async () => {
    setLoading(true)
    try {
      const data = await getMessages(problemId)
      setMessages(data.items)
    } finally {
      setLoading(false)
    }
  }, [problemId])

  useEffect(() => {
    setActiveProblem(problemId)
    loadMessages()

    // Poll for new messages every 5 seconds
    pollRef.current = setInterval(async () => {
      try {
        const data = await getMessages(problemId)
        setMessages(data.items)
      } catch {
        // Silently handle poll errors
      }
    }, 5000)

    return () => {
      if (pollRef.current) clearInterval(pollRef.current)
    }
  }, [problemId, loadMessages])

  const sendMessage = useCallback(
    async (content: string, parentMessageId?: string) => {
      const message = await sendMessageApi(problemId, content, parentMessageId)
      appendMessage(message)
      return message
    },
    [problemId]
  )

  const loadMore = useCallback(async () => {
    if (!nextCursor) return
    const data = await getMessages(problemId, nextCursor)
    prependMessages(data.items, data.next_cursor)
  }, [problemId, nextCursor])

  return { messages, isLoading, sendMessage, loadMore, hasMore: !!nextCursor }
}
