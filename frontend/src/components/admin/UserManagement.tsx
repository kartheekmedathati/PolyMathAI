import { useEffect, useState } from 'react'
import { getUsers, approveUser, updateUserRole } from '../../api/users'
import { useAuthStore } from '../../stores/authStore'
import LoadingSpinner from '../shared/LoadingSpinner'

interface User {
  id: string
  email: string
  display_name: string
  avatar_url: string | null
  role: string
  created_at: string
}

export default function UserManagement() {
  const [users, setUsers] = useState<User[]>([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState<string>('')
  const { user: currentUser } = useAuthStore()

  const loadUsers = () => {
    setLoading(true)
    getUsers(filter || undefined)
      .then(setUsers)
      .finally(() => setLoading(false))
  }

  useEffect(loadUsers, [filter])

  if (currentUser?.role !== 'admin') {
    return (
      <div className="p-6 text-center text-gray-500">
        Admin access required.
      </div>
    )
  }

  const handleApprove = async (userId: string) => {
    await approveUser(userId)
    loadUsers()
  }

  const handleRoleChange = async (userId: string, role: string) => {
    await updateUserRole(userId, role)
    loadUsers()
  }

  return (
    <div className="p-6 max-w-4xl mx-auto">
      <h1 className="text-2xl font-bold text-gray-900 mb-6">User Management</h1>

      <div className="flex gap-2 mb-6">
        {['', 'pending', 'approved', 'admin'].map((role) => (
          <button
            key={role}
            onClick={() => setFilter(role)}
            className={`px-3 py-1.5 rounded-full text-sm font-medium ${
              filter === role
                ? 'bg-primary-600 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            {role || 'All'}
          </button>
        ))}
      </div>

      {loading ? (
        <LoadingSpinner />
      ) : (
        <div className="card overflow-hidden p-0">
          <table className="w-full">
            <thead className="bg-gray-50 border-b">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">User</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Email</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Role</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Joined</th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y">
              {users.map((user) => (
                <tr key={user.id}>
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-2">
                      {user.avatar_url ? (
                        <img src={user.avatar_url} alt="" className="w-8 h-8 rounded-full" />
                      ) : (
                        <div className="w-8 h-8 rounded-full bg-gray-300 flex items-center justify-center text-sm font-bold text-gray-600">
                          {user.display_name[0]}
                        </div>
                      )}
                      <span className="font-medium text-sm">{user.display_name}</span>
                    </div>
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-600">{user.email}</td>
                  <td className="px-4 py-3">
                    <span className={`badge badge-${user.role}`}>{user.role}</span>
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-500">
                    {new Date(user.created_at).toLocaleDateString()}
                  </td>
                  <td className="px-4 py-3">
                    {user.role === 'pending' && (
                      <button
                        onClick={() => handleApprove(user.id)}
                        className="text-sm text-green-600 hover:text-green-800 font-medium"
                      >
                        Approve
                      </button>
                    )}
                    {user.role === 'approved' && user.id !== currentUser?.id && (
                      <select
                        value=""
                        onChange={(e) => {
                          if (e.target.value) handleRoleChange(user.id, e.target.value)
                        }}
                        className="text-sm border rounded px-2 py-1"
                      >
                        <option value="">Change role...</option>
                        <option value="admin">Make Admin</option>
                        <option value="pending">Revoke</option>
                      </select>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
