<template>
  <div>
    <el-card shadow="never">
      <div class="bar">
        <div>
          <div class="h">{{ isStudent ? '我的排班' : '排班管理' }}</div>
          <div class="sub">课程表样式查看班次，同时段冲突、工时超限自动拦截</div>
        </div>
        <el-button v-if="canEdit" type="primary" :icon="Plus" @click="openAdd">新增排班</el-button>
      </div>

      <div class="toolbar">
        <el-select v-model="filterPost" placeholder="全部岗位" clearable style="width:220px">
          <el-option v-for="p in posts" :key="p.post_id" :label="p.post_name" :value="p.post_id" />
        </el-select>
        <el-input v-model="keyword" placeholder="搜索姓名 / 学号" clearable :prefix-icon="Search" style="width:180px" />
        <div class="week-nav">
          <el-button :disabled="weekOffset <= MIN_OFFSET" @click="shiftWeek(-1)">上一周</el-button>
          <span class="week-label">{{ rangeLabel }}</span>
          <el-button :disabled="weekOffset >= MAX_OFFSET" @click="shiftWeek(1)">下一周</el-button>
        </div>
        <span class="count">共 {{ filteredRows.length }} 个班次</span>
      </div>

      <div class="course-table">
        <div class="ct-row ct-head">
          <div class="ct-corner">时段 / 星期</div>
          <div class="ct-cell" v-for="d in weekdays" :key="d">{{ d }}</div>
        </div>
        <div class="ct-row" v-for="slot in slots" :key="slot.key">
          <div class="ct-corner">
            <div class="slot-name">{{ slot.label }}</div>
            <div class="slot-time">{{ slot.time }}</div>
          </div>
          <div class="ct-cell" v-for="day in 7" :key="day">
            <div
              v-for="s in cellRows(slot.key, day - 1)"
              :key="s.shift_id"
              class="shift-card"
              :class="{ mine: s.student_id === user.ref_no }"
            >
              <div class="shift-post">{{ s.post_name }}</div>
              <div class="shift-student">{{ s.student_name }}<span class="shift-no">（{{ s.student_no }}）</span></div>
              <div class="shift-time">{{ s.start_time }} - {{ s.end_time }}</div>
              <el-tag v-if="isFuture(s)" size="small" class="shift-type" type="warning">{{ s.shift_type }}</el-tag>
              <el-tag v-else size="small" class="shift-type" :type="s.att_status === '已完成' ? 'success' : 'danger'">{{ s.att_status }}</el-tag>
              <div class="shift-ops">
                <template v-if="isFuture(s)">
                  <el-button v-if="canEdit" link type="primary" size="small" @click="openEdit(s)">编辑</el-button>
                  <el-button v-if="canEdit" link type="danger" size="small" @click="removeRow(s)">删除</el-button>
                </template>
                <el-button v-else link type="warning" size="small" @click="openDetail(s)">详情</el-button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </el-card>

    <el-dialog v-model="dialog.visible" :title="dialog.editId ? '编辑排班' : '新增排班'" width="460px">
      <el-form label-width="80px">
        <el-form-item label="岗位">
          <el-select v-model="dialog.post_id" placeholder="选择岗位" style="width:100%">
            <el-option v-for="p in posts" :key="p.post_id" :label="p.post_name" :value="p.post_id" />
          </el-select>
        </el-form-item>
        <el-form-item label="学生">
          <el-select v-model="dialog.student_id" placeholder="选择学生" style="width:100%">
            <el-option v-for="s in students" :key="s.student_id" :label="`${s.student_name}（${s.student_no}）`" :value="s.student_id" />
          </el-select>
        </el-form-item>
        <el-form-item label="日期">
          <el-date-picker v-model="dialog.date" type="date" value-format="YYYY-MM-DD" style="width:100%" />
        </el-form-item>
        <el-form-item label="工作时间">
          <el-select v-model="dialog.slot" placeholder="选择工作时间" style="width:100%">
            <el-option label="上午 09:00-12:00" value="上午" />
            <el-option label="下午 14:00-17:00" value="下午" />
            <el-option label="晚间 18:00-20:00" value="晚间" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialog.visible = false">取消</el-button>
        <el-button type="primary" @click="submitForm">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="detail.visible" title="班次考勤详情" width="460px">
      <el-descriptions v-if="detail.row" :column="1" border>
        <el-descriptions-item label="岗位">{{ detail.row.post_name }}</el-descriptions-item>
        <el-descriptions-item label="学生">{{ detail.row.student_name }}（{{ detail.row.student_no }}）</el-descriptions-item>
        <el-descriptions-item label="日期">{{ detail.row.date }}</el-descriptions-item>
        <el-descriptions-item label="时段">{{ detail.row.start_time }} - {{ detail.row.end_time }}</el-descriptions-item>
        <el-descriptions-item label="类型">{{ detail.row.shift_type }}</el-descriptions-item>
        <el-descriptions-item label="考勤状态">
          <el-tag :type="detail.row.att_status === '已完成' ? 'success' : 'danger'">{{ detail.row.att_status }}</el-tag>
        </el-descriptions-item>
        <template v-if="detail.row.attendance">
          <el-descriptions-item label="打卡时间">{{ detail.row.attendance.check_time || '—' }}</el-descriptions-item>
          <el-descriptions-item label="打卡方式">{{ detail.row.attendance.check_method || '—' }}</el-descriptions-item>
          <el-descriptions-item label="打卡地点">{{ detail.row.attendance.check_location || '—' }}</el-descriptions-item>
          <el-descriptions-item label="异常类型">{{ detail.row.attendance.abnormal_type }}</el-descriptions-item>
        </template>
        <el-descriptions-item v-else label="打卡记录">暂无打卡记录</el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="detail.visible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref, computed } from 'vue'
