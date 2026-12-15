<template>
  <div>
    <el-card v-if="isStudent" shadow="never" class="block">
      <div class="bar">
        <div>
          <div class="h">待打卡班次</div>
          <div class="sub">到达岗位后选择方式打卡，缺卡可在「补卡与请假审批」提交补卡</div>
        </div>
      </div>
      <el-table :data="pendingShifts" stripe>
        <el-table-column prop="date" label="日期" width="120" />
        <el-table-column label="岗位" width="180">
          <template #default="{ row }">{{ postName(row.post_id) }}</template>
        </el-table-column>
        <el-table-column label="时段" width="150">
          <template #default="{ row }">{{ row.start_time }} - {{ row.end_time }}</template>
        </el-table-column>
        <el-table-column label="打卡方式" width="150">
          <template #default="{ row }">
            <el-select v-model="methodMap[row.shift_id]" size="small" style="width:110px">
              <el-option label="扫码" value="扫码" />
              <el-option label="定位" value="定位" />
            </el-select>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button link type="primary" @click="checkin(row)">打卡</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-card shadow="never" class="block">
      <div class="bar">
        <div>
          <div class="h">考勤记录</div>
          <div class="sub">打卡方式、地点与异常类型</div>
        </div>
        <div class="ops">
          <el-date-picker v-model="filterDate" type="date" value-format="YYYY-MM-DD" style="width:150px" :disabled="showAll" />
          <el-checkbox v-model="showAll">全部</el-checkbox>
          <el-input v-model="keyword" placeholder="搜索姓名 / 学号" clearable :prefix-icon="Search" style="width:180px" />
          <el-button v-if="!isStudent" type="primary" size="small" @click="aggregate">汇总当月工时</el-button>
        </div>
      </div>
      <el-table :data="filteredAtt" stripe>
        <el-table-column prop="student_no" label="学号" width="130" />
        <el-table-column prop="student_name" label="姓名" width="110" />
        <el-table-column prop="shift_id" label="班次" width="100" />
        <el-table-column prop="check_time" label="打卡时间" width="170" />
        <el-table-column prop="check_method" label="方式" width="90" />
        <el-table-column prop="check_location" label="地点" width="150" />
        <el-table-column prop="abnormal_type" label="异常类型" width="110">
          <template #default="{ row }">
            <el-tag :type="row.abnormal_type === '正常' ? 'success' : 'danger'">{{ row.abnormal_type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column v-if="!isStudent" label="操作" width="150">
          <template #default="{ row }">
            <el-button link type="warning" @click="mark(row, '缺卡')">标记缺卡</el-button>
            <el-button link type="success" @click="mark(row, '正常')">置为正常</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-card shadow="never" class="block">
      <div class="bar">
        <div>
          <div class="h">工时单</div>
          <div class="sub">{{ isStudent ? '本人有效工时与审核状态' : '有效工时汇总与审核状态' }}</div>
        </div>
      </div>
      <el-table :data="filteredHours" stripe>
        <el-table-column prop="student_no" label="学号" width="130" />
        <el-table-column prop="student_name" label="姓名" width="110" />
        <el-table-column prop="post_name" label="岗位" width="170" />
        <el-table-column prop="month" label="月份" width="100" />
        <el-table-column prop="valid_hours" label="有效工时" width="100" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === '已审核' ? 'success' : 'warning'">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="reviewer" label="审核人" width="110" />
        <el-table-column v-if="!isStudent" label="操作" width="160">
          <template #default="{ row }">
            <el-button link type="success" @click="review(row, '已审核')">审核通过</el-button>
            <el-button link type="danger" @click="review(row, '驳回')">驳回</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, ref, computed, reactive } from 'vue'
import api from '../api'
import { ElMessage } from 'element-plus'
import { Search } from '@element-plus/icons-vue'

const user = JSON.parse(localStorage.getItem('user') || 'null')
const isStudent = computed(() => user.role === 'student')
const attRows = ref([])
const hourRows = ref([])
const shiftRows = ref([])
const posts = ref([])
const methodMap = reactive({})
const keyword = ref('')
const month = new Date().toISOString().slice(0, 7)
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

const filteredAtt = computed(() => {
  const kw = keyword.value.trim()
  return attRows.value.filter(a => dayMatch(a, 'check_time') &&
    (!kw || (a.student_name || '').includes(kw) || (a.student_no || '').includes(kw)))
})
const filteredHours = computed(() => {
  const kw = keyword.value.trim()
  return kw ? hourRows.value.filter(h => (h.student_name || '').includes(kw) || (h.student_no || '').includes(kw)) : hourRows.value
})

const attendedIds = computed(() => new Set(attRows.value.map(a => a.shift_id)))
const pendingShifts = computed(() => shiftRows.value.filter(s => !attendedIds.value.has(s.shift_id)))
const postName = id => posts.value.find(p => p.post_id === id)?.post_name || id

async function load() {
  const q = isStudent.value ? { student_id: user.ref_no } : {}
  attRows.value = await api.get('/attendance', { params: q })
  hourRows.value = await api.get('/workhours', { params: { month, ...q } })
  posts.value = await api.get('/posts')
  if (isStudent.value) {
    shiftRows.value = await api.get('/shifts')
  }
}
async function checkin(row) {
  try {
    await api.post('/attendance/checkin', {
      shift_id: row.shift_id,
      check_method: methodMap[row.shift_id] || '扫码',
      check_location: '岗位现场'
    })
    ElMessage.success('打卡成功')
    load()
  } catch (e) {
    ElMessage.error(e.message)
  }
}
async function aggregate() {
  await api.post('/workhours/aggregate', { month })
  ElMessage.success('工时已汇总')
  load()
}
async function mark(row, type) {
  await api.put(`/attendance/${row.att_id}/mark`, { abnormal_type: type })
  load()
}
async function review(row, status) {
  await api.put(`/workhours/${row.hour_id}/review`, { status, reviewer: user.login_name })
  load()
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
