<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()">新增记录</el-button>
      <el-select v-model="filterType" placeholder="类型" clearable style="width: 140px; margin-left: 12px;">
        <el-option label="疫苗" value="vaccine" />
        <el-option label="驱虫" value="deworm" />
        <el-option label="体检" value="checkup" />
      </el-select>
      <el-select v-model="filterPet" placeholder="宠物筛选" clearable filterable style="width: 160px; margin-left: 12px;">
        <el-option v-for="p in pets" :key="p.id" :label="p.name" :value="p.id" />
      </el-select>
    </div>
    <el-table :data="filteredList" size="small" border>
      <el-table-column prop="pet.name" label="宠物" width="100" />
      <el-table-column prop="record_type" label="类型" width="100">
        <template #default="{ row }">{{ typeText(row.record_type) }}</template>
      </el-table-column>
      <el-table-column prop="record_date" label="记录日期" width="110">
        <template #default="{ row }">{{ fmtDate(row.record_date) }}</template>
      </el-table-column>
      <el-table-column prop="next_date" label="下次提醒" width="110">
        <template #default="{ row }">
          <span :style="isOverdue(row.next_date) ? 'color: #f56c6c; font-weight: bold;' : ''">{{ fmtDate(row.next_date) }}</span>
        </template>
      </el-table-column>
      <el-table-column prop="description" label="说明" />
      <el-table-column label="操作" width="140">
        <template #default="{ row }">
          <el-button size="small" text @click="openDialog(row)">编辑</el-button>
          <el-button size="small" text type="danger" @click="remove(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑记录' : '新增记录'" width="520px">
      <el-form :model="form" label-width="90px">
        <el-form-item label="宠物">
          <el-select v-model="form.pet_id" filterable style="width: 100%">
            <el-option v-for="p in pets" :key="p.id" :label="p.name" :value="p.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="form.record_type" style="width: 100%">
            <el-option label="疫苗" value="vaccine" />
            <el-option label="驱虫" value="deworm" />
            <el-option label="体检" value="checkup" />
          </el-select>
        </el-form-item>
        <el-form-item label="记录日期">
          <el-date-picker v-model="form.record_date" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="下次日期">
          <el-date-picker v-model="form.next_date" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="说明"><el-input v-model="form.description" type="textarea" :rows="2" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { listHealthRecords, createHealthRecord, updateHealthRecord, deleteHealthRecord } from '../api/healthRecord.js'
import { listPets } from '../api/pet.js'

const list = ref([])
const pets = ref([])
const filterType = ref('')
const filterPet = ref('')
const dialogVisible = ref(false)
const form = ref({})

const filteredList = computed(() => {
  let res = list.value
  if (filterType.value) res = res.filter(r => r.record_type === filterType.value)
  if (filterPet.value) res = res.filter(r => r.pet_id === filterPet.value)
  return res
})

function typeText(t) {
  const map = { vaccine: '疫苗', deworm: '驱虫', checkup: '体检' }
  return map[t] || t
}
function fmtDate(d) {
  if (!d) return '-'
  return d.split('T')[0]
}
function isOverdue(d) {
  if (!d) return false
  return new Date(d) < new Date().setHours(0,0,0,0)
}

async function load() {
  list.value = await listHealthRecords()
  pets.value = await listPets()
}

function openDialog(row = null) {
  form.value = row ? { ...row } : { record_type: 'vaccine' }
  dialogVisible.value = true
}

async function submit() {
  const data = { ...form.value }
  if (data.id) {
    await updateHealthRecord(data.id, data)
  } else {
    await createHealthRecord(data)
  }
  dialogVisible.value = false
  await load()
}

async function remove(id) {
  await ElMessageBox.confirm('确认删除该记录？', '提示', { type: 'warning' })
  await deleteHealthRecord(id)
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
</style>
