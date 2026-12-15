<template>
  <el-card shadow="never">
    <div class="bar">
      <div>
        <div class="h">账号与角色</div>
        <div class="sub">维护登录账号、绑定人员/部门与启用状态</div>
      </div>
      <el-button type="primary" @click="openDialog()">新增账号</el-button>
    </div>
    <el-table :data="rows" stripe>
      <el-table-column prop="login_name" label="登录名" width="140" />
      <el-table-column label="角色" width="130">
        <template #default="{ row }">
          <el-tag>{{ roleLabel[row.role] || row.role }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="ref_no" label="绑定编号" width="110" />
      <el-table-column prop="ref_name" label="绑定对象" width="140" />
      <el-table-column prop="ref_no_extra" label="学号" width="130" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.status === '启用' ? 'success' : 'danger'">{{ row.status }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="180">
        <template #default="{ row }">
          <el-button link type="primary" @click="openDialog(row)">编辑</el-button>
          <el-button link :type="row.status === '启用' ? 'danger' : 'success'" @click="toggle(row)">
            {{ row.status === '启用' ? '停用' : '启用' }}
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialog" :title="form.user_id ? '编辑账号' : '新增账号'" width="480px">
      <el-form label-width="100px">
        <el-form-item label="登录名"><el-input v-model="form.login_name" :disabled="!!form.user_id" /></el-form-item>
        <el-form-item label="初始密码"><el-input v-model="form.password" type="password" show-password /></el-form-item>
        <el-form-item label="角色">
          <el-select v-model="form.role" style="width:100%">
            <el-option v-for="(label, val) in roleLabel" :key="val" :label="label" :value="val" />
          </el-select>
        </el-form-item>
        <el-form-item label="绑定编号"><el-input v-model="form.ref_no" placeholder="学号 / 部门编号" /></el-form-item>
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

const roleLabel = {
  student: '学生', manager: '岗位负责人', center_admin: '中心管理员', finance: '财务人员', sysadmin: '系统管理员'
}
const rows = ref([])
const dialog = ref(false)
const form = reactive({ user_id: '', login_name: '', password: '123456', role: 'student', ref_no: '' })

async function load() { rows.value = await api.get('/users') }
function openDialog(row) {
  if (row) {
    Object.assign(form, { user_id: row.user_id, login_name: row.login_name, password: row.password, role: row.role, ref_no: row.ref_no })
  } else {
    Object.assign(form, { user_id: '', login_name: '', password: '123456', role: 'student', ref_no: '' })
  }
  dialog.value = true
}
async function save() {
  if (form.user_id) {
    await api.put(`/users/${form.user_id}`, { role: form.role, ref_no: form.ref_no, password: form.password })
  } else {
    await api.post('/users', { login_name: form.login_name, password: form.password, role: form.role, ref_no: form.ref_no })
  }
  ElMessage.success('已保存')
  dialog.value = false
  load()
}
async function toggle(row) {
  const status = row.status === '启用' ? '停用' : '启用'
  await api.put(`/users/${row.user_id}`, { status })
  load()
}
onMounted(load)
</script>

<style scoped>
.bar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.h { font-weight: 600; color: #2b4a73; font-size: 16px; }
.sub { color: #90a4bf; font-size: 12px; margin-top: 4px; }
</style>
