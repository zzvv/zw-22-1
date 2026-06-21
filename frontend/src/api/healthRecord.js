import request from './request.js'

export function listHealthRecords(params) {
  return request.get('/health-records', { params })
}

export function createHealthRecord(data) {
  return request.post('/health-records', data)
}

export function updateHealthRecord(id, data) {
  return request.put(`/health-records/${id}`, data)
}

export function deleteHealthRecord(id) {
  return request.delete(`/health-records/${id}`)
}

export function getReminders() {
  return request.get('/health-records/reminders')
}