import api from '../api'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search } from '@element-plus/icons-vue'

const user = JSON.parse(localStorage.getItem('user') || 'null')
const isStudent = computed(() => user.role === 'student')
const canEdit = computed(() => !isStudent.value)

const weekdays = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
const slots = [
  { key: '上午', label: '上午', time: '09:00 - 12:00' },
  { key: '下午', label: '下午', time: '14:00 - 17:00' },
  { key: '晚间', label: '晚间', time: '18:00 - 20:00' }
]
const SLOT_TIME = {
  '上午': { start: '09:00', end: '12:00' },
  '下午': { start: '14:00', end: '17:00' },
  '晚间': { start: '18:00', end: '20:00' }
}
function slotOfTime(start) {
  if (start === '09:00') return '上午'
  if (start === '14:00') return '下午'
  return '晚间'
}

const MIN_OFFSET = -3
const MAX_OFFSET = 1

const rows = ref([])
const posts = ref([])
const recruits = ref([])
const filterPost = ref('')
const keyword = ref('')
const weekOffset = ref(0)
const dialog = reactive({ visible: false, editId: '', post_id: '', student_id: '', date: '', slot: '' })

const students = computed(() => recruits.value.map(r => ({ student_id: r.student_id, student_name: r.student_name, student_no: r.student_no })))

const detail = reactive({ visible: false, row: null })
function openDetail(row) { detail.row = row; detail.visible = true }

function slotOf(start) {
  const h = +start.slice(0, 2)
  if (h < 12) return '上午'
  if (h < 18) return '下午'
  return '晚间'
}

function deriveType(date, slot) {
  if (slot === '晚间') return '夜间'
  const wd = new Date(date + 'T00:00:00').getDay()
  if (wd === 0 || wd === 6) return '节假日'
  return '工作日'
}

function weekdayOf(date) {
  const d = new Date(date + 'T00:00:00')
  return (d.getDay() + 6) % 7
}

