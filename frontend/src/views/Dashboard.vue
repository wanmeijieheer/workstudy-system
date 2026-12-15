<template>
  <div class="dash">
    <!-- 欢迎横幅 -->
    <div class="welcome">
      <div class="welcome-deco d1"></div>
      <div class="welcome-deco d2"></div>
      <div class="welcome-text">
        <div class="welcome-title">{{ greeting }}，{{ user.login_name }}</div>
        <div class="welcome-sub">{{ roleLabel }} · {{ todayText }}</div>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="stat-grid">
      <div class="stat" v-for="c in cards" :key="c.key">
        <div class="stat-icon">
          <el-icon><component :is="c.icon" /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-num">{{ format(c) }}</div>
          <div class="stat-label">{{ c.label }}</div>
        </div>
      </div>
    </div>

    <div class="dash-grid" :class="{ 'grid-single': isFinance }">
      <!-- 左：业务规则 -->
      <div class="panel">
        <div class="panel-title"><span class="bar"></span>业务规则提示</div>
        <ul class="rules">
          <li>同一学生同一时段只能排一个岗位，排班冲突系统自动拦截。</li>
          <li>周工时不超过 20 小时，日工时不超过 4 小时，月工时不超过 40 小时。</li>
          <li>缺卡须在 3 日内提交补卡审批；请假不计工时，代班计入代班人。</li>
          <li>薪酬 = 有效工时 × 时薪 × 时段系数（工作日 / 夜间 / 节假日）。</li>
          <li>月度薪酬封顶 1500 元；工时未审核完成不进入薪酬核算。</li>
        </ul>
      </div>

      <!-- 右：概览 -->
      <div class="panel" v-if="isStaff">
        <div class="panel-title"><span class="bar"></span>当月概览</div>
        <div class="ov-item"><span>待审核申请</span><b>{{ data.pending_application ?? 0 }}</b></div>
        <div class="ov-item"><span>异常考勤</span><b>{{ data.abnormal_attendance ?? 0 }}</b></div>
        <div class="ov-item"><span>待审核工时</span><b>{{ data.pending_workhour ?? 0 }}</b></div>
        <div class="ov-item amount"><span>待发放金额（元）</span><b>{{ data.unpaid_amount ?? 0 }}</b></div>
      </div>
      <div class="panel" v-if="isStudent">
        <div class="panel-title"><span class="bar"></span>我的本月情况</div>
        <div class="ov-item"><span>累计有效工时</span><b>{{ data.my_hours ?? 0 }}</b></div>
        <div class="ov-item"><span>待发薪酬（元）</span><b>{{ data.my_payable ?? 0 }}</b></div>
        <div class="ov-item"><span>我的申请</span><b>{{ data.my_applications ?? 0 }}</b></div>
        <div class="ov-item"><span>我的班次</span><b>{{ data.my_shifts ?? 0 }}</b></div>
      </div>
    </div>

    <!-- 零工时提醒 -->
    <div v-if="zeroList.length" class="panel zero-card">
      <div class="panel-title warn"><span class="bar"></span>零工时提醒</div>
      <el-alert type="warning" :closable="false" show-icon
        title="以下在岗学生近两个月无有效工时，请负责人核实是否退岗。" />
      <el-table :data="zeroList" stripe class="ztbl">
        <el-table-column prop="student_no" label="学号" width="130" />
        <el-table-column prop="student_name" label="姓名" width="140" />
        <el-table-column prop="post_id" label="岗位编号" width="120" />
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref, computed } from 'vue'
import api from '../api'

const user = JSON.parse(localStorage.getItem('user') || 'null')
const data = ref({})

const isStudent = computed(() => user.role === 'student')
const isStaff = computed(() => ['manager', 'center_admin', 'sysadmin'].includes(user.role))
const isFinance = computed(() => user.role === 'finance')

const now = new Date()
const weekNames = ['周日', '周一', '周二', '周三', '周四', '周五', '周六']
const todayText = `${now.getFullYear()}年${now.getMonth() + 1}月${now.getDate()}日 ${weekNames[now.getDay()]}`
const hour = now.getHours()
const greeting = hour < 12 ? '上午好' : hour < 18 ? '下午好' : '晚上好'
const roleLabel = user.role_label || '管理员'

