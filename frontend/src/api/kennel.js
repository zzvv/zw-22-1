import request from './request.js'

export function listKennels(params) {
  return request.get('/kennels', { params })
}

export function createKennel(data) {
  return request.post('/kennels', data)
}

export function updateKennel(id, data) {
  return request.put(`/kennels/${id}`, data)
}

export function updateKennelStatus(id, status) {
  return request.post(`/kennels/${id}/status`, null, { params: { status } })
}

export function deleteKennel(id) {
  return request.delete(`/kennels/${id}`)
}
