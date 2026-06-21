<template>
  <div class="login">
    <div class="login-card">
      <div class="login-title">
        <el-icon :size="40"><Chicken /></el-icon>
        <h2>宠物寄养训练中心 CRM</h2>
      </div>
      <el-form :model="form" label-position="top" @keyup.enter="submit">
        <el-form-item label="用户名">
          <el-input v-model="form.username" placeholder="admin" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="form.password" type="password" placeholder="admin123" show-password />
        </el-form-item>
        <el-button type="primary" style="width: 100%" @click="submit" :loading="loading">登录</el-button>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../stores/user.js'
import { login } from '../api/auth.js'

const router = useRouter()
const store = useUserStore()
const loading = ref(false)
const form = ref({ username: 'admin', password: 'admin123' })

async function submit() {
  loading.value = true
  try {
    const res = await login(form.value)
    store.setToken(res.access_token)
    await store.loadUser()
    ElMessage.success('登录成功')
    router.push('/')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login { height: 100vh; display: flex; align-items: center; justify-content: center; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
.login-card { width: 400px; padding: 40px; background: #fff; border-radius: 12px; box-shadow: 0 10px 40px rgba(0,0,0,0.15); }
.login-title { display: flex; align-items: center; gap: 12px; margin-bottom: 24px; color: #333; }
.login-title h2 { margin: 0; font-size: 22px; }
</style>