const globalCards = [
  { key: 'onboard_students', label: '在岗学生', icon: 'User' },
  { key: 'post_count', label: '岗位数', icon: 'Briefcase' },
  { key: 'pending_application', label: '待审核申请', icon: 'EditPen' },
  { key: 'abnormal_attendance', label: '异常考勤', icon: 'Clock' },
  { key: 'pending_workhour', label: '待审核工时', icon: 'Timer' },
  { key: 'unpaid_amount', label: '待发放金额(元)', icon: 'Money' }
]

const studentCards = [
  { key: 'my_hours', label: '我的本月工时', icon: 'Timer' },
  { key: 'my_payable', label: '我的待发薪酬(元)', icon: 'Money' },
  { key: 'my_applications', label: '我的申请', icon: 'EditPen' },
  { key: 'my_shifts', label: '我的班次', icon: 'Calendar' }
]

const financeCards = [
  { key: 'unpaid_sheets', label: '待发放单数', icon: 'Document' },
  { key: 'unpaid_amount', label: '待发放金额(元)', icon: 'Money' }
]

const cards = computed(() => {
  if (isStudent.value) return studentCards
  if (user.role === 'finance') return financeCards
  return globalCards
})

const zeroList = computed(() => data.value.zero_hour_students || [])

function format(c) {
  return data.value[c.key] ?? 0
}

onMounted(async () => { data.value = await api.get('/dashboard') })
</script>

<style scoped>
.dash { display: flex; flex-direction: column; gap: 18px; }

/* 欢迎横幅 */
.welcome {
  position: relative;
  overflow: hidden;
  border-radius: 20px;
  padding: 26px 30px;
  background: linear-gradient(135deg, var(--menu-1) 0%, var(--menu-2) 100%);
  color: #fff;
  box-shadow: 0 14px 30px var(--tint2);
}
.welcome-deco {
  position: absolute;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.14);
}
.welcome-deco.d1 { width: 180px; height: 180px; top: -70px; right: 40px; }
.welcome-deco.d2 { width: 120px; height: 120px; bottom: -50px; right: 170px; background: rgba(255, 255, 255, 0.1); }
.welcome-text { position: relative; z-index: 1; }
.welcome-title { font-size: 22px; font-weight: 700; letter-spacing: 0.02em; }
.welcome-sub { margin-top: 6px; font-size: 13px; opacity: 0.9; }

/* 统计卡片栅格 */
.stat-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
  gap: 16px;
}
.stat {
  display: flex;
  align-items: center;
  gap: 15px;
  background: #fff;
  border: 1px solid color-mix(in srgb, var(--brand) 12%, #e6eef8);
  border-radius: 18px;
  padding: 18px 20px;
  box-shadow: 0 6px 18px var(--tint);
  transition: transform 0.25s ease, box-shadow 0.25s ease;
}
.stat:hover { transform: translateY(-3px); box-shadow: 0 12px 26px var(--tint2); }
.stat-icon {
  width: 52px;
  height: 52px;
  border-radius: 16px;
  background: var(--brand-soft);
  color: var(--brand);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 25px;
  flex-shrink: 0;
}
.stat-num { font-size: 27px; font-weight: 700; color: var(--ink); line-height: 1.1; }
.stat-label { color: var(--sub); font-size: 12.5px; margin-top: 3px; }

/* 双栏面板 */
.dash-grid {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 16px;
}
.dash-grid.grid-single { grid-template-columns: 1fr; }
.panel {
  background: #fff;
  border: 1px solid color-mix(in srgb, var(--brand) 12%, #e6eef8);
  border-radius: 18px;
  padding: 20px 22px;
  box-shadow: 0 6px 18px var(--tint);
}
.panel-title {
  display: flex;
  align-items: center;
  gap: 9px;
  font-weight: 600;
  color: #2b4a73;
  margin-bottom: 16px;
  font-size: 15px;
}
.panel-title.warn { color: #b45309; }
.panel-title .bar {
  width: 4px;
  height: 16px;
  border-radius: 4px;
  background: linear-gradient(180deg, var(--menu-1), var(--menu-2));
}

.rules { margin: 0; padding-left: 18px; color: #4a5f7a; line-height: 2; font-size: 13px; }

.ov-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px dashed #e6eef8;
  color: #4a5f7a;
  font-size: 13px;
}
.ov-item:last-child { border-bottom: none; }
.ov-item b { color: var(--ink); font-size: 17px; font-weight: 700; }
.ov-item.amount b { color: var(--brand); }

.zero-card { margin-top: 2px; }
.ztbl { margin-top: 12px; }

@media (max-width: 900px) {
  .dash-grid { grid-template-columns: 1fr; }
}
</style>
