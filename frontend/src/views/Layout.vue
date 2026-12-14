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
      <div class="aside-foot">v0.2 课程设计演示版</div>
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
          <span class="uname">{{ user.login_name }}</span>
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
  background: linear-gradient(180deg, #0b2545 0%, #14365f 100%);
  display: flex;
  flex-direction: column;
}

.logo {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 22px 18px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.logo-icon {
  width: 38px;
  height: 38px;
  border-radius: 10px;
  background: rgba(31, 111, 235, 0.35);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
}

.logo-title { color: #fff; font-weight: 700; font-size: 16px; }
.logo-sub { color: #9db8d8; font-size: 11px; margin-top: 2px; }

.side-menu {
  border-right: none;
  padding: 12px 10px;
  flex: 1;
}

.side-menu :deep(.el-menu-item) {
  border-radius: 8px;
  margin-bottom: 6px;
  height: 44px;
  line-height: 44px;
}

.side-menu :deep(.el-menu-item.is-active) {
  background: rgba(31, 111, 235, 0.9);
  box-shadow: 0 4px 12px rgba(31, 111, 235, 0.35);
}

.side-menu :deep(.el-menu-item:hover) {
  background: rgba(255, 255, 255, 0.08);
}

.aside-foot {
  color: #7d97b8;
  font-size: 11px;
  text-align: center;
  padding: 14px 0;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #fff;
  border-bottom: 1px solid #e6eef8;
  height: 60px;
}

.header-title { display: flex; align-items: center; gap: 10px; }
.crumb { color: #90a4bf; font-size: 14px; }
.divider { color: #d3deea; }
.page { color: #1f2d3d; font-weight: 600; font-size: 15px; }

.user { display: flex; align-items: center; gap: 10px; }
.role-tag { background: #1f6feb; border-color: #1f6feb; }
.uname { color: #2b4a73; font-weight: 500; }

.main {
  background: #f3f6fb;
  padding: 20px;
}
</style>
