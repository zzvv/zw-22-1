import request from './request.js'

export function listTrainingCourses(params) {
  return request.get('/training-courses', { params })
}

export function createTrainingCourse(data) {
  return request.post('/training-courses', data)
}

export function updateTrainingCourse(id, data) {
  return request.put(`/training-courses/${id}`, data)
}

export function deleteTrainingCourse(id) {
  return request.delete(`/training-courses/${id}`)
}
