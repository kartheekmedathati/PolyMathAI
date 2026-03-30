import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { getProblems } from '../../api/problems'
import { useAuthStore } from '../../stores/authStore'
import LoadingSpinner from '../shared/LoadingSpinner'
import ProblemCard from './ProblemCard'

interface Problem {
  id: string
  title: string
  statement: string
  domain: string
  difficulty_label: string | null
  status: string
  created_at: string
}

const DOMAINS = [
  'All',
  'Number Theory',
  'Combinatorics',
  'Analysis',
  'Functional Analysis',
  'Algebra',
  'Geometry',
  'Topology',
]

export default function ProblemList() {
  const [problems, setProblems] = useState<Problem[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedDomain, setSelectedDomain] = useState('All')
  const { user } = useAuthStore()

  useEffect(() => {
    setLoading(true)
    const params = selectedDomain !== 'All' ? { domain: selectedDomain } : {}
    getProblems(params)
      .then((data) => setProblems(data.items))
      .finally(() => setLoading(false))
  }, [selectedDomain])

  return (
    <div className="p-6 max-w-6xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Problem Channels</h1>
          <p className="text-gray-600 mt-1">
            Explore frontier mathematics problems and collaborate with other mathematicians
          </p>
        </div>
        <div className="flex gap-2">
          <Link to="/proposals/new" className="btn-primary">
            Propose Problem
          </Link>
        </div>
      </div>

      <div className="flex gap-2 mb-6 flex-wrap">
        {DOMAINS.map((domain) => (
          <button
            key={domain}
            onClick={() => setSelectedDomain(domain)}
            className={`px-3 py-1.5 rounded-full text-sm font-medium transition-colors ${
              selectedDomain === domain
                ? 'bg-primary-600 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            {domain}
          </button>
        ))}
      </div>

      {loading ? (
        <LoadingSpinner />
      ) : problems.length === 0 ? (
        <div className="card text-center py-12 text-gray-500">
          No problems found in this domain.
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {problems.map((problem) => (
            <ProblemCard key={problem.id} problem={problem} />
          ))}
        </div>
      )}
    </div>
  )
}
