import { createRouter, createWebHistory } from 'vue-router'

const HOME = {
  student: '/dashboard',
  manager: '/dashboard',
  center_admin: '/dashboard',
  finance: '/payroll',
  sysadmin: '/users'
}

const routes = [
  { path: '/login', component: () => import('../views/Login.vue') },
  { path: '/register', component: () => import('../views/Register.vue') },
  {
    path: '/',
    component: () => import('../views/Layout.vue'),
    children: [
      { path: '', redirect: '/dashboard' },
      { path: 'dashboard', component: () => import('../views/Dashboard.vue'), meta: { title: '工作台', roles: ['student', 'manager', 'center_admin', 'finance', 'sysadmin'] } },
      { path: 'posts', component: () => import('../views/Posts.vue'), meta: { title: '岗位管理', roles: ['manager', 'center_admin', 'sysadmin'] } },
      { path: 'applications', component: () => import('../views/Applications.vue'), meta: { title: '申请与录用', roles: ['student', 'manager', 'center_admin'] } },
      { path: 'schedule', component: () => import('../views/Schedule.vue'), meta: { title: '排班管理', roles: ['student', 'manager', 'center_admin'] } },
      { path: 'attendance', component: () => import('../views/Attendance.vue'), meta: { title: '考勤与工时', roles: ['student', 'manager', 'center_admin'] } },
      { path: 'requests', component: () => import('../views/Requests.vue'), meta: { title: '补卡与请假审批', roles: ['student', 'manager', 'center_admin'] } },
      { path: 'payroll', component: () => import('../views/Payroll.vue'), meta: { title: '薪酬核算与发放', roles: ['center_admin', 'finance', 'student'] } },
      { path: 'standards', component: () => import('../views/Standards.vue'), meta: { title: '薪酬标准', roles: ['center_admin', 'finance', 'sysadmin'] } },
      { path: 'users', component: () => import('../views/Users.vue'), meta: { title: '账号与角色', roles: ['sysadmin'] } },
      { path: 'departments', component: () => import('../views/Departments.vue'), meta: { title: '部门管理', roles: ['sysadmin'] } },
      { path: 'params', component: () => import('../views/Params.vue'), meta: { title: '参数配置', roles: ['center_admin', 'sysadmin'] } },
      { path: 'logs', component: () => import('../views/Logs.vue'), meta: { title: '操作日志', roles: ['center_admin', 'sysadmin'] } }
    ]
  }
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach(to => {
  const user = JSON.parse(localStorage.getItem('user') || 'null')
  const publicPages = ['/login', '/register']
  if (!publicPages.includes(to.path) && !user) return '/login'
  if (publicPages.includes(to.path) && user) return HOME[user.role] || '/dashboard'
  if (to.meta?.roles && user && !to.meta.roles.includes(user.role)) {
    return HOME[user.role] || '/dashboard'
  }
  return true
})

export default router
