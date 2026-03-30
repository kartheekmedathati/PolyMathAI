import client from './client'

export async function getMessages(problemId: string, cursor?: string) {
  const response = await client.get(`/problems/${problemId}/messages`, {
    params: { cursor },
  })
  return response.data
}

export async function sendMessage(problemId: string, content: string, parentMessageId?: string) {
  const response = await client.post(`/problems/${problemId}/messages`, {
    content,
    parent_message_id: parentMessageId,
  })
  return response.data
}
