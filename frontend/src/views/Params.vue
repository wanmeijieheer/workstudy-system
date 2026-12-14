<template>
  <el-card shadow="never">
    <div class="bar">
      <div>
        <div class="h">业务参数配置</div>
        <div class="sub">BR2、BR9：工时上限与薪酬封顶等规则参数，调整后即时生效</div>
      </div>
      <el-button type="primary" @click="save">保存全部</el-button>
    </div>
    <el-table :data="rows" stripe>
      <el-table-column label="参数" width="180">
        <template #default="{ row }">{{ keyLabel[row.param_key] || row.param_key }}</template>
      </el-table-column>
      <el-table-column prop="remark" label="说明" min-width="200" />
      <el-table-column label="取值" width="180">
        <template #default="{ row }">
          <el-input-number v-model="row.param_value" :min="0" :step="1" />
        </template>
      </el-table-column>
    </el-table>
  </el-card>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import api from '../api'
import { ElMessage } from 'element-plus'

const keyLabel = {
  weekly_limit: '周工时上限(小时)',
  daily_limit: '日工时上限(小时)',
  monthly_limit: '月工时上限(小时)',
  monthly_pay_cap: '月度薪酬封顶(元)',
  transfer_hours: '调班提前时限(小时)',
  makeup_days: '补卡时限(日)'
}
const rows = ref([])

async function load() { rows.value = await api.get('/params') }
async function save() {
  const body = {}
  rows.value.forEach(r => { body[r.param_key] = r.param_value })
  await api.put('/params', body)
  ElMessage.success('参数已保存')
}
onMounted(load)
</script>

<style scoped>
.bar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.h { font-weight: 600; color: #2b4a73; font-size: 16px; }
.sub { color: #90a4bf; font-size: 12px; margin-top: 4px; }
</style>
