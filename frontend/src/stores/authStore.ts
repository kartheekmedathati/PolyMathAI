import { create } from 'zustand'

interface User {
  id: string
  email: string
  display_name: string
  avatar_url: string | null
  role: 'pending' | 'approved' | 'admin'
  created_at: string
}

interface AuthState {
  user: User | null
  token: string | null
  isLoading: boolean
  setUser: (user: User | null) => void
  setToken: (token: string | null) => void
  setLoading: (loading: boolean) => void
  clearAuth: () => void
  isAuthenticated: () => boolean
  isApproved: () => boolean
  isAdmin: () => boolean
}

export const useAuthStore = create<AuthState>((set, get) => ({
  user: null,
  token: localStorage.getItem('access_token'),
  isLoading: true,
  setUser: (user) => set({ user }),
  setToken: (token) => {
    if (token) {
      localStorage.setItem('access_token', token)
    } else {
      localStorage.removeItem('access_token')
    }
    set({ token })
  },
  setLoading: (isLoading) => set({ isLoading }),
  clearAuth: () => {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    set({ user: null, token: null })
  },
  isAuthenticated: () => !!get().token,
  isApproved: () => {
    const role = get().user?.role
    return role === 'approved' || role === 'admin'
  },
  isAdmin: () => get().user?.role === 'admin',
}))
