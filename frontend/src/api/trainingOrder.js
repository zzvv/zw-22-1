import request from './request.js'

export function listTrainingOrders(params) {
  return request.get('/training-orders', { params })
}

export function createTrainingOrder(data) {
  return request.post('/training-orders', data)
}

export function updateTrainingOrder(id, data) {
  return request.put(`/training-orders/${id}`, data)
}

export function deleteTrainingOrder(id) {
  return request.delete(`/training-orders/${id}`)
}
