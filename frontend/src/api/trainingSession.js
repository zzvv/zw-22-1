import request from './request.js'

export function listTrainingSessions(params) {
  return request.get('/training-sessions', { params })
}

export function createTrainingSession(data) {
  return request.post('/training-sessions', data)
}

export function updateTrainingSession(id, data) {
  return request.put(`/training-sessions/${id}`, data)
}

export function deleteTrainingSession(id) {
  return request.delete(`/training-sessions/${id}`)
}
