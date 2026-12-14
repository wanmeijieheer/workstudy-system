<template>
  <el-card shadow="never">
    <div class="bar">
      <div>
        <div class="h">岗位管理</div>
        <div class="sub">发布、上下架各用人部门的勤工助学岗位</div>
      </div>
      <el-button type="primary" :icon="Plus" @click="openDialog">新增岗位</el-button>
    </div>
    <el-table :data="rows" stripe class="tbl">
      <el-table-column prop="post_id" label="编号" width="90" />
      <el-table-column prop="post_name" label="岗位名称" width="160" />
      <el-table-column prop="dept_name" label="用人部门" width="130" />
      <el-table-column prop="work_content" label="工作内容" min-width="200" />
      <el-table-column prop="hourly_wage" label="时薪(元)" width="90" />
      <el-table-column prop="monthly_hour_limit" label="月工时上限" width="100" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.status === '已发布' ? 'success' : 'warning'">{{ row.status }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="120">
        <template #default="{ row }">
          <el-button link type="primary" @click="toggle(row)">{{ row.status === '已发布' ? '下架' : '发布' }}</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialog" title="新增岗位" width="520px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="岗位名称"><el-input v-model="form.post_name" /></el-form-item>
        <el-form-item label="用人部门">
          <el-select v-model="form.dept_id" style="width:100%">
            <el-option v-for="d in depts" :key="d.dept_id" :label="d.dept_name" :value="d.dept_id" />
          </el-select>
        </el-form-item>
        <el-form-item label="工作内容"><el-input v-model="form.work_content" type="textarea" /></el-form-item>
        <el-form-item label="时薪(元)"><el-input-number v-model="form.hourly_wage" :min="10" :max="30" /></el-form-item>
        <el-form-item label="周需求时段"><el-input v-model="form.weekly_slots" /></el-form-item>
        <el-form-item label="月工时上限"><el-input-number v-model="form.monthly_hour_limit" :min="10" :max="60" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialog = false">取消</el-button>
        <el-button type="primary" @click="save">保存</el-button>
      </template>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import api from '../api'
import { ElMessage } from 'element-plus'

const rows = ref([])
const depts = ref([])
const dialog = ref(false)
const form = reactive({ post_name: '', dept_id: '', work_content: '', hourly_wage: 15, weekly_slots: '', monthly_hour_limit: 40 })

async function load() {
  rows.value = await api.get('/posts')
  depts.value = await api.get('/departments')
}
function openDialog() { dialog.value = true }
async function save() {
  await api.post('/posts', form)
  ElMessage.success('岗位已保存')
  dialog.value = false
  load()
}
async function toggle(row) {
  await api.put(`/posts/${row.post_id}`, { status: row.status === '已发布' ? '待审核' : '已发布' })
  load()
}
onMounted(load)
</script>

<style scoped>
.bar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.h { font-weight: 600; color: #2b4a73; font-size: 16px; }
.sub { color: #90a4bf; font-size: 12px; margin-top: 4px; }
.tbl { margin-top: 8px; }
</style>
