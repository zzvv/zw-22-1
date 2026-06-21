import request from './request.js'

export function login(data) {
  const params = new URLSearchParams()
  params.append('username', data.username)
  params.append('password', data.password)
  return request.post('/auth/login', params, { headers: { 'Content-Type': 'application/x-www-form-urlencoded' } })
}

export function getMe() {
  return request.get('/auth/me')
}
