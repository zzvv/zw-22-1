<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()">新增宠物</el-button>
      <el-select v-model="filterOwner" placeholder="主人筛选" clearable filterable style="width: 160px; margin-left: 12px;">
        <el-option v-for="c in customers" :key="c.id" :label="c.name" :value="c.id" />
      </el-select>
      <el-input v-model="search" placeholder="搜索名字/品种" clearable style="width: 200px; margin-left: 12px;" @keyup.enter="load" />
    </div>
    <el-table :data="filteredList" size="small" border>
      <el-table-column prop="name" label="名字" width="100" />
      <el-table-column prop="owner.name" label="主人" width="100" />
      <el-table-column prop="breed" label="品种" width="100" />
      <el-table-column prop="species" label="种类" width="80">
        <template #default="{ row }">{{ speciesText(row.species) }}</template>
      </el-table-column>
      <el-table-column prop="gender" label="性别" width="80" />
      <el-table-column prop="birthday" label="生日" width="110">
        <template #default="{ row }">{{ fmtDate(row.birthday) }}</template>
      </el-table-column>
      <el-table-column prop="weight" label="体重(kg)" width="90" />
      <el-table-column prop="color" label="毛色" width="90" />
      <el-table-column prop="medical_note" label="医疗备注" />
      <el-table-column label="操作" width="140">
        <template #default="{ row }">
          <el-button size="small" text @click="openDialog(row)">编辑</el-button>
          <el-button size="small" text type="danger" @click="remove(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑宠物' : '新增宠物'" width="560px">
      <el-form :model="form" label-width="90px">
        <el-form-item label="主人">
          <el-select v-model="form.owner_id" filterable style="width: 100%">
            <el-option v-for="c in customers" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="名字"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="品种"><el-input v-model="form.breed" /></el-form-item>
        <el-form-item label="种类">
          <el-select v-model="form.species" style="width: 100%">
            <el-option label="狗" value="dog" />
            <el-option label="猫" value="cat" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="性别">
          <el-select v-model="form.gender" style="width: 100%">
            <el-option label="公" value="male" />
            <el-option label="母" value="female" />
          </el-select>
        </el-form-item>
        <el-form-item label="生日">
          <el-date-picker v-model="form.birthday" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="体重"><el-input-number v-model="form.weight" :min="0" :precision="2" style="width: 100%" /></el-form-item>
        <el-form-item label="毛色"><el-input v-model="form.color" /></el-form-item>
        <el-form-item label="性格"><el-input v-model="form.character_note" type="textarea" :rows="2" /></el-form-item>
        <el-form-item label="饮食禁忌"><el-input v-model="form.diet_note" type="textarea" :rows="2" /></el-form-item>
        <el-form-item label="医疗备注"><el-input v-model="form.medical_note" type="textarea" :rows="2" /></el-form-item>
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
import { listPets, createPet, updatePet, deletePet } from '../api/pet.js'
import { listCustomers } from '../api/customer.js'

const list = ref([])
const customers = ref([])
const search = ref('')
const filterOwner = ref('')
const dialogVisible = ref(false)
const form = ref({})

const filteredList = computed(() => {
  let res = list.value
  if (filterOwner.value) res = res.filter(p => p.owner_id === filterOwner.value)
  if (search.value) {
    const q = search.value.toLowerCase()
    res = res.filter(p => (p.name || '').toLowerCase().includes(q) || (p.breed || '').toLowerCase().includes(q))
  }
  return res
})

function speciesText(s) {
  const map = { dog: '狗', cat: '猫', other: '其他' }
  return map[s] || s
}
function fmtDate(d) {
  if (!d) return '-'
  return d.split('T')[0]
}

async function load() {
  list.value = await listPets()
  customers.value = await listCustomers()
}

function openDialog(row = null) {
  form.value = row ? { ...row } : { species: 'dog' }
  dialogVisible.value = true
}

async function submit() {
  const data = { ...form.value }
  if (data.id) {
    await updatePet(data.id, data)
  } else {
    await createPet(data)
  }
  dialogVisible.value = false
  await load()
}

async function remove(id) {
  await ElMessageBox.confirm('确认删除该宠物？', '提示', { type: 'warning' })
  await deletePet(id)
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
</style>
