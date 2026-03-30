import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { getProposals } from '../../api/proposals'
import LoadingSpinner from '../shared/LoadingSpinner'

interface Proposal {
  id: string
  title: string
  domain: string
  status: string
  proposer: { display_name: string } | null
  approve_count: number
  reject_count: number
  required_votes: number
  created_at: string
}

export default function ProposalList() {
  const [proposals, setProposals] = useState<Proposal[]>([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState<string>('pending')

  useEffect(() => {
    setLoading(true)
    getProposals({ status: filter || undefined })
      .then((data) => setProposals(data.items))
      .finally(() => setLoading(false))
  }, [filter])

  return (
    <div className="p-6 max-w-4xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Problem Proposals</h1>
        <Link to="/proposals/new" className="btn-primary">
          Submit Proposal
        </Link>
      </div>

      <div className="flex gap-2 mb-6">
        {['pending', 'approved', 'rejected', ''].map((status) => (
          <button
            key={status}
            onClick={() => setFilter(status)}
            className={`px-3 py-1.5 rounded-full text-sm font-medium ${
              filter === status
                ? 'bg-primary-600 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            {status || 'All'}
          </button>
        ))}
      </div>

      {loading ? (
        <LoadingSpinner />
      ) : proposals.length === 0 ? (
        <div className="card text-center py-12 text-gray-500">
          No proposals found.
        </div>
      ) : (
        <div className="space-y-3">
          {proposals.map((proposal) => (
            <Link
              key={proposal.id}
              to={`/proposals/${proposal.id}`}
              className="card block hover:shadow-md transition-shadow"
            >
              <div className="flex items-start justify-between">
                <div>
                  <h3 className="font-semibold text-gray-900">{proposal.title}</h3>
                  <div className="flex gap-2 mt-1">
                    <span className="badge badge-domain">{proposal.domain}</span>
                    <span className={`badge badge-${proposal.status}`}>{proposal.status}</span>
                  </div>
                  <p className="text-sm text-gray-500 mt-1">
                    by {proposal.proposer?.display_name ?? 'Unknown'} &middot;{' '}
                    {new Date(proposal.created_at).toLocaleDateString()}
                  </p>
                </div>
                <div className="text-right shrink-0">
                  <div className="text-sm">
                    <span className="text-green-600 font-medium">{proposal.approve_count}</span>
                    <span className="text-gray-400"> / </span>
                    <span className="text-gray-600">{proposal.required_votes} needed</span>
                  </div>
                  {proposal.reject_count > 0 && (
                    <div className="text-xs text-red-500">{proposal.reject_count} rejections</div>
                  )}
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}