function toISODate(d) {
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const dd = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${dd}`
}

const today = toISODate(new Date())
const isFuture = row => row.date >= today

const monday0 = computed(() => {
  const d = new Date()
  d.setHours(0, 0, 0, 0)
  const wd = (d.getDay() + 6) % 7
  const m = new Date(d)
  m.setDate(d.getDate() - wd)
  return m
})

const weekRange = computed(() => {
  const mon = new Date(monday0.value)
  mon.setDate(mon.getDate() + weekOffset.value * 7)
  const sun = new Date(mon)
  sun.setDate(mon.getDate() + 6)
  return { mon, sun }
})

const rangeLabel = computed(() => {
  const { mon, sun } = weekRange.value
  const f = d => `${d.getMonth() + 1}月${d.getDate()}日`
  const label = weekOffset.value === 0 ? '本周' : weekOffset.value === 1 ? '下周' : `过去第 ${-weekOffset.value} 周`
  return `${label}（${f(mon)} - ${f(sun)}）`
})

function shiftWeek(n) {
  weekOffset.value += n
}

const filteredRows = computed(() => {
  const lo = toISODate(weekRange.value.mon)
  const hi = toISODate(weekRange.value.sun)
  const kw = keyword.value.trim()
  return rows.value.filter(r =>
    (!filterPost.value || r.post_id === filterPost.value) &&
    (!kw || (r.student_name || '').includes(kw) || (r.student_no || '').includes(kw)) &&
    r.date >= lo && r.date <= hi)
})

function cellRows(slotKey, day) {
  return filteredRows.value.filter(r => slotOf(r.start_time) === slotKey && weekdayOf(r.date) === day)
}

async function load() {
  rows.value = await api.get('/shifts')
  posts.value = await api.get('/posts')
  recruits.value = await api.get('/recruits')
}

function openAdd() {
  Object.assign(dialog, { visible: true, editId: '', post_id: '', student_id: '', date: toISODate(weekRange.value.mon), slot: '' })
}

function openEdit(row) {
  Object.assign(dialog, {
    visible: true,
    editId: row.shift_id,
    post_id: row.post_id,
    student_id: row.student_id,
    date: row.date,
    slot: slotOfTime(row.start_time)
  })
}

async function submitForm() {
  if (!dialog.post_id || !dialog.student_id || !dialog.date || !dialog.slot) {
    return ElMessage.warning('请完整填写岗位、学生、日期和工作时间')
  }
  const t = SLOT_TIME[dialog.slot]
  const payload = {
    post_id: dialog.post_id,
    student_id: dialog.student_id,
    date: dialog.date,
    start_time: t.start,
    end_time: t.end,
    shift_type: deriveType(dialog.date, dialog.slot)
  }
  try {
    if (dialog.editId) {
      await api.put(`/shifts/${dialog.editId}`, payload)
      ElMessage.success('排班已更新')
    } else {
      await api.post('/shifts', payload)
      ElMessage.success('排班已发布')
    }
    dialog.visible = false
    load()
  } catch (e) {
    ElMessage.error(e.message)
  }
}

async function removeRow(row) {
  try {
    await ElMessageBox.confirm(`确认删除 ${row.date} ${row.start_time} 的这条班次吗？`, '删除确认', { type: 'warning' })
    await api.delete(`/shifts/${row.shift_id}`)
    ElMessage.success('班次已删除')
    load()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error(e.message)
  }
}

onMounted(load)
</script>

<style scoped>
.bar { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 14px; }
.h { font-weight: 600; color: #2b4a73; font-size: 16px; }
.sub { color: #90a4bf; font-size: 12px; margin-top: 4px; }
.toolbar { display: flex; align-items: center; gap: 12px; margin-bottom: 14px; }
.week-nav { display: flex; align-items: center; gap: 10px; }
.week-label { font-weight: 600; color: #2b4a73; font-size: 14px; white-space: nowrap; }
.count { color: #6b82a6; font-size: 13px; margin-left: auto; }

.course-table { border: 1px solid #d9e4f2; border-radius: 8px; overflow: hidden; }
.ct-row { display: grid; grid-template-columns: 130px repeat(7, 1fr); }
.ct-row + .ct-row { border-top: 1px solid #d9e4f2; }
.ct-corner, .ct-cell { min-height: 86px; border-right: 1px solid #d9e4f2; padding: 8px; }
.ct-corner:last-child, .ct-cell:last-child { border-right: none; }
.ct-head .ct-corner, .ct-head .ct-cell { min-height: 40px; background: var(--th-bg); font-weight: 600; color: #2b4a73; text-align: center; }
.slot-name { font-weight: 600; color: #2b4a73; }
.slot-time { color: #90a4bf; font-size: 12px; margin-top: 2px; }

.shift-card { background: var(--brand-soft); border: 1px solid color-mix(in srgb, var(--brand) 18%, #cfe0f5); border-radius: 6px; padding: 6px 8px; margin-bottom: 6px; }
.shift-card.mine { background: var(--th-bg); border-color: var(--brand); }
.shift-post { font-weight: 600; color: #2b4a73; font-size: 13px; }
.shift-student { color: #415a7a; font-size: 12px; margin: 2px 0; }
.shift-no { color: #7d93b5; font-size: 11px; }
.shift-time { color: #6b82a6; font-size: 12px; }
.shift-type { margin-top: 4px; }
.shift-ops { display: flex; gap: 4px; margin-top: 2px; }
</style>
