<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()">新建订单</el-button>
      <el-select v-model="filterStatus" placeholder="状态" clearable style="width: 120px; margin-left: 12px;">
        <el-option label="进行中" value="active" />
        <el-option label="已完成" value="completed" />
      </el-select>
    </div>
    <el-table :data="filteredList" size="small" border>
      <el-table-column prop="pet.name" label="宠物" width="100" />
      <el-table-column prop="course.name" label="课程" width="140" />
      <el-table-column prop="trainer.name" label="教练" width="100" />
      <el-table-column prop="total_sessions" label="总课时" width="90" />
      <el-table-column prop="used_sessions" label="已用课时" width="90" />
      <el-table-column prop="amount" label="金额" width="100" />
      <el-table-column prop="status" label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="row.status === 'active' ? 'primary' : 'success'" size="small">{{ row.status === 'active' ? '进行中' : '已完成' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="140">
        <template #default="{ row }">
          <el-button size="small" text @click="openDialog(row)">编辑</el-button>
          <el-button size="small" text type="danger" @click="remove(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑订单' : '新建订单'" width="520px">
      <el-form :model="form" label-width="90px">
        <el-form-item label="宠物">
          <el-select v-model="form.pet_id" filterable style="width: 100%">
            <el-option v-for="p in pets" :key="p.id" :label="p.name + ' - ' + p.owner?.name" :value="p.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="课程">
          <el-select v-model="form.course_id" filterable style="width: 100%" @change="onCourseChange">
            <el-option v-for="c in courses" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="教练">
          <el-select v-model="form.trainer_id" filterable style="width: 100%">
            <el-option v-for="s in trainers" :key="s.id" :label="s.name" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="课时数"><el-input-number v-model="form.total_sessions" :min="1" style="width: 100%" /></el-form-item>
        <el-form-item label="金额"><el-input-number v-model="form.amount" :min="0" :precision="2" style="width: 100%" /></el-form-item>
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
import { listTrainingOrders, createTrainingOrder, updateTrainingOrder, deleteTrainingOrder } from '../api/trainingOrder.js'
import { listPets } from '../api/pet.js'
import { listTrainingCourses } from '../api/trainingCourse.js'
import { listStaff } from '../api/staff.js'

const list = ref([])
const pets = ref([])
const courses = ref([])
const staff = ref([])
const filterStatus = ref('')
const dialogVisible = ref(false)
const form = ref({})

const trainers = computed(() => staff.value.filter(s => s.role === 'trainer'))
const filteredList = computed(() => {
  if (!filterStatus.value) return list.value
  return list.value.filter(o => o.status === filterStatus.value)
})

function onCourseChange(cid) {
  const c = courses.value.find(x => x.id === cid)
  if (c) {
    form.value.total_sessions = c.session_count
    form.value.amount = c.price
  }
}

async function load() {
  list.value = await listTrainingOrders()
  pets.value = await listPets()
  courses.value = await listTrainingCourses()
  staff.value = await listStaff()
}

function openDialog(row = null) {
  form.value = row ? { ...row } : { total_sessions: 1, amount: 0 }
  dialogVisible.value = true
}

async function submit() {
  const data = { ...form.value }
  if (data.id) {
    await updateTrainingOrder(data.id, data)
  } else {
    await createTrainingOrder(data)
  }
  dialogVisible.value = false
  await load()
}

async function remove(id) {
  await ElMessageBox.confirm('确认删除该订单？', '提示', { type: 'warning' })
  await deleteTrainingOrder(id)
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
</style>
