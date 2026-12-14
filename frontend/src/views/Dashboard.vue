<template>
  <div class="dash">
    <el-row :gutter="16">
      <el-col :xs="12" :sm="8" :md="4" v-for="c in cards" :key="c.key">
        <el-card shadow="hover" class="stat">
          <div class="icon" :style="{ background: c.bg, color: c.color }">
            <el-icon><component :is="c.icon" /></el-icon>
          </div>
          <div class="info">
            <div class="num">{{ data[c.key] ?? 0 }}</div>
            <div class="label">{{ c.label }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="row2">
      <el-col :md="16">
        <el-card shadow="never">
          <div class="block-title">业务规则提示</div>
          <ul class="rules">
            <li>同一学生同一时段只能排一个岗位，排班冲突系统自动拦截。</li>
            <li>周工时不超过 20 小时，日工时不超过 4 小时，月工时不超过 40 小时。</li>
            <li>缺卡须在 3 日内提交补卡审批；请假不计工时，代班计入代班人。</li>
            <li>薪酬 = 有效工时 × 时薪 × 时段系数（工作日 / 夜间 / 节假日）。</li>
            <li>月度薪酬封顶 1500 元；工时未审核完成不进入薪酬核算。</li>
          </ul>
        </el-card>
      </el-col>
      <el-col :md="8">
        <el-card shadow="never" class="side-card">
          <div class="block-title">当月概览</div>
          <div class="ov-item"><span>待审核申请</span><b>{{ data.pending_application ?? 0 }}</b></div>
          <div class="ov-item"><span>异常考勤</span><b>{{ data.abnormal_attendance ?? 0 }}</b></div>
          <div class="ov-item"><span>待审核工时</span><b>{{ data.pending_workhour ?? 0 }}</b></div>
          <div class="ov-item amount"><span>待发放金额（元）</span><b>{{ data.unpaid_amount ?? 0 }}</b></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import api from '../api'

const data = ref({})
const cards = [
  { key: 'onboard_students', label: '在岗学生', icon: 'User', bg: '#ecf3fe', color: '#1f6feb' },
  { key: 'post_count', label: '岗位数', icon: 'Briefcase', bg: '#e6f6ff', color: '#0ea5e9' },
  { key: 'pending_application', label: '待审核申请', icon: 'EditPen', bg: '#eef2ff', color: '#6366f1' },
  { key: 'abnormal_attendance', label: '异常考勤', icon: 'Clock', bg: '#fff4e5', color: '#f59e0b' },
  { key: 'pending_workhour', label: '待审核工时', icon: 'Timer', bg: '#e8f7f1', color: '#10b981' },
  { key: 'unpaid_amount', label: '待发放金额(元)', icon: 'Money', bg: '#eef2ff', color: '#1858bd' }
]

onMounted(async () => { data.value = await api.get('/dashboard') })
</script>

<style scoped>
.stat { display: flex; align-items: center; gap: 12px; margin-bottom: 16px; }
.icon {
  width: 46px;
  height: 46px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 22px;
  flex-shrink: 0;
}
.num { font-size: 24px; font-weight: 700; color: #1f2d3d; }
.label { color: #90a4bf; font-size: 12px; margin-top: 2px; }

.row2 { margin-top: 0; }
.block-title { font-weight: 600; color: #2b4a73; margin-bottom: 14px; }

.rules { margin: 0; padding-left: 18px; color: #4a5f7a; line-height: 2; font-size: 13px; }

.side-card .ov-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 0;
  border-bottom: 1px dashed #e6eef8;
  color: #4a5f7a;
  font-size: 13px;
}
.side-card .ov-item:last-child { border-bottom: none; }
.side-card .ov-item b { color: #1f2d3d; font-size: 16px; }
.side-card .ov-item.amount b { color: #1f6feb; }
</style>
