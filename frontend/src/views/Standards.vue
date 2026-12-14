<template>
  <el-card shadow="never">
    <div class="bar">
      <div>
        <div class="h">薪酬标准</div>
        <div class="sub">BR6：时薪与时段系数按生效区间取值；财务只读查看</div>
      </div>
      <el-button v-if="canEdit" type="primary" @click="openDialog()">维护标准</el-button>
    </div>
    <el-table :data="rows" stripe>
      <el-table-column prop="post_id" label="岗位编号" width="110" />
      <el-table-column prop="post_name" label="岗位名称" width="180" />
      <el-table-column prop="hourly_wage" label="时薪(元)" width="100" />
      <el-table-column prop="time_coefficient" label="时段系数" width="110" />
      <el-table-column prop="effective_date" label="生效日期" width="120" />
      <el-table-column prop="expire_date" label="失效日期" width="120" />
      <el-table-column v-if="canEdit" label="操作" width="100">
        <template #default="{ row }">
          <el-button link type="primary" @click="openDialog(row)">编辑</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialog" title="维护薪酬标准" width="480px">
      <el-form label-width="100px">
        <el-form-item label="时薪(元)"><el-input-number v-model="form.hourly_wage" :min="10" :max="30" /></el-form-item>
        <el-form-item label="时段系数"><el-input-number v-model="form.time_coefficient" :min="0.5" :max="1.5" :step="0.1" /></el-form-item>
        <el-form-item label="生效日期"><el-date-picker v-model="form.effective_date" type="date" value-format="YYYY-MM-DD" /></el-form-item>
        <el-form-item label="失效日期"><el-date-picker v-model="form.expire_date" type="date" value-format="YYYY-MM-DD" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialog = false">取消</el-button>
        <el-button type="primary" @click="save">保存</el-button>
      </template>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { onMounted, reactive, ref, computed } from 'vue'
import api from '../api'
import { ElMessage } from 'element-plus'

const user = JSON.parse(localStorage.getItem('user') || 'null')
const canEdit = computed(() => ['center_admin', 'sysadmin'].includes(user.role))
const rows = ref([])
const dialog = ref(false)
const form = reactive({ std_id: '', hourly_wage: 15, time_coefficient: 1.0, effective_date: '', expire_date: '' })

async function load() { rows.value = await api.get('/standards') }
function openDialog(row) {
  if (row) {
    Object.assign(form, { std_id: row.std_id, hourly_wage: row.hourly_wage,
      time_coefficient: row.time_coefficient, effective_date: row.effective_date, expire_date: row.expire_date })
  } else {
    Object.assign(form, { std_id: '', hourly_wage: 15, time_coefficient: 1.0, effective_date: '', expire_date: '' })
  }
  dialog.value = true
}
async function save() {
  await api.put(`/standards/${form.std_id}`, { ...form })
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
