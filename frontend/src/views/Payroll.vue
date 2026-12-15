<template>
  <el-card shadow="never" class="block">
    <div class="bar">
      <div>
        <div class="h">{{ isStudent ? '我的薪酬明细' : '薪酬单' }}</div>
        <div class="sub">{{ isStudent ? '本人已审核工时对应的应发薪酬' : '按月核算工时薪酬，复核锁定后由财务发放' }}</div>
      </div>
      <div class="ops">
        <el-input v-model="keyword" placeholder="搜索姓名 / 学号" clearable :prefix-icon="Search" style="width:180px" />
        <el-date-picker v-if="!isStudent" v-model="month" type="month" value-format="YYYY-MM" style="width:150px" />
        <el-button v-if="!isStudent" @click="exportCsv">导出清单</el-button>
        <el-button v-if="isAdmin" type="primary" @click="runPayroll">生成月度核算</el-button>
      </div>
    </div>
    <el-table :data="filteredSheets" stripe>
      <el-table-column prop="student_no" label="学号" width="130" />
      <el-table-column prop="student_name" label="姓名" width="110" />
      <el-table-column prop="post_name" label="岗位" width="170" />
      <el-table-column prop="month" label="月份" width="100" />
      <el-table-column prop="valid_hours" label="有效工时" width="100" />
      <el-table-column prop="wage" label="时薪" width="90" />
      <el-table-column prop="amount" label="应发金额(元)" width="120" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.status === '已锁定' ? 'success' : row.status === '待复核' ? 'warning' : 'info'">{{ row.status }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column v-if="!isStudent" label="操作" width="170">
        <template #default="{ row }">
          <el-button v-if="isAdmin" link type="primary" @click="lock(row)">复核锁定</el-button>
          <el-button v-if="isFinance" link type="success" :disabled="row.status !== '已锁定'" @click="openPay(row)">发放</el-button>
        </template>
      </el-table-column>
    </el-table>
  </el-card>

  <el-card v-if="!isStudent" shadow="never" class="block">
    <div class="bar">
      <div>
        <div class="h">发放记录</div>
        <div class="sub">已锁定薪酬单的实际发放流水</div>
      </div>
      <div class="ops">
        <el-date-picker v-model="filterDate" type="date" value-format="YYYY-MM-DD" style="width:150px" :disabled="showAll" />
        <el-checkbox v-model="showAll">全部</el-checkbox>
      </div>
    </div>
    <el-table :data="filteredPays" stripe>
      <el-table-column prop="pay_id" label="编号" width="110" />
      <el-table-column prop="sheet_id" label="薪酬单" width="110" />
      <el-table-column prop="pay_method" label="发放方式" width="120" />
      <el-table-column prop="pay_date" label="发放日期" width="120" />
      <el-table-column prop="amount" label="金额(元)" width="110" />
      <el-table-column prop="operator" label="经办人" width="110" />
    </el-table>
  </el-card>

  <el-dialog v-model="payDialog" title="发放薪酬" width="400px">
    <el-form label-width="100px">
      <el-form-item label="发放方式">
        <el-select v-model="payForm.pay_method" style="width:100%">
          <el-option label="银行代发" value="银行代发" />
          <el-option label="现金" value="现金" />
        </el-select>
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="payDialog = false">取消</el-button>
      <el-button type="primary" @click="confirmPay">确认发放</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { onMounted, reactive, ref, computed } from 'vue'
import api from '../api'
import { ElMessage } from 'element-plus'
import { Search } from '@element-plus/icons-vue'

const user = JSON.parse(localStorage.getItem('user') || 'null')
const isAdmin = computed(() => user.role === 'center_admin')
const isFinance = computed(() => user.role === 'finance')
const isStudent = computed(() => user.role === 'student')
const sheets = ref([])
const pays = ref([])
const month = ref(new Date().toISOString().slice(0, 7))
const keyword = ref('')
const filterDate = ref(toISODate(new Date()))
const showAll = ref(false)
const payDialog = ref(false)
const payForm = reactive({ sheet_id: '', pay_method: '银行代发' })

function toISODate(d) {
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const dd = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${dd}`
}
function dayMatch(row, field) {
  if (showAll.value) return true
  return (row[field] || '').slice(0, 10) === filterDate.value
}

const filteredSheets = computed(() => {
  const kw = keyword.value.trim()
  return kw ? sheets.value.filter(s => (s.student_name || '').includes(kw) || (s.student_no || '').includes(kw)) : sheets.value
})
const filteredPays = computed(() => pays.value.filter(p => dayMatch(p, 'pay_date')))

async function load() {
  const params = isStudent.value ? {} : { month: month.value }
  sheets.value = await api.get('/payroll', { params })
  if (!isStudent.value) pays.value = await api.get('/payments')
}
async function runPayroll() {
  await api.post('/payroll/run', { month: month.value })
  ElMessage.success('核算完成')
  load()
}
async function lock(row) {
  await api.put(`/payroll/${row.sheet_id}/review`, { status: '已锁定' })
  load()
}
function openPay(row) {
  payForm.sheet_id = row.sheet_id
  payDialog.value = true
}
async function confirmPay() {
  await api.post(`/payments/${payForm.sheet_id}/pay`, { pay_method: payForm.pay_method, operator: user.login_name })
  ElMessage.success('已发放')
  payDialog.value = false
  load()
}
function exportCsv() {
  const head = ['学号', '姓名', '岗位', '月份', '有效工时', '时薪', '应发金额', '状态']
  const rows = sheets.value.map(s => [s.student_no || '', s.student_name, s.post_name, s.month, s.valid_hours, s.wage, s.amount, s.status])
  const csv = [head, ...rows].map(r => r.join(',')).join('\n')
  const blob = new Blob(['\ufeff' + csv], { type: 'text/csv;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `薪酬清单_${month.value}.csv`
  a.click()
  URL.revokeObjectURL(url)
}
onMounted(load)
</script>

<style scoped>
.block { margin-bottom: 16px; }
.bar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; }
.ops { display: flex; gap: 10px; align-items: center; }
.h { font-weight: 600; color: #2b4a73; font-size: 16px; }
.sub { color: #90a4bf; font-size: 12px; margin-top: 4px; }
</style>
