<template>
  <div class="login-wrap">
    <!-- 背景装饰 -->
    <div class="blob b1"></div>
    <div class="blob b2"></div>
    <div class="blob b3"></div>
    <div class="ring r1"></div>
    <div class="ring r2"></div>
    <div class="dot d1"></div>
    <div class="dot d2"></div>
    <div class="dot d3"></div>

    <!-- 漂浮校园图标 -->
    <div class="float-chip fc1"><el-icon><School /></el-icon></div>
    <div class="float-chip fc2"><el-icon><Calendar /></el-icon></div>
    <div class="float-chip fc3"><el-icon><Clock /></el-icon></div>
    <div class="float-chip fc4"><el-icon><Coin /></el-icon></div>
    <div class="float-chip fc5"><el-icon><Notebook /></el-icon></div>
    <div class="float-chip fc6"><el-icon><Star /></el-icon></div>

    <el-card class="login-card">
      <div class="head">
        <div class="head-icon"><el-icon><School /></el-icon></div>
        <h2 class="title">校园勤工助学排班与薪酬管理系统</h2>
        <p class="subtitle">岗位发布 · 申请录用 · 排班考勤 · 工时薪酬一体化管理</p>
        <div class="pills">
          <span class="pill">岗位发布</span>
          <span class="pill">排班考勤</span>
          <span class="pill">工时薪酬</span>
        </div>
      </div>
      <el-form :model="form" @submit.prevent="onLogin" class="form">
        <el-form-item>
          <el-input v-model="form.login_name" placeholder="学号 / 账号" prefix-icon="User" size="large" />
        </el-form-item>
        <el-form-item>
          <el-input v-model="form.password" type="password" placeholder="密码" prefix-icon="Lock"
                    show-password size="large" @keyup.enter="onLogin" />
        </el-form-item>
        <el-button type="primary" :loading="loading" size="large" class="login-btn" @click="onLogin">
          登 录
        </el-button>
      </el-form>
      <div class="quick">
        <span class="quick-label">演示账号：</span>
        <el-tag v-for="a in accounts" :key="a" class="quick-tag" effect="plain" @click="fill(a)">{{ a }}</el-tag>
      </div>
      <p class="tip">初始密码均为 123456</p>
      <div class="register-link">
        还没有账号？<el-link type="primary" :underline="false" @click="router.push('/register')">立即注册</el-link>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'
import { ElMessage } from 'element-plus'

const router = useRouter()
const loading = ref(false)
const form = reactive({ login_name: '', password: '' })
const accounts = ['student1', 'manager1', 'admin1', 'finance1', 'sys1']

function fill(a) {
  form.login_name = a
  form.password = '123456'
}

