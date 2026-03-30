import { useEffect, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { useUIStore } from '../../stores/uiStore'
import { useAuthStore } from '../../stores/authStore'
import { getProblems } from '../../api/problems'

interface Problem {
  id: string
  title: string
  domain: string
  status: string
}

export default function Sidebar() {
  const { sidebarOpen } = useUIStore()
  const { user } = useAuthStore()
  const location = useLocation()
  const [problems, setProblems] = useState<Problem[]>([])

  useEffect(() => {
    getProblems({ limit: 50 })
      .then((data) => setProblems(data.items))
      .catch(() => {})
  }, [])

  if (!sidebarOpen) return null

  return (
    <aside className="fixed left-0 top-0 h-full w-64 bg-gray-900 text-white flex flex-col z-40">
      <div className="p-4 border-b border-gray-700">
        <Link to="/" className="text-xl font-bold">PolyMathAI</Link>
      </div>

      <nav className="flex-1 overflow-y-auto p-2">
        <div className="mb-4">
          <Link
            to="/problems"
            className={`block px-3 py-2 rounded-lg text-sm font-medium ${
              location.pathname === '/problems'
                ? 'bg-primary-600 text-white'
                : 'text-gray-300 hover:bg-gray-800'
            }`}
          >
            All Problems
          </Link>
          <Link
            to="/proposals"
            className={`block px-3 py-2 rounded-lg text-sm font-medium ${
              location.pathname.startsWith('/proposals')
                ? 'bg-primary-600 text-white'
                : 'text-gray-300 hover:bg-gray-800'
            }`}
          >
            Proposals
          </Link>
          {user?.role === 'admin' && (
            <Link
              to="/admin/users"
              className={`block px-3 py-2 rounded-lg text-sm font-medium ${
                location.pathname === '/admin/users'
                  ? 'bg-primary-600 text-white'
                  : 'text-gray-300 hover:bg-gray-800'
              }`}
            >
              User Management
            </Link>
          )}
        </div>

        <div className="border-t border-gray-700 pt-2">
          <h3 className="px-3 py-1 text-xs font-semibold text-gray-500 uppercase tracking-wider">
            Channels
          </h3>
          {problems.map((problem) => (
            <Link
              key={problem.id}
              to={`/problems/${problem.id}`}
              className={`block px-3 py-2 rounded-lg text-sm truncate ${
                location.pathname === `/problems/${problem.id}`
                  ? 'bg-primary-600 text-white'
                  : 'text-gray-300 hover:bg-gray-800'
              }`}
              title={problem.title}
            >
              <span className="text-xs text-gray-500 mr-1">#</span>
              {problem.title}
            </Link>
          ))}
        </div>
      </nav>

      <div className="p-4 border-t border-gray-700">
        <div className="flex items-center gap-2">
          {user?.avatar_url && (
            <img src={user.avatar_url} alt="" className="w-8 h-8 rounded-full" />
          )}
          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium truncate">{user?.display_name}</p>
            <p className="text-xs text-gray-400">{user?.role}</p>
          </div>
        </div>
      </div>
    </aside>
  )
}
