import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { submitProposal } from '../../api/proposals'
import MarkdownRenderer from '../shared/MarkdownRenderer'

const DOMAINS = [
  'Number Theory',
  'Combinatorics',
  'Analysis',
  'Functional Analysis',
  'Algebra',
  'Geometry',
  'Topology',
  'Probability',
  'Other',
]

export default function SubmitProposal() {
  const navigate = useNavigate()
  const [title, setTitle] = useState('')
  const [statement, setStatement] = useState('')
  const [domain, setDomain] = useState(DOMAINS[0])
  const [motivation, setMotivation] = useState('')
  const [showPreview, setShowPreview] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!title.trim() || !statement.trim() || !motivation.trim()) {
      setError('All fields are required.')
      return
    }

    setSubmitting(true)
    setError('')
    try {
      const proposal = await submitProposal({ title, statement, domain, motivation })
      navigate(`/proposals/${proposal.id}`)
    } catch (err: any) {
      setError(err.response?.data?.detail ?? 'Failed to submit proposal')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="p-6 max-w-4xl mx-auto">
      <h1 className="text-2xl font-bold text-gray-900 mb-2">Submit a Problem Proposal</h1>
      <p className="text-gray-600 mb-6">
        Propose a frontier mathematics problem for the community. Your proposal needs{' '}
        at least 3 approvals from other mathematicians to become an active channel.
      </p>

      {error && (
        <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-6">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Title</label>
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            className="w-full border border-gray-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
            placeholder="e.g., Exploring the Distribution of Mersenne Primes"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Domain</label>
          <select
            value={domain}
            onChange={(e) => setDomain(e.target.value)}
            className="w-full border border-gray-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            {DOMAINS.map((d) => (
              <option key={d} value={d}>{d}</option>
            ))}
          </select>
        </div>

        <div>
          <div className="flex items-center justify-between mb-1">
            <label className="text-sm font-medium text-gray-700">
              Problem Statement (Markdown + LaTeX)
            </label>
            <button
              type="button"
              onClick={() => setShowPreview(!showPreview)}
              className="text-sm text-primary-600 hover:text-primary-800"
            >
              {showPreview ? 'Edit' : 'Preview'}
            </button>
          </div>
          {showPreview ? (
            <div className="p-4 border border-gray-300 rounded-lg min-h-[200px] bg-gray-50">
              <MarkdownRenderer content={statement} />
            </div>
          ) : (
            <textarea
              value={statement}
              onChange={(e) => setStatement(e.target.value)}
              className="w-full border border-gray-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-primary-500 font-mono text-sm"
              rows={10}
              placeholder="State the problem precisely. Use $...$ for inline math and $$...$$ for display math."
            />
          )}
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Motivation (why is this interesting?)
          </label>
          <textarea
            value={motivation}
            onChange={(e) => setMotivation(e.target.value)}
            className="w-full border border-gray-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
            rows={4}
            placeholder="Explain why this problem is worth pursuing, its connections to other areas, and what makes it suitable for collaborative work."
          />
        </div>

        <div className="flex gap-3">
          <button type="submit" disabled={submitting} className="btn-primary">
            {submitting ? 'Submitting...' : 'Submit Proposal'}
          </button>
          <button type="button" onClick={() => navigate('/proposals')} className="btn-secondary">
            Cancel
          </button>
        </div>
      </form>
    </div>
  )
}
