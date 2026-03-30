import client from './client'

export async function getProposals(params?: { status?: string; skip?: number; limit?: number }) {
  const response = await client.get('/proposals', { params })
  return response.data
}

export async function getProposal(id: string) {
  const response = await client.get(`/proposals/${id}`)
  return response.data
}

export async function submitProposal(data: {
  title: string
  statement: string
  domain: string
  motivation: string
}) {
  const response = await client.post('/proposals', data)
  return response.data
}

export async function castVote(proposalId: string, vote: 'approve' | 'reject', comment?: string) {
  const response = await client.post(`/proposals/${proposalId}/vote`, {
    vote,
    comment,
  })
  return response.data
}
