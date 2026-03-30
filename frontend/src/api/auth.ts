import client from './client'

export async function initiateLogin(provider: 'google' | 'github') {
  const response = await client.get(`/auth/login/${provider}`)
  window.location.href = response.data.authorization_url
}

export async function register(username: string, password: string) {
  const response = await client.post('/auth/register', { username, password })
  const { access_token, refresh_token } = response.data
  localStorage.setItem('access_token', access_token)
  localStorage.setItem('refresh_token', refresh_token)
  return response.data
}

export async function login(username: string, password: string) {
  const response = await client.post('/auth/login', { username, password })
  const { access_token, refresh_token } = response.data
  localStorage.setItem('access_token', access_token)
  localStorage.setItem('refresh_token', refresh_token)
  return response.data
}

export async function devLogin(email: string, displayName: string, role: string = 'admin') {
  const response = await client.post('/auth/dev-login', null, {
    params: { email, display_name: displayName, role },
  })
  const { access_token, refresh_token } = response.data
  localStorage.setItem('access_token', access_token)
  localStorage.setItem('refresh_token', refresh_token)
  return response.data
}

export async function getMe() {
  const response = await client.get('/users/me')
  return response.data
}

export function logout() {
  localStorage.removeItem('access_token')
  localStorage.removeItem('refresh_token')
  window.location.href = '/login'
}
