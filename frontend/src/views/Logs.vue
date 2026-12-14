<template>
  <el-card shadow="never">
    <div class="bar">
      <div>
        <div class="h">操作日志</div>
        <div class="sub">排班发布、工时审核、核算确认、发放登记等关键操作留痕（最近 200 条）</div>
      </div>
    </div>
    <el-table :data="rows" stripe>
      <el-table-column prop="op_time" label="操作时间" width="170" />
      <el-table-column prop="user_id" label="操作人" width="130" />
      <el-table-column prop="op_type" label="操作类型" width="120" />
      <el-table-column prop="op_target" label="操作对象" width="160" />
      <el-table-column prop="detail" label="详情" min-width="180" />
      <el-table-column prop="result" label="结果" width="100">
        <template #default="{ row }">
          <el-tag :type="row.result === '成功' ? 'success' : 'danger'">{{ row.result }}</el-tag>
        </template>
      </el-table-column>
    </el-table>
  </el-card>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import api from '../api'

const rows = ref([])
onMounted(async () => { rows.value = await api.get('/logs') })
</script>

<style scoped>
.bar { margin-bottom: 16px; }
.h { font-weight: 600; color: #2b4a73; font-size: 16px; }
.sub { color: #90a4bf; font-size: 12px; margin-top: 4px; }
</style>
