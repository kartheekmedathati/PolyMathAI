import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { getProposal, castVote } from '../../api/proposals'
import { useAuthStore } from '../../stores/authStore'
import MarkdownRenderer from '../shared/MarkdownRenderer'
import LoadingSpinner from '../shared/LoadingSpinner'

interface Vote {
  id: string
  voter: { display_name: string } | null
  vote: 'approve' | 'reject'
  comment: string | null
  created_at: string
}

interface ProposalDetail {
  id: string
  title: string
  statement: string
  domain: string
  motivation: string
  status: string
  required_votes: number
  proposer: { id: string; display_name: string } | null
  approve_count: number
  reject_count: number
  votes: Vote[]
  promoted_problem_id: string | null
  created_at: string
}

export default function ProposalDetail() {
  const { proposalId } = useParams<{ proposalId: string }>()
  const [proposal, setProposal] = useState<ProposalDetail | null>(null)
  const [loading, setLoading] = useState(true)
  const [voteComment, setVoteComment] = useState('')
  const [voting, setVoting] = useState(false)
  const { user } = useAuthStore()

  const loadProposal = () => {
    if (!proposalId) return
    getProposal(proposalId)
      .then(setProposal)
      .finally(() => setLoading(false))
  }

  useEffect(loadProposal, [proposalId])

  const handleVote = async (vote: 'approve' | 'reject') => {
    if (!proposalId) return
    setVoting(true)
    try {
      await castVote(proposalId, vote, voteComment || undefined)
      setVoteComment('')
      loadProposal()
    } catch (err: any) {
      alert(err.response?.data?.detail ?? 'Failed to vote')
    } finally {
      setVoting(false)
    }
  }

  if (loading) return <LoadingSpinner />
  if (!proposal) return <div className="p-6">Proposal not found.</div>

  const hasVoted = proposal.votes.some((v) => v.voter?.display_name === user?.display_name)
  const isProposer = proposal.proposer?.id === user?.id

  return (
    <div className="p-6 max-w-4xl mx-auto">
      <div className="card mb-6">
        <div className="flex items-start justify-between mb-4">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">{proposal.title}</h1>
            <div className="flex gap-2 mt-2">
              <span className="badge badge-domain">{proposal.domain}</span>
              <span className={`badge badge-${proposal.status}`}>{proposal.status}</span>
            </div>
          </div>
          <div className="text-right">
            <div className="text-lg font-bold text-green-600">
              {proposal.approve_count} / {proposal.required_votes}
            </div>
            <div className="text-xs text-gray-500">approvals needed</div>
          </div>
        </div>

        <p className="text-sm text-gray-500 mb-4">
          Proposed by {proposal.proposer?.display_name ?? 'Unknown'} on{' '}
          {new Date(proposal.created_at).toLocaleDateString()}
        </p>

        <div className="mb-6">
          <h2 className="text-sm font-semibold text-gray-700 uppercase mb-2">Problem Statement</h2>
          <div className="p-4 bg-gray-50 rounded-lg border">
            <MarkdownRenderer content={proposal.statement} />
          </div>
        </div>

        <div className="mb-6">
          <h2 className="text-sm font-semibold text-gray-700 uppercase mb-2">Motivation</h2>
          <div className="p-4 bg-gray-50 rounded-lg border">
            <MarkdownRenderer content={proposal.motivation} />
          </div>
        </div>

        {proposal.promoted_problem_id && (
          <div className="p-3 bg-green-50 border border-green-200 rounded-lg text-green-800 text-sm">
            This proposal has been approved and promoted to a problem channel.
          </div>
        )}
      </div>

      {/* Voting */}
      {proposal.status === 'pending' && !hasVoted && !isProposer && (
        <div className="card mb-6">
          <h2 className="font-semibold text-gray-900 mb-3">Cast Your Vote</h2>
          <textarea
            value={voteComment}
            onChange={(e) => setVoteComment(e.target.value)}
            placeholder="Optional comment..."
            className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm mb-3 focus:outline-none focus:ring-2 focus:ring-primary-500"
            rows={2}
          />
          <div className="flex gap-2">
            <button
              onClick={() => handleVote('approve')}
              disabled={voting}
              className="btn-success"
            >
              Approve
            </button>
            <button
              onClick={() => handleVote('reject')}
              disabled={voting}
              className="btn-danger"
            >
              Reject
            </button>
          </div>
        </div>
      )}

      {/* Votes */}
      <div className="card">
        <h2 className="font-semibold text-gray-900 mb-3">
          Votes ({proposal.votes.length})
        </h2>
        {proposal.votes.length === 0 ? (
          <p className="text-gray-500 text-sm">No votes yet.</p>
        ) : (
          <div className="space-y-3">
            {proposal.votes.map((vote) => (
              <div key={vote.id} className="flex items-start gap-3 p-3 bg-gray-50 rounded-lg">
                <span className={`badge ${vote.vote === 'approve' ? 'badge-approved' : 'badge-rejected'}`}>
                  {vote.vote}
                </span>
                <div>
                  <span className="font-medium text-sm">
                    {vote.voter?.display_name ?? 'Unknown'}
                  </span>
                  {vote.comment && (
                    <p className="text-sm text-gray-600 mt-1">{vote.comment}</p>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
