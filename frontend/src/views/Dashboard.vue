<template>
  <div class="dash">
    <el-row :gutter="16">
      <el-col :xs="12" :sm="8" :md="4" v-for="c in cards" :key="c.key">
        <el-card shadow="hover" class="stat">
          <div class="icon" :style="{ background: c.bg, color: c.color }">
            <el-icon><component :is="c.icon" /></el-icon>
          </div>
          <div class="info">
            <div class="num">{{ format(c) }}</div>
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
            <li>同一学生同一时段只能排一个岗位，排班冲突系统自动拦截（BR1）。</li>
            <li>周工时不超过 20 小时，日工时不超过 4 小时，月工时不超过 40 小时（BR2）。</li>
            <li>缺卡须在 3 日内提交补卡审批；请假不计工时，代班计入代班人（BR4、BR5）。</li>
            <li>薪酬 = 有效工时 × 时薪 × 时段系数（工作日 / 夜间 / 节假日）（BR6）。</li>
            <li>月度薪酬封顶 1500 元；工时未审核完成不进入薪酬核算（BR7、BR9）。</li>
          </ul>
        </el-card>
      </el-col>
      <el-col :md="8">
        <el-card v-if="isStaff" shadow="never" class="side-card">
          <div class="block-title">当月概览</div>
          <div class="ov-item"><span>待审核申请</span><b>{{ data.pending_application ?? 0 }}</b></div>
          <div class="ov-item"><span>异常考勤</span><b>{{ data.abnormal_attendance ?? 0 }}</b></div>
          <div class="ov-item"><span>待审核工时</span><b>{{ data.pending_workhour ?? 0 }}</b></div>
          <div class="ov-item amount"><span>待发放金额（元）</span><b>{{ data.unpaid_amount ?? 0 }}</b></div>
        </el-card>
        <el-card v-if="isStudent" shadow="never" class="side-card">
          <div class="block-title">我的本月情况</div>
          <div class="ov-item"><span>累计有效工时</span><b>{{ data.my_hours ?? 0 }}</b></div>
          <div class="ov-item"><span>待发薪酬（元）</span><b>{{ data.my_payable ?? 0 }}</b></div>
          <div class="ov-item"><span>我的申请</span><b>{{ data.my_applications ?? 0 }}</b></div>
          <div class="ov-item"><span>我的班次</span><b>{{ data.my_shifts ?? 0 }}</b></div>
        </el-card>
      </el-col>
    </el-row>

    <el-card v-if="zeroList.length" shadow="never" class="zero-card">
      <div class="block-title warn">BR8 零工时提醒</div>
      <el-alert type="warning" :closable="false" show-icon
        title="以下在岗学生近两个月无有效工时，请负责人核实是否退岗。" />
      <el-table :data="zeroList" stripe class="ztbl">
        <el-table-column prop="student_id" label="学号" width="120" />
        <el-table-column prop="student_name" label="姓名" width="140" />
        <el-table-column prop="post_id" label="岗位编号" width="120" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, ref, computed } from 'vue'
import api from '../api'

const user = JSON.parse(localStorage.getItem('user') || 'null')
const data = ref({})

const isStudent = computed(() => user.role === 'student')
const isStaff = computed(() => ['manager', 'center_admin', 'sysadmin'].includes(user.role))

const globalCards = [
  { key: 'onboard_students', label: '在岗学生', icon: 'User', bg: '#ecf3fe', color: '#1f6feb' },
  { key: 'post_count', label: '岗位数', icon: 'Briefcase', bg: '#e6f6ff', color: '#0ea5e9' },
  { key: 'pending_application', label: '待审核申请', icon: 'EditPen', bg: '#eef2ff', color: '#6366f1' },
  { key: 'abnormal_attendance', label: '异常考勤', icon: 'Clock', bg: '#fff4e5', color: '#f59e0b' },
  { key: 'pending_workhour', label: '待审核工时', icon: 'Timer', bg: '#e8f7f1', color: '#10b981' },
  { key: 'onboard_rate', label: '岗位在岗率(%)', icon: 'TrendCharts', bg: '#f0f4ff', color: '#4f46e5', suffix: '%' }
]

const studentCards = [
  { key: 'my_hours', label: '我的本月工时', icon: 'Timer', bg: '#e8f7f1', color: '#10b981' },
  { key: 'my_payable', label: '我的待发薪酬(元)', icon: 'Money', bg: '#eef2ff', color: '#1858bd' },
  { key: 'my_applications', label: '我的申请', icon: 'EditPen', bg: '#eef2ff', color: '#6366f1' },
  { key: 'my_shifts', label: '我的班次', icon: 'Calendar', bg: '#ecf3fe', color: '#1f6feb' }
]

const financeCards = [
  { key: 'unpaid_sheets', label: '待发放单数', icon: 'Document', bg: '#eef2ff', color: '#6366f1' },
  { key: 'unpaid_amount', label: '待发放金额(元)', icon: 'Money', bg: '#eef2ff', color: '#1858bd' }
]

const cards = computed(() => {
  if (isStudent.value) return studentCards
  if (user.role === 'finance') return financeCards
  return globalCards
})

const zeroList = computed(() => data.value.zero_hour_students || [])

function format(c) {
  const v = data.value[c.key] ?? 0
  return c.suffix ? `${v}${c.suffix}` : v
}

onMounted(async () => { data.value = await api.get('/dashboard') })
</script>

<style scoped>
.stat { display: flex; align-items: center; gap: 14px; margin-bottom: 16px; transition: transform 0.25s ease, box-shadow 0.25s ease; }
.stat:hover { transform: translateY(-3px); }
.icon {
  width: 50px;
  height: 50px;
  border-radius: 15px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  flex-shrink: 0;
}
.num { font-size: 26px; font-weight: 700; color: #16263d; }
.label { color: #647c9e; font-size: 12.5px; margin-top: 2px; }

.row2 { margin-top: 0; }
.block-title { font-weight: 600; color: #2b4a73; margin-bottom: 14px; }
.block-title.warn { color: #b45309; }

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

.zero-card { margin-top: 16px; }
.ztbl { margin-top: 12px; }
</style>
