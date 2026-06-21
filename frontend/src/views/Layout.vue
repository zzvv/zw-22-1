<template>
  <el-container class="layout">
    <el-aside width="220px" class="aside">
      <div class="logo">
        <el-icon :size="22"><Chicken /></el-icon>
        <span>宠物寄养训练 CRM</span>
      </div>
      <el-menu :default-active="route.path" router class="menu" background-color="#2d3436" text-color="#b2bec3" active-text-color="#00b894">
        <el-menu-item index="/dashboard"><el-icon><Odometer /></el-icon><span>数据看板</span></el-menu-item>
        <el-sub-menu index="1">
          <template #title><el-icon><User /></el-icon><span>客户与宠物</span></template>
          <el-menu-item index="/customers">客户管理</el-menu-item>
          <el-menu-item index="/pets">宠物档案</el-menu-item>
          <el-menu-item index="/health-records">健康提醒</el-menu-item>
        </el-sub-menu>
        <el-sub-menu index="2">
          <template #title><el-icon><House /></el-icon><span>寄养服务</span></template>
          <el-menu-item index="/kennels">笼位管理</el-menu-item>
          <el-menu-item index="/boardings">寄养记录</el-menu-item>
          <el-menu-item index="/daily-cares">每日护理</el-menu-item>
        </el-sub-menu>
        <el-sub-menu index="3">
          <template #title><el-icon><Medal /></el-icon><span>训练服务</span></template>
          <el-menu-item index="/staff">员工教练</el-menu-item>
          <el-menu-item index="/training-courses">训练课程</el-menu-item>
          <el-menu-item index="/training-orders">训练订单</el-menu-item>
          <el-menu-item index="/training-sessions">课时安排</el-menu-item>
        </el-sub-menu>
        <el-sub-menu index="4">
          <template #title><el-icon><ShoppingBag /></el-icon><span>商城销售</span></template>
          <el-menu-item index="/products">商品库存</el-menu-item>
          <el-menu-item index="/sale-orders">销售订单</el-menu-item>
        </el-sub-menu>
        <el-menu-item index="/wallets"><el-icon><Wallet /></el-icon><span>会员钱包</span></el-menu-item>
        <el-menu-item index="/users" v-if="userStore.isAdmin"><el-icon><Setting /></el-icon><span>用户管理</span></el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <span class="header-title">{{ pageTitle }}</span>
        <div class="header-right">
          <el-tag v-if="userStore.userInfo" size="small" effect="plain">{{ userStore.userInfo.real_name || userStore.userInfo.username }}</el-tag>
          <el-button size="small" text @click="logout"><el-icon><SwitchButton /></el-icon> 退出</el-button>
        </div>
      </el-header>
      <el-main class="main"><router-view /></el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../stores/user.js'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const pageTitle = computed(() => {
  const map = {
    '/dashboard': '数据看板',
    '/customers': '客户管理',
    '/pets': '宠物档案',
    '/health-records': '健康提醒',
    '/kennels': '笼位管理',
    '/boardings': '寄养记录',
    '/daily-cares': '每日护理',
    '/staff': '员工教练',
    '/training-courses': '训练课程',
    '/training-orders': '训练订单',
    '/training-sessions': '课时安排',
    '/products': '商品库存',
    '/sale-orders': '销售订单',
    '/wallets': '会员钱包',
    '/users': '用户管理',
  }
  return map[route.path] || '宠物寄养训练中心 CRM'
})

function logout() {
  userStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.layout { height: 100vh; background: #f5f7fa; }
.aside { background: #2d3436; }
.logo { height: 56px; display: flex; align-items: center; gap: 10px; padding: 0 18px; color: #fff; font-size: 16px; font-weight: 600; border-bottom: 1px solid #636e72; }
.menu { border-right: none; }
.header { display: flex; align-items: center; justify-content: space-between; background: #fff; border-bottom: 1px solid #e4e7ed; box-shadow: 0 1px 4px rgba(0,0,0,0.04); }
.header-title { font-size: 16px; font-weight: 600; color: #333; }
.header-right { display: flex; align-items: center; gap: 12px; }
.main { padding: 20px; overflow: auto; }
</style>
