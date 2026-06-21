<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()">新增商品</el-button>
      <el-button style="margin-left: 12px;" @click="loadLowStock">库存预警</el-button>
    </div>
    <el-table :data="list" size="small" border>
      <el-table-column prop="name" label="商品" width="160" />
      <el-table-column prop="category" label="分类" width="120" />
      <el-table-column prop="price" label="价格" width="100" />
      <el-table-column prop="stock" label="库存" width="90">
        <template #default="{ row }">
          <span :style="row.stock <= 5 ? 'color: #f56c6c; font-weight: bold;' : ''">{{ row.stock }}</span>
        </template>
      </el-table-column>
      <el-table-column prop="unit" label="单位" width="80" />
      <el-table-column prop="is_active" label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'info'" size="small">{{ row.is_active ? '上架' : '下架' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="140">
        <template #default="{ row }">
          <el-button size="small" text @click="openDialog(row)">编辑</el-button>
          <el-button size="small" text type="danger" @click="remove(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑商品' : '新增商品'" width="480px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="商品"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="分类"><el-input v-model="form.category" /></el-form-item>
        <el-form-item label="价格"><el-input-number v-model="form.price" :min="0" :precision="2" style="width: 100%" /></el-form-item>
        <el-form-item label="库存"><el-input-number v-model="form.stock" :min="0" style="width: 100%" /></el-form-item>
        <el-form-item label="单位"><el-input v-model="form.unit" /></el-form-item>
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
import { listProducts, createProduct, updateProduct, deleteProduct } from '../api/product.js'

const list = ref([])
const dialogVisible = ref(false)
const form = ref({})

async function load() {
  list.value = await listProducts()
}

async function loadLowStock() {
  list.value = await listProducts({ low_stock: true })
}

function openDialog(row = null) {
  form.value = row ? { ...row } : { price: 0, stock: 0, is_active: true }
  dialogVisible.value = true
}

async function submit() {
  const data = { ...form.value }
  if (data.id) {
    await updateProduct(data.id, data)
  } else {
    await createProduct(data)
  }
  dialogVisible.value = false
  await load()
}

async function remove(id) {
  await ElMessageBox.confirm('确认删除该商品？', '提示', { type: 'warning' })
  await deleteProduct(id)
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
</style>
