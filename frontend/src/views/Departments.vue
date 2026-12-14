<template>
  <el-card shadow="never">
    <div class="bar">
      <div>
        <div class="h">用人部门管理</div>
        <div class="sub">维护校内勤工助学用人部门及其负责人</div>
      </div>
      <el-button type="primary" @click="openDialog()">新增部门</el-button>
    </div>
    <el-table :data="rows" stripe>
      <el-table-column prop="dept_id" label="部门编号" width="120" />
      <el-table-column prop="dept_name" label="部门名称" width="180" />
      <el-table-column prop="office_location" label="办公地点" min-width="180" />
      <el-table-column prop="leader_emp_no" label="负责人工号" width="130" />
      <el-table-column label="操作" width="100">
        <template #default="{ row }">
          <el-button link type="primary" @click="openDialog(row)">编辑</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialog" :title="form.dept_id ? '编辑部门' : '新增部门'" width="480px">
      <el-form label-width="100px">
        <el-form-item label="部门名称"><el-input v-model="form.dept_name" /></el-form-item>
        <el-form-item label="办公地点"><el-input v-model="form.office_location" /></el-form-item>
        <el-form-item label="负责人工号"><el-input v-model="form.leader_emp_no" /></el-form-item>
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
import api from '../api'
import { ElMessage } from 'element-plus'

const rows = ref([])
const dialog = ref(false)
const form = reactive({ dept_id: '', dept_name: '', office_location: '', leader_emp_no: '' })

async function load() { rows.value = await api.get('/departments') }
function openDialog(row) {
  if (row) Object.assign(form, row)
  else Object.assign(form, { dept_id: '', dept_name: '', office_location: '', leader_emp_no: '' })
  dialog.value = true
}
async function save() {
  if (form.dept_id) {
    await api.put(`/departments/${form.dept_id}`, { ...form })
  } else {
    await api.post('/departments', { ...form })
  }
  ElMessage.success('已保存')
  dialog.value = false
  load()
}
onMounted(load)
</script>

<style scoped>
.bar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.h { font-weight: 600; color: #2b4a73; font-size: 16px; }
.sub { color: #90a4bf; font-size: 12px; margin-top: 4px; }
</style>
