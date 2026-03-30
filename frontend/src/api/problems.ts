import client from './client'

export async function getProblems(params?: {
  domain?: string
  status?: string
  skip?: number
  limit?: number
}) {
  const response = await client.get('/problems', { params })
  return response.data
}

export async function getProblem(id: string) {
  const response = await client.get(`/problems/${id}`)
  return response.data
}

export async function createProblem(data: {
  title: string
  statement: string
  domain: string
  difficulty_label?: string
}) {
  const response = await client.post('/problems', data)
  return response.data
}
