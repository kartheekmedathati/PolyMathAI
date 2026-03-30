import { useEffect, useRef } from 'react'
import { useAuthStore } from '../stores/authStore'
import { getMe } from '../api/auth'

export function useAuth() {
  const { user, token, isLoading, setUser, setLoading, clearAuth } = useAuthStore()
  const fetchedRef = useRef(false)

  useEffect(() => {
    // Only fetch once per mount
    if (fetchedRef.current) return
    fetchedRef.current = true

    const storedToken = localStorage.getItem('access_token')
    if (!storedToken) {
      setLoading(false)
      return
    }

    setLoading(true)
    getMe()
      .then((userData) => {
        setUser(userData)
        setLoading(false)
      })
      .catch(() => {
        clearAuth()
        setLoading(false)
      })
  }, [])

  return {
    user,
    isLoading,
    isAuthenticated: !!localStorage.getItem('access_token') && !!user,
  }
}
