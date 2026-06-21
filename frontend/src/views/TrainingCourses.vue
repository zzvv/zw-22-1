<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()">新增课程</el-button>
      <el-select v-model="filterCategory" placeholder="分类" clearable style="width: 140px; margin-left: 12px;">
        <el-option label="服从" value="obedience" />
        <el-option label="排便" value="toilet" />
        <el-option label="社交" value="social" />
      </el-select>
    </div>
    <el-table :data="filteredList" size="small" border>
      <el-table-column prop="name" label="课程名称" width="160" />
      <el-table-column prop="category" label="分类" width="100">
        <template #default="{ row }">{{ categoryText(row.category) }}</template>
      </el-table-column>
      <el-table-column prop="duration_minutes" label="单次时长" width="100" />
      <el-table-column prop="session_count" label="课时数" width="90" />
      <el-table-column prop="price" label="价格" width="110" />
      <el-table-column prop="description" label="说明" />
      <el-table-column label="操作" width="140">
        <template #default="{ row }">
          <el-button size="small" text @click="openDialog(row)">编辑</el-button>
          <el-button size="small" text type="danger" @click="remove(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑课程' : '新增课程'" width="520px">
      <el-form :model="form" label-width="90px">
        <el-form-item label="课程名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="分类">
          <el-select v-model="form.category" style="width: 100%">
            <el-option label="服从" value="obedience" />
            <el-option label="排便" value="toilet" />
            <el-option label="社交" value="social" />
          </el-select>
        </el-form-item>
        <el-form-item label="单次时长"><el-input-number v-model="form.duration_minutes" :min="1" style="width: 100%" /></el-form-item>
        <el-form-item label="课时数"><el-input-number v-model="form.session_count" :min="1" style="width: 100%" /></el-form-item>
        <el-form-item label="价格"><el-input-number v-model="form.price" :min="0" :precision="2" style="width: 100%" /></el-form-item>
        <el-form-item label="说明"><el-input v-model="form.description" type="textarea" :rows="3" /></el-form-item>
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
import { listTrainingCourses, createTrainingCourse, updateTrainingCourse, deleteTrainingCourse } from '../api/trainingCourse.js'

const list = ref([])
const filterCategory = ref('')
const dialogVisible = ref(false)
const form = ref({})

const filteredList = computed(() => {
  if (!filterCategory.value) return list.value
  return list.value.filter(c => c.category === filterCategory.value)
})

function categoryText(c) {
  const map = { obedience: '服从', toilet: '排便', social: '社交' }
  return map[c] || c
}

async function load() {
  list.value = await listTrainingCourses()
}

function openDialog(row = null) {
  form.value = row ? { ...row } : { duration_minutes: 45, session_count: 1, price: 0 }
  dialogVisible.value = true
}

async function submit() {
  const data = { ...form.value }
  if (data.id) {
    await updateTrainingCourse(data.id, data)
  } else {
    await createTrainingCourse(data)
  }
  dialogVisible.value = false
  await load()
}

async function remove(id) {
  await ElMessageBox.confirm('确认删除该课程？', '提示', { type: 'warning' })
  await deleteTrainingCourse(id)
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
</style>
