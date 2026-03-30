import client from './client'

export async function getUsers(role?: string) {
  const response = await client.get('/users', { params: { role } })
  return response.data
}

export async function approveUser(userId: string) {
  const response = await client.patch(`/users/${userId}/approve`)
  return response.data
}

export async function updateUserRole(userId: string, role: string) {
  const response = await client.patch(`/users/${userId}/role`, { role })
  return response.data
}
