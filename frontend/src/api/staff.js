import request from './request.js'

export function listStaff(params) {
  return request.get('/staff', { params })
}

export function createStaff(data) {
  return request.post('/staff', data)
}

export function updateStaff(id, data) {
  return request.put(`/staff/${id}`, data)
}

export function deleteStaff(id) {
  return request.delete(`/staff/${id}`)
}
