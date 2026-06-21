import request from './request.js'

export function listSaleOrders(params) {
  return request.get('/sale-orders', { params })
}

export function createSaleOrder(data) {
  return request.post('/sale-orders', data)
}

export function paySaleOrder(id) {
  return request.put(`/sale-orders/${id}/pay`)
}

export function deleteSaleOrder(id) {
  return request.delete(`/sale-orders/${id}`)
}
