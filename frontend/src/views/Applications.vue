<template>
  <div>
    <el-card v-if="isStudent" shadow="never" class="apply-card">
      <div class="bar">
        <div>
          <div class="h">提交岗位申请</div>
          <div class="sub">选择已发布岗位并填写志愿顺序</div>
        </div>
      </div>
      <el-form inline>
        <el-form-item label="申请岗位">
          <el-select v-model="apply.post_id" placeholder="选择岗位" style="width:240px">
            <el-option v-for="p in posts" :key="p.post_id" :label="p.post_name" :value="p.post_id" />
          </el-select>
        </el-form-item>
        <el-form-item label="志愿顺序">
          <el-input-number v-model="apply.preference_order" :min="1" :max="5" />
        </el-form-item>
        <el-button type="primary" @click="submitApply">提交申请</el-button>
      </el-form>
    </el-card>

    <el-card shadow="never">
      <div class="bar">
        <div>
          <div class="h">申请与录用</div>
          <div class="sub">审核学生申请，通过后办理录用上岗</div>
        </div>
        <div class="search-bar">
          <el-date-picker v-model="filterDate" type="date" value-format="YYYY-MM-DD" style="width:150px" :disabled="showAll" />
          <el-checkbox v-model="showAll">全部</el-checkbox>
          <el-input v-model="keyword" placeholder="搜索姓名 / 学号" clearable :prefix-icon="Search" style="width:180px" />
        </div>
      </div>
      <el-table :data="filteredRows" stripe>
        <el-table-column prop="student_no" label="学号" width="130" />
        <el-table-column prop="student_name" label="姓名" width="110" />
        <el-table-column prop="post_name" label="申请岗位" width="180" />
        <el-table-column prop="preference_order" label="志愿" width="80" />
        <el-table-column prop="apply_time" label="申请时间" width="170" />
        <el-table-column prop="audit_status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusType(row.audit_status)">{{ row.audit_status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column v-if="!isStudent" label="操作" width="180">
          <template #default="{ row }">
            <el-button link type="success" @click="audit(row, '通过')">通过</el-button>
            <el-button link type="danger" @click="audit(row, '驳回')">驳回</el-button>
            <el-button link type="primary" @click="hire(row)">录用</el-button>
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
import { Search } from '@element-plus/icons-vue'

const user = JSON.parse(localStorage.getItem('user') || 'null')
const isStudent = computed(() => user.role === 'student')
const rows = ref([])
const posts = ref([])
const keyword = ref('')
const filterDate = ref(toISODate(new Date()))
const showAll = ref(false)
const apply = reactive({ post_id: '', preference_order: 1 })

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

const filteredRows = computed(() => {
  const kw = keyword.value.trim()
  return rows.value.filter(r => dayMatch(r, 'apply_time') &&
    (!kw || (r.student_name || '').includes(kw) || (r.student_no || '').includes(kw)))
})

function statusType(s) {
  return s === '已录用' ? 'success' : s === '通过' ? 'primary' : s === '驳回' ? 'danger' : 'warning'
}

async function load() {
  rows.value = await api.get('/applications')
  posts.value = (await api.get('/posts')).filter(p => p.status === '已发布')
}
async function submitApply() {
  if (!apply.post_id) return ElMessage.warning('请先选择岗位')
  await api.post('/applications', { student_id: user.ref_no, ...apply })
  ElMessage.success('申请已提交')
  load()
}
async function audit(row, status) {
  await api.put(`/applications/${row.app_id}/audit`, { status })
  load()
}
async function hire(row) {
  await api.post('/recruits/hire', { app_id: row.app_id })
  ElMessage.success('已录用')
  load()
}
onMounted(load)
</script>

<style scoped>
.apply-card { margin-bottom: 16px; }
.bar { margin-bottom: 14px; }
.search-bar { display: flex; gap: 10px; align-items: center; }
.h { font-weight: 600; color: #2b4a73; font-size: 16px; }
.sub { color: #90a4bf; font-size: 12px; margin-top: 4px; }
</style>
