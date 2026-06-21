import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getMe } from '../api/auth.js'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(null)

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => userInfo.value?.role === 'admin')

  function setToken(t) {
    token.value = t
    localStorage.setItem('token', t)
  }

  async function loadUser() {
    if (!token.value) return
    try {
      userInfo.value = await getMe()
    } catch (e) {
      logout()
    }
  }

  function logout() {
    token.value = ''
    userInfo.value = null
    localStorage.removeItem('token')
  }

  return { token, userInfo, isLoggedIn, isAdmin, setToken, loadUser, logout }
})
