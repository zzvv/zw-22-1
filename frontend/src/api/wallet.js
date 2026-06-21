import request from './request.js'

export function listWallets(params) {
  return request.get('/wallets', { params })
}

export function getWalletByCustomer(customerId) {
  return request.get(`/wallets/customer/${customerId}`)
}

export function createWallet(data) {
  return request.post('/wallets', data)
}

export function rechargeWallet(customerId, data) {
  return request.post(`/wallets/recharge/${customerId}`, data)
}

export function deductWallet(data) {
  return request.post('/wallets/deduct', data)
}

export function freezeWallet(customerId, data) {
  return request.put(`/wallets/freeze/${customerId}`, data)
}

export function reverseTransaction(data) {
  return request.post('/wallets/reverse', data)
}

export function listTransactions(params) {
  return request.get('/wallets/transactions', { params })
}

export function getTransaction(txId) {
  return request.get(`/wallets/transactions/${txId}`)
}
