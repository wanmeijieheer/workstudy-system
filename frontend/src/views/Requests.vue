<template>
  <div class="req-page">
    <div class="search-bar">
      <el-date-picker v-model="filterDate" type="date" value-format="YYYY-MM-DD" style="width:150px" :disabled="showAll" />
      <el-checkbox v-model="showAll">全部</el-checkbox>
      <el-input v-model="keyword" placeholder="搜索姓名 / 学号" clearable :prefix-icon="Search" style="width:200px" />
    </div>
    <el-tabs v-model="tab" class="req-tabs">
    <el-tab-pane label="补卡申请" name="makeup">
      <el-card v-if="isStudent" shadow="never" class="block">
        <div class="bar">
          <div>
            <div class="h">提交补卡</div>
            <div class="sub">缺卡须在 3 日内申请，经负责人确认后计为正常</div>
          </div>
        </div>
        <el-form inline>
          <el-form-item label="缺卡记录">
            <el-select v-model="mk.att_id" placeholder="选择缺卡班次" style="width:260px">
              <el-option v-for="a in abnormalAtt" :key="a.att_id"
                :label="`${a.shift_id} ${a.check_time || ''}`" :value="a.att_id" />
            </el-select>
          </el-form-item>
          <el-form-item label="原因">
            <el-input v-model="mk.reason" placeholder="漏打卡原因" style="width:220px" />
          </el-form-item>
          <el-button type="primary" @click="submitMakeup">提交补卡</el-button>
        </el-form>
      </el-card>

      <el-card shadow="never" class="block">
        <el-table :data="filteredMakeup" stripe>
          <el-table-column prop="student_no" label="学号" width="130" />
          <el-table-column prop="student_name" label="姓名" width="110" />
          <el-table-column prop="att_id" label="考勤记录" width="120" />
          <el-table-column prop="reason" label="原因" min-width="180" />
          <el-table-column prop="apply_time" label="申请时间" width="170" />
          <el-table-column prop="status" label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="row.status === '通过' ? 'success' : row.status === '驳回' ? 'danger' : 'warning'">{{ row.status }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column v-if="!isStudent" label="操作" width="160">
            <template #default="{ row }">
              <el-button link type="success" @click="auditMakeup(row, '通过')">通过</el-button>
              <el-button link type="danger" @click="auditMakeup(row, '驳回')">驳回</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </el-tab-pane>

    <el-tab-pane label="请假 / 调班 / 代班" name="leave">
      <el-card v-if="isStudent" shadow="never" class="block">
        <div class="bar">
          <div>
            <div class="h">提交申请</div>
            <div class="sub">调班须提前 24 小时；请假不计工时，代班计入代班人</div>
          </div>
        </div>
        <el-form inline>
          <el-form-item label="班次">
            <el-select v-model="lv.shift_id" placeholder="选择本人班次" style="width:220px">
              <el-option v-for="s in myShifts" :key="s.shift_id"
                :label="`${s.date} ${s.start_time}-${s.end_time}`" :value="s.shift_id" />
            </el-select>
          </el-form-item>
          <el-form-item label="类型">
            <el-select v-model="lv.category" style="width:100px">
              <el-option label="请假" value="请假" />
              <el-option label="调班" value="调班" />
              <el-option label="代班" value="代班" />
            </el-select>
          </el-form-item>
          <el-form-item v-if="lv.category === '代班'" label="代班人">
            <el-select v-model="lv.target_student_id" style="width:160px">
              <el-option v-for="t in candidates" :key="t.student_id" :label="`${t.student_name}（${t.student_no}）`" :value="t.student_id" />
            </el-select>
          </el-form-item>
          <el-form-item label="原因">
            <el-input v-model="lv.reason" style="width:200px" />
          </el-form-item>
          <el-button type="primary" @click="submitLeave">提交申请</el-button>
        </el-form>
      </el-card>

      <el-card shadow="never" class="block">
        <el-table :data="filteredLeave" stripe>
          <el-table-column prop="student_no" label="学号" width="130" />
          <el-table-column prop="student_name" label="姓名" width="110" />
          <el-table-column prop="shift_id" label="班次" width="110" />
          <el-table-column prop="category" label="类型" width="90">
            <template #default="{ row }">
              <el-tag :type="row.category === '代班' ? 'primary' : row.category === '请假' ? 'danger' : 'warning'">{{ row.category }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="代班人" width="170">
            <template #default="{ row }">{{ row.target_name }}<span v-if="row.target_no" class="t-no">（{{ row.target_no }}）</span></template>
          </el-table-column>
          <el-table-column prop="reason" label="原因" min-width="160" />
          <el-table-column prop="apply_time" label="申请时间" width="170" />
          <el-table-column prop="status" label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="row.status === '通过' ? 'success' : row.status === '驳回' ? 'danger' : 'warning'">{{ row.status }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column v-if="!isStudent" label="操作" width="160">
            <template #default="{ row }">
              <el-button link type="success" @click="auditLeave(row, '通过')">通过</el-button>
              <el-button link type="danger" @click="auditLeave(row, '驳回')">驳回</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </el-tab-pane>
  </el-tabs>
  </div>
</template>

<script setup>
import { onMounted, ref, reactive, computed } from 'vue'
import api from '../api'
import { ElMessage } from 'element-plus'
import { Search } from '@element-plus/icons-vue'

const user = JSON.parse(localStorage.getItem('user') || 'null')
const isStudent = computed(() => user.role === 'student')
const tab = ref('makeup')
const keyword = ref('')
const filterDate = ref(toISODate(new Date()))
const showAll = ref(false)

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

const makeupRows = ref([])
const leaveRows = ref([])
const abnormalAtt = ref([])
const myShifts = ref([])
const candidates = ref([])

const filteredMakeup = computed(() => {
  const kw = keyword.value.trim()
  return makeupRows.value.filter(r => dayMatch(r, 'apply_time') &&
    (!kw || (r.student_name || '').includes(kw) || (r.student_no || '').includes(kw)))
})
const filteredLeave = computed(() => {
  const kw = keyword.value.trim()
  return leaveRows.value.filter(r => dayMatch(r, 'apply_time') &&
    (!kw || (r.student_name || '').includes(kw) || (r.student_no || '').includes(kw)))
})

const mk = reactive({ att_id: '', reason: '' })
const lv = reactive({ shift_id: '', category: '请假', reason: '', target_student_id: '' })

async function load() {
  makeupRows.value = await api.get('/makeup-requests')
  leaveRows.value = await api.get('/leave-requests')
  if (isStudent.value) {
    const att = await api.get('/attendance', { params: { student_id: user.ref_no } })
    abnormalAtt.value = att.filter(a => a.abnormal_type === '缺卡')
    myShifts.value = await api.get('/shifts')
    candidates.value = await api.get('/recruits')
  }
}

async function submitMakeup() {
  if (!mk.att_id) return ElMessage.warning('请选择缺卡记录')
  await api.post('/makeup-requests', { att_id: mk.att_id, reason: mk.reason })
  ElMessage.success('补卡申请已提交')
  mk.att_id = ''; mk.reason = ''
  load()
}
async function auditMakeup(row, status) {
  await api.put(`/makeup-requests/${row.req_id}/audit`, { status })
  ElMessage.success('已处理')
  load()
}
async function submitLeave() {
  if (!lv.shift_id) return ElMessage.warning('请选择班次')
  await api.post('/leave-requests', { ...lv })
  ElMessage.success('申请已提交')
  lv.shift_id = ''; lv.reason = ''; lv.target_student_id = ''
  load()
}
async function auditLeave(row, status) {
  await api.put(`/leave-requests/${row.req_id}/audit`, { status })
  ElMessage.success('已处理')
  load()
}
onMounted(load)
</script>

<style scoped>
.block { margin-bottom: 16px; }
.bar { margin-bottom: 14px; }
.search-bar { margin-bottom: 12px; }
.h { font-weight: 600; color: #2b4a73; font-size: 16px; }
.sub { color: #90a4bf; font-size: 12px; margin-top: 4px; }
.t-no { color: #7d93b5; font-size: 11px; }
</style>
