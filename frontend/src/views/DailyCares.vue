<template>
  <div>
    <div class="toolbar">
      <el-select v-model="selectedBoarding" placeholder="选择寄养记录" filterable style="width: 300px;" @change="load">
        <el-option v-for="b in boardings" :key="b.id" :label="b.pet?.name + ' - ' + fmtDate(b.check_in)" :value="b.id" />
      </el-select>
      <el-button type="primary" style="margin-left: 12px;" @click="openDialog()" :disabled="!selectedBoarding">新增护理</el-button>
    </div>
    <el-table :data="list" size="small" border v-loading="!selectedBoarding">
      <el-table-column prop="care_date" label="日期" width="120">
        <template #default="{ row }">{{ fmtDate(row.care_date) }}</template>
      </el-table-column>
      <el-table-column prop="food_status" label="进食" width="100" />
      <el-table-column prop="poop_status" label="排便" width="100" />
      <el-table-column prop="mood" label="情绪" width="100" />
      <el-table-column prop="note" label="备注" />
      <el-table-column label="操作" width="140">
        <template #default="{ row }">
          <el-button size="small" text @click="openDialog(row)">编辑</el-button>
          <el-button size="small" text type="danger" @click="remove(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑护理' : '新增护理'" width="480px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="日期">
          <el-date-picker v-model="form.care_date" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="进食"><el-input v-model="form.food_status" /></el-form-item>
        <el-form-item label="排便"><el-input v-model="form.poop_status" /></el-form-item>
        <el-form-item label="情绪"><el-input v-model="form.mood" /></el-form-item>
        <el-form-item label="照片"><el-input v-model="form.photo_url" placeholder="图片 URL" /></el-form-item>
        <el-form-item label="备注"><el-input v-model="form.note" type="textarea" :rows="2" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { listDailyCares, createDailyCare, updateDailyCare, deleteDailyCare } from '../api/dailyCare.js'
import { listBoardings } from '../api/boarding.js'

const list = ref([])
const boardings = ref([])
const selectedBoarding = ref('')
const dialogVisible = ref(false)
const form = ref({})

function fmtDate(d) {
  if (!d) return '-'
  return d.split('T')[0]
}

async function load() {
  if (!selectedBoarding.value) return
  list.value = await listDailyCares({ boarding_id: selectedBoarding.value })
}

async function loadBoardings() {
  boardings.value = await listBoardings({ status: 'checked_in' })
}

function openDialog(row = null) {
  form.value = row ? { ...row } : { boarding_id: selectedBoarding.value, care_date: new Date().toISOString().slice(0, 10) }
  dialogVisible.value = true
}

async function submit() {
  const data = { ...form.value }
  if (data.id) {
    await updateDailyCare(data.id, data)
  } else {
    await createDailyCare(data)
  }
  dialogVisible.value = false
  await load()
}

async function remove(id) {
  await ElMessageBox.confirm('确认删除该护理记录？', '提示', { type: 'warning' })
  await deleteDailyCare(id)
  await load()
}

onMounted(() => {
  loadBoardings()
})
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
</style>
