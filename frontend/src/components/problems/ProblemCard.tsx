import { Link } from 'react-router-dom'

interface Props {
  problem: {
    id: string
    title: string
    statement: string
    domain: string
    difficulty_label: string | null
    status: string
    created_at: string
  }
}

export default function ProblemCard({ problem }: Props) {
  const statusBadge = {
    open: 'badge-open',
    solved: 'badge-solved',
    archived: 'badge-pending',
  }[problem.status] ?? 'badge-pending'

  return (
    <Link to={`/problems/${problem.id}`} className="card hover:shadow-md transition-shadow block">
      <div className="flex items-start justify-between gap-2 mb-2">
        <h3 className="font-semibold text-gray-900 line-clamp-2">{problem.title}</h3>
        <span className={`badge ${statusBadge} shrink-0`}>{problem.status}</span>
      </div>

      <div className="flex gap-2 mb-3">
        <span className="badge badge-domain">{problem.domain}</span>
        {problem.difficulty_label && (
          <span className="badge bg-gray-100 text-gray-600">{problem.difficulty_label}</span>
        )}
      </div>

      <p className="text-sm text-gray-600 line-clamp-3">
        {problem.statement.replace(/\$[^$]*\$/g, '[math]').replace(/[#*_]/g, '').slice(0, 200)}
      </p>

      <div className="mt-3 text-xs text-gray-400">
        {new Date(problem.created_at).toLocaleDateString()}
      </div>
    </Link>
  )
}
