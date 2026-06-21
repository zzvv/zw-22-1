import request from './request.js'

export function listDailyCares(params) {
  return request.get('/daily-cares', { params })
}

export function createDailyCare(data) {
  return request.post('/daily-cares', data)
}

export function updateDailyCare(id, data) {
  return request.put(`/daily-cares/${id}`, data)
}

export function deleteDailyCare(id) {
  return request.delete(`/daily-cares/${id}`)
}
