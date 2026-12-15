<template>
  <el-container class="layout">
    <el-aside width="230px" class="aside">
      <div class="logo">
        <div class="logo-icon"><el-icon><Avatar /></el-icon></div>
        <div class="logo-text">
          <div class="logo-title">勤工助学系统</div>
          <div class="logo-sub">排班与薪酬管理平台</div>
        </div>
      </div>
      <el-menu
        :default-active="$route.path"
        router
        class="side-menu"
        background-color="transparent"
        text-color="#c9d6e8"
        active-text-color="#ffffff"
      >
        <el-menu-item v-for="m in menus" :key="m.path" :index="m.path">
          <el-icon><component :is="m.icon" /></el-icon>
          <span>{{ m.title }}</span>
        </el-menu-item>
      </el-menu>
      <div class="aside-foot">v1.0 课程设计演示版</div>
    </el-aside>
    <el-container>
      <el-header class="header">
        <div class="header-title">
          <span class="crumb">勤工助学管理</span>
          <span class="divider">/</span>
          <span class="page">{{ $route.meta.title }}</span>
        </div>
        <div class="user">
          <el-tag class="role-tag" effect="dark">{{ user.role_label || roleLabel[user.role] }}</el-tag>
          <span class="uname">{{ user.name || user.login_name }}<span v-if="user.student_no" class="u-no">（{{ user.student_no }}）</span></span>
          <el-button link type="primary" @click="logout">
            <el-icon><SwitchButton /></el-icon> 退出
          </el-button>
        </div>
      </el-header>
      <el-main class="main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const user = JSON.parse(localStorage.getItem('user') || 'null')

const roleLabel = {
  student: '学生',
  manager: '岗位负责人',
  center_admin: '中心管理员',
  finance: '财务人员',
  sysadmin: '系统管理员'
}

const allMenus = [
  { path: '/dashboard', title: '工作台', icon: 'DataBoard', roles: ['student', 'manager', 'center_admin', 'finance', 'sysadmin'] },
  { path: '/posts', title: '岗位管理', icon: 'Briefcase', roles: ['manager', 'center_admin', 'sysadmin'] },
  { path: '/applications', title: '申请与录用', icon: 'EditPen', roles: ['student', 'manager', 'center_admin'] },
  { path: '/schedule', title: '排班管理', icon: 'Calendar', roles: ['student', 'manager', 'center_admin'] },
  { path: '/attendance', title: '考勤与工时', icon: 'Clock', roles: ['student', 'manager', 'center_admin'] },
  { path: '/requests', title: '补卡与请假审批', icon: 'Document', roles: ['student', 'manager', 'center_admin'] },
  { path: '/payroll', title: '薪酬核算与发放', icon: 'Money', roles: ['center_admin', 'finance', 'student'] },
  { path: '/standards', title: '薪酬标准', icon: 'PriceTag', roles: ['center_admin', 'finance', 'sysadmin'] },
  { path: '/users', title: '账号与角色', icon: 'User', roles: ['sysadmin'] },
  { path: '/departments', title: '部门管理', icon: 'OfficeBuilding', roles: ['sysadmin'] },
  { path: '/params', title: '参数配置', icon: 'Setting', roles: ['center_admin', 'sysadmin'] },
  { path: '/logs', title: '操作日志', icon: 'List', roles: ['center_admin', 'sysadmin'] }
]

const menus = computed(() => allMenus.filter(m => m.roles.includes(user.role)))

function logout() {
  localStorage.removeItem('user')
  router.push('/login')
}
</script>

<style scoped>
.layout { height: 100vh; }

.aside {
  background: linear-gradient(180deg, var(--sidebar-top) 0%, var(--sidebar-bottom) 100%);
  display: flex;
  flex-direction: column;
  position: relative;
}
.aside::before {
  content: "";
  position: absolute;
  inset: 0;
  background: radial-gradient(280px 200px at 0% 0%, rgba(255, 255, 255, 0.10), transparent 60%);
  pointer-events: none;
}

.logo {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 24px 18px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.10);
  position: relative;
}

.logo-icon {
  width: 42px;
  height: 42px;
  border-radius: 13px;
  background: linear-gradient(135deg, var(--menu-1) 0%, var(--menu-2) 100%);
  color: var(--on-brand);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 22px;
  box-shadow: 0 8px 18px var(--tint2);
}

.logo-title { color: #fff; font-weight: 700; font-size: 16px; letter-spacing: 0.02em; }
.logo-sub { color: #a9c4e8; font-size: 11px; margin-top: 3px; }

.side-menu {
  border-right: none;
  padding: 14px 12px;
  flex: 1;
  position: relative;
}

.side-menu :deep(.el-menu-item) {
  border-radius: 11px;
  margin-bottom: 7px;
  height: 46px;
  line-height: 46px;
  font-size: 14px;
  transition: background 0.2s ease, transform 0.2s ease;
}

.side-menu :deep(.el-menu-item.is-active) {
  background: linear-gradient(135deg, var(--menu-1) 0%, var(--menu-2) 100%);
  box-shadow: 0 6px 16px var(--tint2);
}

.side-menu :deep(.el-menu-item:hover) {
  background: rgba(255, 255, 255, 0.10);
  transform: translateX(2px);
}

.aside-foot {
  color: #89a6cf;
  font-size: 11px;
  text-align: center;
  padding: 14px 0;
  position: relative;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #fff;
  border-bottom: 1px solid #e6eef8;
  height: 62px;
  box-shadow: 0 2px 10px var(--tint);
}

.header-title { display: flex; align-items: center; gap: 10px; }
.crumb { color: #647c9e; font-size: 14px; }
.divider { color: #d3deea; }
.page { color: #16263d; font-weight: 600; font-size: 16px; }

.user { display: flex; align-items: center; gap: 12px; }
.role-tag { background: linear-gradient(135deg, var(--menu-1) 0%, var(--menu-2) 100%); border-color: transparent; color: var(--on-brand); }
.uname { color: #2b4a73; font-weight: 600; }
.u-no { color: #7d93b5; font-size: 12px; font-weight: 500; }

.main {
  background: transparent;
  padding: 22px;
}
</style>
