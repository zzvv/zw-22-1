<template>
  <div>
    <div class="stats-grid">
      <el-card v-for="item in statsList" :key="item.label" shadow="hover">
        <div class="stat-value">{{ item.value }}</div>
        <div class="stat-label">{{ item.label }}</div>
      </el-card>
    </div>

    <div class="dashboard-section">
      <el-row :gutter="20">
        <el-col :span="12">
          <el-card title="最近寄养" header="最近寄养">
            <el-table :data="data.recent_boardings" size="small" border>
              <el-table-column prop="pet.name" label="宠物" />
              <el-table-column prop="pet.owner.name" label="主人" />
              <el-table-column prop="kennel.code" label="笼位" />
              <el-table-column prop="status" label="状态" width="90">
                <template #default="{ row }">
                  <el-tag :type="row.status === 'checked_in' ? 'success' : 'info'" size="small">{{ row.status === 'checked_in' ? '入住中' : '已退房' }}</el-tag>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </el-col>
        <el-col :span="12">
          <el-card title="即将上课" header="即将上课">
            <el-table :data="data.upcoming_sessions" size="small" border>
              <el-table-column prop="session_date" label="时间" width="160">
                <template #default="{ row }">{{ fmtDate(row.session_date) }}</template>
              </el-table-column>
              <el-table-column prop="order.pet.name" label="宠物" />
              <el-table-column prop="trainer.name" label="教练" />
              <el-table-column prop="content" label="内容" />
            </el-table>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <el-card title="库存预警" header="库存预警">
      <el-table :data="data.low_stock_products" size="small" border>
        <el-table-column prop="name" label="商品" />
        <el-table-column prop="category" label="分类" />
        <el-table-column prop="price" label="价格" />
        <el-table-column prop="stock" label="库存" width="90" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { getDashboard } from '../api/dashboard.js'

const data = ref({ stats: {}, recent_boardings: [], upcoming_sessions: [], low_stock_products: [] })

const statsList = computed(() => {
  const s = data.value.stats || {}
  return [
    { label: '客户数', value: s.total_customers || 0 },
    { label: '宠物数', value: s.total_pets || 0 },
    { label: '今日入住', value: s.boarding_today || 0 },
    { label: '训练进行中', value: s.active_trainings || 0 },
    { label: '待提醒', value: s.pending_reminders || 0 },
    { label: '今日营收', value: '¥' + (s.today_revenue || 0) },
  ]
})

function fmtDate(d) {
  if (!d) return '-'
  return d.split('T').join(' ')
}

async function load() {
  data.value = await getDashboard()
}

onMounted(load)
</script>

<style scoped>
.stats-grid { display: grid; grid-template-columns: repeat(6, 1fr); gap: 16px; margin-bottom: 20px; }
.stat-value { font-size: 24px; font-weight: 700; color: #00b894; }
.stat-label { font-size: 13px; color: #666; margin-top: 4px; }
.dashboard-section { margin-bottom: 20px; }
</style>
