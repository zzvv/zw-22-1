import request from './request.js'

export function listBoardings(params) {
  return request.get('/boardings', { params })
}

export function createBoarding(data) {
  return request.post('/boardings', data)
}

export function checkoutBoarding(id) {
  return request.put(`/boardings/${id}/checkout`)
}

export function deleteBoarding(id) {
  return request.delete(`/boardings/${id}`)
}
