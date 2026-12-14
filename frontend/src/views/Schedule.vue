<template>
  <div>
    <el-card v-if="!isStudent" shadow="never" class="add-card">
      <div class="bar">
        <div>
          <div class="h">新增排班</div>
          <div class="sub">同一学生同时段存在冲突时系统自动拦截</div>
        </div>
      </div>
      <el-form inline>
        <el-form-item label="岗位">
          <el-select v-model="form.post_id" style="width:200px">
            <el-option v-for="p in posts" :key="p.post_id" :label="p.post_name" :value="p.post_id" />
          </el-select>
        </el-form-item>
        <el-form-item label="学生">
          <el-select v-model="form.student_id" style="width:160px">
            <el-option v-for="s in students" :key="s.student_id" :label="s.student_name" :value="s.student_id" />
          </el-select>
        </el-form-item>
        <el-form-item label="日期"><el-date-picker v-model="form.date" type="date" value-format="YYYY-MM-DD" /></el-form-item>
        <el-form-item label="开始"><el-time-picker v-model="form.start_time" format="HH:mm" value-format="HH:mm" /></el-form-item>
        <el-form-item label="结束"><el-time-picker v-model="form.end_time" format="HH:mm" value-format="HH:mm" /></el-form-item>
        <el-button type="primary" @click="addShift">排 班</el-button>
      </el-form>
    </el-card>

    <el-card shadow="never">
      <div class="bar">
        <div>
          <div class="h">排班管理</div>
          <div class="sub">各岗位班次安排与发布状态</div>
        </div>
      </div>
      <el-table :data="rows" stripe>
        <el-table-column prop="date" label="日期" width="120" />
        <el-table-column label="岗位" width="180">
          <template #default="{ row }">{{ postName(row.post_id) }}</template>
        </el-table-column>
        <el-table-column label="学生" width="120">
          <template #default="{ row }">{{ studentName(row.student_id) }}</template>
        </el-table-column>
        <el-table-column label="时段" width="160">
          <template #default="{ row }">{{ row.start_time }} - {{ row.end_time }}</template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === '已发布' ? 'success' : 'info'">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref, computed } from 'vue'
import api from '../api'
import { ElMessage } from 'element-plus'

const user = JSON.parse(localStorage.getItem('user') || 'null')
const isStudent = computed(() => user.role === 'student')
const rows = ref([])
const posts = ref([])
const recruits = ref([])
const form = reactive({ post_id: '', student_id: '', date: '', start_time: '', end_time: '' })

const students = computed(() => recruits.value.map(r => ({ student_id: r.student_id, student_name: r.student_name })))
const postName = id => posts.value.find(p => p.post_id === id)?.post_name || id
const studentName = id => students.value.find(s => s.student_id === id)?.student_name || id

async function load() {
  rows.value = await api.get('/shifts')
  posts.value = await api.get('/posts')
  recruits.value = await api.get('/recruits')
}
async function addShift() {
  try {
    await api.post('/shifts', form)
    ElMessage.success('排班已发布')
    load()
  } catch (e) {
    ElMessage.error(e.message)
  }
}
onMounted(load)
</script>

<style scoped>
.add-card { margin-bottom: 16px; }
.bar { margin-bottom: 14px; }
.h { font-weight: 600; color: #2b4a73; font-size: 16px; }
.sub { color: #90a4bf; font-size: 12px; margin-top: 4px; }
</style>
