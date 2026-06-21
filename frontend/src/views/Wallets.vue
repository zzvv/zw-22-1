<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openCreateWalletDialog">开立钱包</el-button>
      <el-select v-model="filterFrozen" placeholder="冻结状态" clearable style="width: 140px; margin-left: 12px;" @change="loadWallets">
        <el-option label="正常" :value="false" />
        <el-option label="已冻结" :value="true" />
      </el-select>
    </div>

    <el-table :data="wallets" size="small" border>
      <el-table-column label="客户" width="140">
        <template #default="{ row }">{{ row.customer?.name || '-' }}</template>
      </el-table-column>
      <el-table-column label="客户电话" width="130">
        <template #default="{ row }">{{ row.customer?.phone || '-' }}</template>
      </el-table-column>
      <el-table-column prop="balance" label="余额(元)" width="120">
        <template #default="{ row }">
          <span style="color: #f56c6c; font-weight: bold;">¥{{ Number(row.balance).toFixed(2) }}</span>
        </template>
      </el-table-column>
      <el-table-column prop="is_frozen" label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="row.is_frozen ? 'danger' : 'success'" size="small">
            {{ row.is_frozen ? '已冻结' : '正常' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="开户时间" width="170" />
      <el-table-column prop="updated_at" label="更新时间" width="170" />
      <el-table-column label="操作" width="340">
        <template #default="{ row }">
          <el-button size="small" text type="primary" @click="openRechargeDialog(row)">充值</el-button>
          <el-button size="small" text type="warning" @click="openDeductDialog(row)">扣款</el-button>
          <el-button size="small" text @click="openFreezeDialog(row)">
            {{ row.is_frozen ? '解冻' : '冻结' }}
          </el-button>
          <el-button size="small" text type="info" @click="viewTransactions(row)">流水</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="createWalletVisible" title="开立钱包账户" width="480px">
      <el-form :model="walletForm" label-width="90px">
        <el-form-item label="选择客户">
          <el-select v-model="walletForm.customer_id" filterable placeholder="选择客户" style="width: 100%;">
            <el-option v-for="c in customers" :key="c.id" :label="`${c.name} (${c.phone || '无电话'})`" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="初始余额">
          <el-input-number v-model="walletForm.initial_balance" :min="0" :precision="2" :step="100" style="width: 100%;" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createWalletVisible = false">取消</el-button>
        <el-button type="primary" @click="submitCreateWallet">确认开立</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="rechargeVisible" title="会员充值" width="460px">
      <div class="wallet-info">
        <div>客户：<b>{{ currentWallet?.customer?.name }}</b></div>
        <div>当前余额：<b style="color: #f56c6c;">¥{{ Number(currentWallet?.balance || 0).toFixed(2) }}</b></div>
      </div>
      <el-form :model="rechargeForm" label-width="80px" style="margin-top: 16px;">
        <el-form-item label="充值金额">
          <el-input-number v-model="rechargeForm.amount" :min="0.01" :precision="2" :step="100" style="width: 100%;" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="rechargeForm.remark" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="rechargeVisible = false">取消</el-button>
        <el-button type="primary" @click="submitRecharge">确认充值</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="deductVisible" title="钱包扣款" width="520px">
      <div class="wallet-info">
        <div>客户：<b>{{ currentWallet?.customer?.name }}</b></div>
        <div>当前余额：<b style="color: #f56c6c;">¥{{ Number(currentWallet?.balance || 0).toFixed(2) }}</b></div>
      </div>
      <el-form :model="deductForm" label-width="80px" style="margin-top: 16px;">
        <el-form-item label="选择订单">
          <el-select v-model="deductForm.order_id" filterable placeholder="选择待支付订单" style="width: 100%;" @change="onOrderChange">
            <el-option v-for="o in unpaidOrders" :key="o.id" :label="`订单#${o.id} - ¥${Number(o.total_amount).toFixed(2)} (未付:¥${Number(o.total_amount - o.paid_amount).toFixed(2)})`" :value="o.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="扣款金额">
          <el-input-number v-model="deductForm.amount" :min="0.01" :precision="2" :step="10" :disabled="!deductForm.order_id" style="width: 100%;" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="deductForm.remark" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="deductVisible = false">取消</el-button>
        <el-button type="primary" @click="submitDeduct">确认扣款</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="freezeVisible" :title="currentWallet?.is_frozen ? '解冻钱包' : '冻结钱包'" width="420px">
      <el-form :model="freezeForm" label-width="80px">
        <el-form-item label="备注">
          <el-input v-model="freezeForm.remark" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="freezeVisible = false">取消</el-button>
        <el-button type="primary" @click="submitFreeze">确认{{ currentWallet?.is_frozen ? '解冻' : '冻结' }}</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="txVisible" title="钱包流水" width="900px" top="5vh">
      <div class="toolbar">
        <el-select v-model="txFilter.type" placeholder="交易类型" clearable style="width: 130px;" @change="loadTransactions">
          <el-option label="充值" value="recharge" />
          <el-option label="扣款" value="deduct" />
          <el-option label="冲正" value="reverse" />
        </el-select>
        <el-select v-model="txFilter.is_reversed" placeholder="冲正状态" clearable style="width: 130px; margin-left: 12px;" @change="loadTransactions">
          <el-option label="正常" :value="false" />
          <el-option label="已冲正" :value="true" />
        </el-select>
      </div>
      <el-table :data="transactions" size="small" border max-height="460">
        <el-table-column prop="id" label="流水号" width="80" />
        <el-table-column prop="type" label="类型" width="80">
          <template #default="{ row }">
            <el-tag v-if="row.type === 'recharge'" type="success" size="small">充值</el-tag>
            <el-tag v-else-if="row.type === 'deduct'" type="warning" size="small">扣款</el-tag>
            <el-tag v-else type="info" size="small">冲正</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="金额(元)" width="120">
          <template #default="{ row }">
            <span :style="{ color: row.direction === 'in' ? '#67c23a' : '#f56c6c' }">
              {{ row.direction === 'in' ? '+' : '-' }}¥{{ Number(row.amount).toFixed(2) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="余额(元)" width="110">
          <template #default="{ row }">¥{{ Number(row.balance_after).toFixed(2) }}</template>
        </el-table-column>
        <el-table-column prop="related_order_id" label="关联订单" width="100">
          <template #default="{ row }">{{ row.related_order_id ? `#${row.related_order_id}` : '-' }}</template>
        </el-table-column>
        <el-table-column prop="related_transaction_id" label="关联流水" width="90">
          <template #default="{ row }">{{ row.related_transaction_id ? `#${row.related_transaction_id}` : '-' }}</template>
        </el-table-column>
        <el-table-column prop="is_reversed" label="状态" width="80">
          <template #default="{ row }">
            <el-tag v-if="row.is_reversed" type="danger" size="small">已冲正</el-tag>
            <el-tag v-else type="success" size="small">正常</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="备注" show-overflow-tooltip />
        <el-table-column prop="created_at" label="时间" width="160" />
        <el-table-column label="操作" width="80" fixed="right">
          <template #default="{ row }">
            <el-button
              size="small" text type="danger"
              :disabled="row.is_reversed || row.type === 'reverse'"
              @click="openReverseDialog(row)"
            >冲正</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>

    <el-dialog v-model="reverseVisible" title="确认冲正流水" width="440px">
      <div style="margin-bottom: 12px;">
        <p>流水号：<b>#{{ currentTx?.id }}</b></p>
        <p>类型：<b>{{ currentTx?.type === 'recharge' ? '充值' : currentTx?.type === 'deduct' ? '扣款' : '冲正' }}</b></p>
        <p>金额：<b style="color: #f56c6c;">¥{{ Number(currentTx?.amount || 0).toFixed(2) }}</b></p>
        <p style="color: #e6a23c;">⚠️ 冲正后将生成反向流水，余额将相应调整。历史流水不可删除。</p>
      </div>
      <el-form :model="reverseForm" label-width="80px">
        <el-form-item label="冲正原因">
          <el-input v-model="reverseForm.remark" type="textarea" :rows="2" placeholder="请输入冲正原因" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="reverseVisible = false">取消</el-button>
        <el-button type="danger" @click="submitReverse">确认冲正</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { listCustomers } from '../api/customer.js'
import { listSaleOrders } from '../api/saleOrder.js'
import {
  listWallets, createWallet, rechargeWallet, deductWallet,
  freezeWallet, reverseTransaction, listTransactions
} from '../api/wallet.js'

const wallets = ref([])
const customers = ref([])
const unpaidOrders = ref([])
const transactions = ref([])
const filterFrozen = ref(null)

const createWalletVisible = ref(false)
const rechargeVisible = ref(false)
const deductVisible = ref(false)
const freezeVisible = ref(false)
const txVisible = ref(false)
const reverseVisible = ref(false)

const currentWallet = ref(null)
const currentTx = ref(null)

const walletForm = ref({ customer_id: null, initial_balance: 0 })
const rechargeForm = ref({ amount: 0, remark: '' })
const deductForm = ref({ order_id: null, amount: null, remark: '' })
const freezeForm = ref({ remark: '' })
const reverseForm = ref({ remark: '' })
const txFilter = ref({ type: '', is_reversed: null })

async function loadWallets() {
  const params = {}
  if (filterFrozen.value !== null) params.is_frozen = filterFrozen.value
  wallets.value = await listWallets(params)
}

async function loadCustomers() {
  customers.value = await listCustomers({})
}

async function loadUnpaidOrders() {
  const all = await listSaleOrders({})
  unpaidOrders.value = all.filter(o => Number(o.total_amount) > Number(o.paid_amount))
}

async function loadTransactions() {
  if (!currentWallet.value) return
  const params = { customer_id: currentWallet.value.customer_id }
  if (txFilter.value.type) params.type = txFilter.value.type
  if (txFilter.value.is_reversed !== null && txFilter.value.is_reversed !== '') {
    params.is_reversed = txFilter.value.is_reversed
  }
  transactions.value = await listTransactions(params)
}

function openCreateWalletDialog() {
  walletForm.value = { customer_id: null, initial_balance: 0 }
  createWalletVisible.value = true
}

async function submitCreateWallet() {
  if (!walletForm.value.customer_id) {
    ElMessage.warning('请选择客户')
    return
  }
  await createWallet(walletForm.value)
  createWalletVisible.value = false
  ElMessage.success('钱包账户开立成功')
  await loadWallets()
}

function openRechargeDialog(row) {
  currentWallet.value = row
  rechargeForm.value = { amount: 0, remark: '' }
  rechargeVisible.value = true
}

async function submitRecharge() {
  if (!rechargeForm.value.amount || rechargeForm.value.amount <= 0) {
    ElMessage.warning('请输入充值金额')
    return
  }
  await rechargeWallet(currentWallet.value.customer_id, rechargeForm.value)
  rechargeVisible.value = false
  ElMessage.success('充值成功')
  await loadWallets()
}

function openDeductDialog(row) {
  currentWallet.value = row
  deductForm.value = { order_id: null, amount: null, remark: '' }
  loadUnpaidOrders()
  deductVisible.value = true
}

function onOrderChange(orderId) {
  const order = unpaidOrders.value.find(o => o.id === orderId)
  if (order) {
    deductForm.value.amount = Number(Number(order.total_amount) - Number(order.paid_amount)).toFixed(2) * 1
  }
}

async function submitDeduct() {
  if (!deductForm.value.order_id) {
    ElMessage.warning('请选择订单')
    return
  }
  await deductWallet(deductForm.value)
  deductVisible.value = false
  ElMessage.success('扣款成功')
  await loadWallets()
}

function openFreezeDialog(row) {
  currentWallet.value = row
  freezeForm.value = { remark: '' }
  freezeVisible.value = true
}

async function submitFreeze() {
  await freezeWallet(currentWallet.value.customer_id, {
    is_frozen: !currentWallet.value.is_frozen,
    remark: freezeForm.value.remark
  })
  freezeVisible.value = false
  ElMessage.success(currentWallet.value.is_frozen ? '已解冻' : '已冻结')
  await loadWallets()
}

function viewTransactions(row) {
  currentWallet.value = row
  txFilter.value = { type: '', is_reversed: null }
  loadTransactions()
  txVisible.value = true
}

function openReverseDialog(row) {
  currentTx.value = row
  reverseForm.value = { remark: '' }
  reverseVisible.value = true
}

async function submitReverse() {
  await reverseTransaction({
    transaction_id: currentTx.value.id,
    remark: reverseForm.value.remark
  })
  reverseVisible.value = false
  ElMessage.success('冲正成功')
  await loadWallets()
  await loadTransactions()
}

onMounted(async () => {
  await Promise.all([loadWallets(), loadCustomers()])
})
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
.wallet-info { padding: 12px; background: #f5f7fa; border-radius: 4px; line-height: 1.8; }
</style>