async function onLogin() {
  if (!form.login_name || !form.password) return ElMessage.warning('请输入账号和密码')
  loading.value = true
  try {
    const user = await api.post('/auth/login', form)
    let me = {}
    try { me = await api.get('/me') } catch (e) { me = {} }
    localStorage.setItem('user', JSON.stringify({ ...user, ...me }))
    router.push('/')
  } catch (e) {
    ElMessage.error(e.message)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-wrap {
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 48%, #0ea5e9 100%);
  position: relative;
  overflow: hidden;
}

/* 柔光色块 */
.blob {
  position: absolute;
  border-radius: 50%;
  filter: blur(55px);
  opacity: 0.4;
  animation: drift 12s ease-in-out infinite;
}
.b1 { width: 380px; height: 380px; background: #60a5fa; top: -90px; right: -70px; }
.b2 { width: 320px; height: 320px; background: #22d3ee; bottom: -80px; left: -60px; animation-delay: -4s; }
.b3 { width: 260px; height: 260px; background: #818cf8; top: 40%; left: 55%; animation-delay: -8s; }

/* 装饰圆环 */
.ring {
  position: absolute;
  border: 1.5px solid rgba(255, 255, 255, 0.22);
  border-radius: 50%;
  animation: spin-slow 26s linear infinite;
}
.r1 { width: 180px; height: 180px; top: 12%; left: 10%; }
.r2 { width: 110px; height: 110px; bottom: 14%; right: 12%; animation-direction: reverse; }

/* 小圆点 */
.dot {
  position: absolute;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.35);
}
.d1 { width: 10px; height: 10px; top: 24%; left: 24%; }
.d2 { width: 7px; height: 7px; bottom: 30%; left: 18%; }
.d3 { width: 12px; height: 12px; top: 18%; right: 24%; }

/* 漂浮图标 chips */
.float-chip {
  position: absolute;
  width: 52px;
  height: 52px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  color: #2563eb;
  background: rgba(255, 255, 255, 0.92);
  box-shadow: 0 10px 24px rgba(15, 40, 90, 0.22);
  animation: floaty 6s ease-in-out infinite;
}
.fc1 { top: 16%; left: 14%; }
.fc2 { top: 22%; right: 16%; animation-delay: -1.2s; }
.fc3 { bottom: 20%; left: 18%; animation-delay: -2.4s; }
.fc4 { bottom: 24%; right: 14%; animation-delay: -3.6s; }
.fc5 { top: 50%; left: 7%; animation-delay: -4.8s; }
.fc6 { top: 46%; right: 8%; animation-delay: -2s; }

.login-card {
  width: 440px;
  padding: 14px 16px;
  position: relative;
  z-index: 2;
  border-radius: 22px;
  border: none;
  box-shadow: 0 24px 60px rgba(15, 40, 90, 0.35);
}

.head { text-align: center; margin-bottom: 20px; }

.head-icon {
  width: 60px;
  height: 60px;
  border-radius: 18px;
  background: linear-gradient(135deg, #2563eb 0%, #0ea5e9 100%);
  color: #fff;
  font-size: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 16px;
  box-shadow: 0 10px 22px rgba(37, 99, 235, 0.35);
}

.title {
  font-size: 21px;
  font-weight: 700;
  margin: 0 0 8px;
  background: linear-gradient(135deg, #1d4fc0 0%, #0284c7 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

.subtitle { color: #647c9e; font-size: 13px; margin: 0 0 14px; }

.pills {
  display: flex;
  gap: 8px;
  justify-content: center;
  flex-wrap: wrap;
}
.pill {
  font-size: 12px;
  color: #2563eb;
  background: #eef4ff;
  border: 1px solid #d9e8fd;
  border-radius: 999px;
  padding: 4px 12px;
}

.form { margin-top: 8px; }
.login-btn { width: 100%; height: 42px; font-size: 15px; letter-spacing: 0.06em; background: linear-gradient(135deg, #2563eb 0%, #0ea5e9 100%) !important; border: none !important; color: #fff !important; }
.login-btn:hover, .login-btn:focus { background: linear-gradient(135deg, #1d4fc0 0%, #0284c7 100%) !important; color: #fff !important; }

.quick {
  margin-top: 16px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  justify-content: center;
}
.quick-label { color: #647c9e; font-size: 12px; }
.quick-tag { cursor: pointer; color: #2563eb; border-color: #c2d8fb; }

.tip { text-align: center; color: #9db2cf; font-size: 12px; margin: 14px 0 0; }

.register-link {
  text-align: center;
  margin-top: 12px;
  color: #647c9e;
  font-size: 13px;
}
.register-link .el-link { font-size: 13px; font-weight: 500; }

@keyframes floaty {
  0%, 100% { transform: translateY(0) rotate(0deg); }
  50% { transform: translateY(-14px) rotate(4deg); }
}
@keyframes drift {
  0%, 100% { transform: translate(0, 0); }
  50% { transform: translate(22px, -18px); }
}
@keyframes spin-slow {
  to { transform: rotate(360deg); }
}
</style>
