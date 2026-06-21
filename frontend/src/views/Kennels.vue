<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()">新增笼位</el-button>
      <el-select v-model="filterStatus" placeholder="状态筛选" clearable style="width: 140px; margin-left: 12px;">
        <el-option label="可用" value="available" />
        <el-option label="占用" value="occupied" />
        <el-option label="清洁中" value="cleaning" />
      </el-select>
    </div>
    <el-table :data="filteredList" size="small" border>
      <el-table-column prop="code" label="编号" width="120" />
      <el-table-column prop="size" label="尺寸" width="100">
        <template #default="{ row }">{{ sizeText(row.size) }}</template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)" size="small">{{ statusText(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="remark" label="备注" />
      <el-table-column label="操作" width="180">
        <template #default="{ row }">
          <el-button size="small" text @click="openDialog(row)">编辑</el-button>
          <el-button size="small" text @click="setStatus(row)">状态</el-button>
          <el-button size="small" text type="danger" @click="remove(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑笼位' : '新增笼位'" width="480px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="编号"><el-input v-model="form.code" /></el-form-item>
        <el-form-item label="尺寸">
          <el-select v-model="form.size" style="width: 100%">
            <el-option label="小型" value="small" />
            <el-option label="中型" value="medium" />
            <el-option label="大型" value="large" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="form.status" style="width: 100%">
            <el-option label="可用" value="available" />
            <el-option label="占用" value="occupied" />
            <el-option label="清洁中" value="cleaning" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注"><el-input v-model="form.remark" type="textarea" :rows="2" /></el-form-item>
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
import { listKennels, createKennel, updateKennel, updateKennelStatus, deleteKennel } from '../api/kennel.js'

const list = ref([])
const filterStatus = ref('')
const dialogVisible = ref(false)
const form = ref({})

const filteredList = computed(() => {
  if (!filterStatus.value) return list.value
  return list.value.filter(k => k.status === filterStatus.value)
})

function sizeText(s) {
  const map = { small: '小型', medium: '中型', large: '大型' }
  return map[s] || s
}
function statusText(s) {
  const map = { available: '可用', occupied: '占用', cleaning: '清洁中' }
  return map[s] || s
}
function statusType(s) {
  const map = { available: 'success', occupied: 'danger', cleaning: 'warning' }
  return map[s] || 'info'
}

async function load() {
  list.value = await listKennels()
}

function openDialog(row = null) {
  form.value = row ? { ...row } : { size: 'medium', status: 'available' }
  dialogVisible.value = true
}

async function submit() {
  const data = { ...form.value }
  if (data.id) {
    await updateKennel(data.id, data)
  } else {
    await createKennel(data)
  }
  dialogVisible.value = false
  await load()
}

async function setStatus(row) {
  const { value } = await ElMessageBox.prompt('请输入新状态', '更新状态', {
    inputValue: row.status,
    confirmButtonText: '确定',
    cancelButtonText: '取消',
  }).catch(() => ({}))
  if (!value) return
  await updateKennelStatus(row.id, value)
  await load()
}

async function remove(id) {
  await ElMessageBox.confirm('确认删除该笼位？', '提示', { type: 'warning' })
  await deleteKennel(id)
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
</style>
