<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()">登记入住</el-button>
      <el-select v-model="filterStatus" placeholder="状态" clearable style="width: 120px; margin-left: 12px;">
        <el-option label="入住中" value="checked_in" />
        <el-option label="已退房" value="checked_out" />
      </el-select>
    </div>
    <el-table :data="filteredList" size="small" border>
      <el-table-column prop="pet.name" label="宠物" width="100" />
      <el-table-column prop="pet.owner.name" label="主人" width="100" />
      <el-table-column prop="kennel.code" label="笼位" width="100" />
      <el-table-column prop="check_in" label="入住时间" width="160">
        <template #default="{ row }">{{ fmtDate(row.check_in) }}</template>
      </el-table-column>
      <el-table-column prop="check_out" label="退房时间" width="160">
        <template #default="{ row }">{{ fmtDate(row.check_out) }}</template>
      </el-table-column>
      <el-table-column prop="daily_fee" label="日费" width="100" />
      <el-table-column prop="total_fee" label="总费" width="100" />
      <el-table-column prop="status" label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="row.status === 'checked_in' ? 'success' : 'info'" size="small">{{ row.status === 'checked_in' ? '入住中' : '已退房' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="180">
        <template #default="{ row }">
          <el-button size="small" text v-if="row.status === 'checked_in'" @click="checkout(row.id)">退房结算</el-button>
          <el-button size="small" text type="danger" @click="remove(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" title="登记入住" width="520px">
      <el-form :model="form" label-width="90px">
        <el-form-item label="宠物">
          <el-select v-model="form.pet_id" filterable style="width: 100%">
            <el-option v-for="p in pets" :key="p.id" :label="p.name + ' - ' + p.owner?.name" :value="p.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="笼位">
          <el-select v-model="form.kennel_id" filterable style="width: 100%">
            <el-option v-for="k in availableKennels" :key="k.id" :label="k.code + ' - ' + sizeText(k.size)" :value="k.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="入住时间">
          <el-date-picker v-model="form.check_in" type="datetime" value-format="YYYY-MM-DDTHH:mm:ss" style="width: 100%" />
        </el-form-item>
        <el-form-item label="预计退房">
          <el-date-picker v-model="form.check_out" type="datetime" value-format="YYYY-MM-DDTHH:mm:ss" style="width: 100%" />
        </el-form-item>
        <el-form-item label="日费"><el-input-number v-model="form.daily_fee" :min="0" :precision="2" style="width: 100%" /></el-form-item>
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
import { listBoardings, createBoarding, checkoutBoarding, deleteBoarding } from '../api/boarding.js'
import { listPets } from '../api/pet.js'
import { listKennels } from '../api/kennel.js'

const list = ref([])
const pets = ref([])
const kennels = ref([])
const filterStatus = ref('')
const dialogVisible = ref(false)
const form = ref({})

const filteredList = computed(() => {
  if (!filterStatus.value) return list.value
  return list.value.filter(b => b.status === filterStatus.value)
})

const availableKennels = computed(() => kennels.value.filter(k => k.status === 'available'))

function sizeText(s) {
  const map = { small: '小型', medium: '中型', large: '大型' }
  return map[s] || s
}
function fmtDate(d) {
  if (!d) return '-'
  return d.split('T').join(' ')
}

async function load() {
  list.value = await listBoardings()
  pets.value = await listPets()
  kennels.value = await listKennels()
}

function openDialog() {
  form.value = { check_in: new Date().toISOString().slice(0, 19), daily_fee: 0 }
  dialogVisible.value = true
}

async function submit() {
  await createBoarding(form.value)
  dialogVisible.value = false
  await load()
}

async function checkout(id) {
  await ElMessageBox.confirm('确认退房结算？', '提示', { type: 'warning' })
  await checkoutBoarding(id)
  await load()
}

async function remove(id) {
  await ElMessageBox.confirm('确认删除该寄养记录？', '提示', { type: 'warning' })
  await deleteBoarding(id)
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
</style>
