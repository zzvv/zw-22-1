<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()">新建订单</el-button>
      <el-select v-model="filterStatus" placeholder="状态" clearable style="width: 120px; margin-left: 12px;">
        <el-option label="未支付" value="unpaid" />
        <el-option label="已支付" value="paid" />
      </el-select>
    </div>
    <el-table :data="filteredList" size="small" border>
      <el-table-column prop="customer.name" label="客户" width="120" />
      <el-table-column prop="total_amount" label="总金额" width="100" />
      <el-table-column prop="paid_amount" label="已支付" width="100" />
      <el-table-column prop="status" label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="row.status === 'paid' ? 'success' : 'warning'" size="small">{{ row.status === 'paid' ? '已支付' : '未支付' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="时间" width="160">
        <template #default="{ row }">{{ fmtDate(row.created_at) }}</template>
      </el-table-column>
      <el-table-column prop="remark" label="备注" />
      <el-table-column label="操作" width="180">
        <template #default="{ row }">
          <el-button size="small" text v-if="row.status === 'unpaid'" @click="pay(row.id)">收款</el-button>
          <el-button size="small" text @click="viewItems(row)">明细</el-button>
          <el-button size="small" text type="danger" @click="remove(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" title="新建销售订单" width="600px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="客户">
          <el-select v-model="form.customer_id" filterable style="width: 100%">
            <el-option v-for="c in customers" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="商品">
          <div v-for="(item, idx) in form.items" :key="idx" class="item-row">
            <el-select v-model="item.product_id" filterable placeholder="选择商品" style="width: 200px;">
              <el-option v-for="p in products" :key="p.id" :label="p.name" :value="p.id" />
            </el-select>
            <el-input-number v-model="item.quantity" :min="1" style="width: 100px; margin-left: 8px;" />
            <el-input-number v-model="item.unit_price" :min="0" :precision="2" style="width: 120px; margin-left: 8px;" />
            <el-button type="danger" text style="margin-left: 8px;" @click="removeItem(idx)">删除</el-button>
          </div>
          <el-button type="primary" text @click="addItem">+ 添加商品</el-button>
        </el-form-item>
        <el-form-item label="已支付"><el-input-number v-model="form.paid_amount" :min="0" :precision="2" style="width: 100%" /></el-form-item>
        <el-form-item label="备注"><el-input v-model="form.remark" type="textarea" :rows="2" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submit">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="itemsVisible" title="订单明细" width="480px">
      <el-table :data="selectedItems" size="small" border>
        <el-table-column prop="product.name" label="商品" />
        <el-table-column prop="quantity" label="数量" width="90" />
        <el-table-column prop="unit_price" label="单价" width="100" />
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { listSaleOrders, createSaleOrder, paySaleOrder, deleteSaleOrder } from '../api/saleOrder.js'
import { listCustomers } from '../api/customer.js'
import { listProducts } from '../api/product.js'

const list = ref([])
const customers = ref([])
const products = ref([])
const filterStatus = ref('')
const dialogVisible = ref(false)
const itemsVisible = ref(false)
const selectedItems = ref([])
const form = ref({ items: [] })

const filteredList = computed(() => {
  if (!filterStatus.value) return list.value
  return list.value.filter(o => o.status === filterStatus.value)
})

function fmtDate(d) {
  if (!d) return '-'
  return d.split('T').join(' ')
}

async function load() {
  list.value = await listSaleOrders()
  customers.value = await listCustomers()
  products.value = await listProducts()
}

function openDialog() {
  form.value = { items: [], paid_amount: 0 }
  dialogVisible.value = true
}

function addItem() {
  form.value.items.push({ product_id: '', quantity: 1, unit_price: 0 })
}

function removeItem(idx) {
  form.value.items.splice(idx, 1)
}

async function submit() {
  await createSaleOrder(form.value)
  dialogVisible.value = false
  await load()
}

async function pay(id) {
  await ElMessageBox.confirm('确认收款？', '提示', { type: 'warning' })
  await paySaleOrder(id)
  await load()
}

function viewItems(row) {
  selectedItems.value = row.items || []
  itemsVisible.value = true
}

async function remove(id) {
  await ElMessageBox.confirm('确认删除该订单？', '提示', { type: 'warning' })
  await deleteSaleOrder(id)
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
.item-row { display: flex; align-items: center; margin-bottom: 8px; }
</style>
