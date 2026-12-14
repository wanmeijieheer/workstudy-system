import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/login', component: () => import('../views/Login.vue') },
  {
    path: '/',
    component: () => import('../views/Layout.vue'),
    children: [
      { path: '', redirect: '/dashboard' },
      { path: 'dashboard', component: () => import('../views/Dashboard.vue'), meta: { title: '工时看板' } },
      { path: 'posts', component: () => import('../views/Posts.vue'), meta: { title: '岗位管理', roles: ['manager', 'center_admin', 'sysadmin'] } },
      { path: 'applications', component: () => import('../views/Applications.vue'), meta: { title: '申请与录用', roles: ['student', 'manager', 'center_admin'] } },
      { path: 'schedule', component: () => import('../views/Schedule.vue'), meta: { title: '排班管理', roles: ['student', 'manager', 'center_admin'] } },
      { path: 'attendance', component: () => import('../views/Attendance.vue'), meta: { title: '考勤与工时', roles: ['student', 'manager', 'center_admin'] } },
      { path: 'payroll', component: () => import('../views/Payroll.vue'), meta: { title: '薪酬核算与发放', roles: ['center_admin', 'finance'] } }
    ]
  }
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach(to => {
  const user = JSON.parse(localStorage.getItem('user') || 'null')
  if (to.path !== '/login' && !user) return '/login'
  if (to.path === '/login' && user) return '/'
  return true
})

export default router
