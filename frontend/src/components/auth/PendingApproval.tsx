import { useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../../hooks/useAuth'
import { logout } from '../../api/auth'

export default function PendingApproval() {
  const { user } = useAuth()
  const navigate = useNavigate()

  useEffect(() => {
    if (user && user.role !== 'pending') {
      navigate('/', { replace: true })
    }

    // Poll for approval
    const interval = setInterval(async () => {
      try {
        const { getMe } = await import('../../api/auth')
        const userData = await getMe()
        if (userData.role !== 'pending') {
          window.location.href = '/'
        }
      } catch {
        // ignore
      }
    }, 30000)

    return () => clearInterval(interval)
  }, [user, navigate])

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 to-primary-100 flex items-center justify-center p-4">
      <div className="card max-w-md w-full text-center">
        <div className="text-6xl mb-4">&#x23F3;</div>
        <h1 className="text-2xl font-bold text-gray-900 mb-2">Account Pending Approval</h1>
        <p className="text-gray-600 mb-6">
          Your account has been created successfully. An administrator or existing member
          needs to approve your account before you can participate.
        </p>
        <p className="text-sm text-gray-500 mb-6">
          This page will automatically refresh when your account is approved.
        </p>
        <button onClick={logout} className="btn-secondary">
          Sign Out
        </button>
      </div>
    </div>
  )
}
