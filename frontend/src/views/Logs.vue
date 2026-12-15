<template>
  <el-card shadow="never">
    <div class="bar">
      <div>
        <div class="h">操作日志</div>
        <div class="sub">排班发布、工时审核、核算确认、发放登记等关键操作留痕（最近 200 条）</div>
      </div>
      <div class="search-bar">
        <el-date-picker v-model="filterDate" type="date" value-format="YYYY-MM-DD" style="width:150px" :disabled="showAll" />
        <el-checkbox v-model="showAll">全部</el-checkbox>
      </div>
    </div>
    <el-table :data="filteredRows" stripe>
      <el-table-column prop="op_time" label="操作时间" width="170" />
      <el-table-column prop="user_id" label="操作人" width="130" />
      <el-table-column prop="op_type" label="操作类型" width="120" />
      <el-table-column prop="detail" label="详情" min-width="220" />
      <el-table-column prop="result" label="结果" width="100">
        <template #default="{ row }">
          <el-tag :type="row.result === '成功' ? 'success' : 'danger'">{{ row.result }}</el-tag>
        </template>
      </el-table-column>
    </el-table>
  </el-card>
</template>

<script setup>
import { onMounted, ref, computed } from 'vue'
import api from '../api'

const rows = ref([])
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

const filteredRows = computed(() => rows.value.filter(r => dayMatch(r, 'op_time')))

onMounted(async () => { rows.value = await api.get('/logs') })
</script>

<style scoped>
.bar { margin-bottom: 16px; display: flex; justify-content: space-between; align-items: center; }
.search-bar { display: flex; gap: 10px; align-items: center; }
.h { font-weight: 600; color: #2b4a73; font-size: 16px; }
.sub { color: #90a4bf; font-size: 12px; margin-top: 4px; }
</style>
