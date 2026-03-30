import client from './client'

export async function promptAI(problemId: string, prompt: string, provider: string = 'claude') {
  const response = await client.post(`/problems/${problemId}/ai-prompt`, {
    prompt,
    provider,
  })
  return response.data
}

export async function getProviders() {
  const response = await client.get('/ai/providers')
  return response.data
}
