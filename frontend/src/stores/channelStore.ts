import { create } from 'zustand'

interface Message {
  id: string
  problem_id: string
  author_id: string | null
  author: { id: string; display_name: string; avatar_url: string | null } | null
  content: string
  is_ai_response: boolean
  ai_provider: string | null
  ai_prompt: string | null
  parent_message_id: string | null
  created_at: string
}

interface ChannelState {
  activeProblemId: string | null
  messages: Message[]
  isLoading: boolean
  nextCursor: string | null
  setActiveProblem: (id: string | null) => void
  setMessages: (messages: Message[]) => void
  appendMessage: (message: Message) => void
  prependMessages: (messages: Message[], cursor: string | null) => void
  setLoading: (loading: boolean) => void
  clear: () => void
}

export const useChannelStore = create<ChannelState>((set) => ({
  activeProblemId: null,
  messages: [],
  isLoading: false,
  nextCursor: null,
  setActiveProblem: (id) => set({ activeProblemId: id }),
  setMessages: (messages) => set({ messages }),
  appendMessage: (message) =>
    set((state) => ({ messages: [...state.messages, message] })),
  prependMessages: (messages, cursor) =>
    set((state) => ({
      messages: [...messages, ...state.messages],
      nextCursor: cursor,
    })),
  setLoading: (isLoading) => set({ isLoading }),
  clear: () => set({ messages: [], activeProblemId: null, nextCursor: null }),
}))
