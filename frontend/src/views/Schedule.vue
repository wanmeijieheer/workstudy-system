<template>
  <div>
    <el-card shadow="never">
      <div class="bar">
        <div>
          <div class="h">{{ isStudent ? '我的排班' : '排班管理' }}</div>
          <div class="sub">课程表样式查看班次，BR1 同时段冲突、BR2 工时超限自动拦截</div>
        </div>
        <el-button v-if="canEdit" type="primary" :icon="Plus" @click="openAdd">新增排班</el-button>
      </div>

      <div class="toolbar">
        <el-select v-model="filterPost" placeholder="全部岗位" clearable style="width:220px">
          <el-option v-for="p in posts" :key="p.post_id" :label="p.post_name" :value="p.post_id" />
        </el-select>
        <el-input v-model="keyword" placeholder="搜索学生姓名" clearable :prefix-icon="Search" style="width:180px" />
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
              <div class="shift-student">{{ s.student_name }}</div>
              <div class="shift-time">{{ s.start_time }} - {{ s.end_time }}</div>
              <el-tag size="small" class="shift-type" :type="typeTag(s.shift_type)">{{ s.shift_type }}</el-tag>
              <div v-if="canEdit" class="shift-ops">
                <el-button link type="primary" size="small" @click="openEdit(s)">编辑</el-button>
                <el-button link type="danger" size="small" @click="removeRow(s)">删除</el-button>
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
            <el-option v-for="s in students" :key="s.student_id" :label="s.student_name" :value="s.student_id" />
          </el-select>
        </el-form-item>
        <el-form-item label="日期">
          <el-date-picker v-model="dialog.date" type="date" value-format="YYYY-MM-DD" style="width:100%" />
        </el-form-item>
        <el-form-item label="开始">
          <el-time-picker v-model="dialog.start_time" format="HH:mm" value-format="HH:mm" style="width:100%" />
        </el-form-item>
        <el-form-item label="结束">
          <el-time-picker v-model="dialog.end_time" format="HH:mm" value-format="HH:mm" style="width:100%" />
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="dialog.shift_type" style="width:100%">
            <el-option label="工作日" value="工作日" />
            <el-option label="夜间" value="夜间" />
            <el-option label="节假日" value="节假日" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialog.visible = false">取消</el-button>
        <el-button type="primary" @click="submitForm">保存</el-button>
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

const MIN_OFFSET = -3
const MAX_OFFSET = 1

const rows = ref([])
const posts = ref([])
const recruits = ref([])
const filterPost = ref('')
const keyword = ref('')
const weekOffset = ref(0)
const dialog = reactive({ visible: false, editId: '', post_id: '', student_id: '', date: '', start_time: '', end_time: '', shift_type: '工作日' })

const students = computed(() => recruits.value.map(r => ({ student_id: r.student_id, student_name: r.student_name })))

function typeTag(t) {
  return t === '夜间' ? 'warning' : t === '节假日' ? 'danger' : 'info'
}

function slotOf(start) {
  const h = +start.slice(0, 2)
  if (h < 12) return '上午'
  if (h < 18) return '下午'
  return '晚间'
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
    (!kw || (r.student_name || '').includes(kw)) &&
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
  Object.assign(dialog, { visible: true, editId: '', post_id: '', student_id: '', date: toISODate(weekRange.value.mon), start_time: '', end_time: '', shift_type: '工作日' })
}

function openEdit(row) {
  Object.assign(dialog, {
    visible: true,
    editId: row.shift_id,
    post_id: row.post_id,
    student_id: row.student_id,
    date: row.date,
    start_time: row.start_time,
    end_time: row.end_time,
    shift_type: row.shift_type || '工作日'
  })
}

async function submitForm() {
  if (!dialog.post_id || !dialog.student_id || !dialog.date || !dialog.start_time || !dialog.end_time) {
    return ElMessage.warning('请完整填写岗位、学生、日期和时段')
  }
  const payload = { ...dialog }
  delete payload.visible
  delete payload.editId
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
.ct-head .ct-corner, .ct-head .ct-cell { min-height: 40px; background: #eef4ff; font-weight: 600; color: #2b4a73; text-align: center; }
.slot-name { font-weight: 600; color: #2b4a73; }
.slot-time { color: #90a4bf; font-size: 12px; margin-top: 2px; }

.shift-card { background: #f4f8ff; border: 1px solid #cfe0f5; border-radius: 6px; padding: 6px 8px; margin-bottom: 6px; }
.shift-card.mine { background: #e8f1ff; border-color: #1f6feb; }
.shift-post { font-weight: 600; color: #2b4a73; font-size: 13px; }
.shift-student { color: #415a7a; font-size: 12px; margin: 2px 0; }
.shift-time { color: #6b82a6; font-size: 12px; }
.shift-type { margin-top: 4px; }
.shift-ops { display: flex; gap: 4px; margin-top: 2px; }
</style>
