<template>
  <div class="login-wrap">
    <div class="bg-blob b1"></div>
    <div class="bg-blob b2"></div>
    <el-card class="login-card">
      <div class="head">
        <div class="head-icon"><el-icon><Avatar /></el-icon></div>
        <h2 class="title">校园勤工助学排班与薪酬管理系统</h2>
        <p class="subtitle">岗位发布 · 申请录用 · 排班考勤 · 工时薪酬一体化管理</p>
      </div>
      <el-form :model="form" @submit.prevent="onLogin" class="form">
        <el-form-item>
          <el-input v-model="form.login_name" placeholder="账号" prefix-icon="User" size="large" />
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
    localStorage.setItem('user', JSON.stringify(user))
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
  background: linear-gradient(135deg, #0b2545 0%, #1f6feb 100%);
  position: relative;
  overflow: hidden;
}

.bg-blob {
  position: absolute;
  border-radius: 50%;
  filter: blur(60px);
  opacity: 0.35;
}
.b1 { width: 360px; height: 360px; background: #5b93f0; top: -80px; right: -60px; }
.b2 { width: 300px; height: 300px; background: #0ea5e9; bottom: -70px; left: -50px; }

.login-card {
  width: 420px;
  padding: 12px 14px;
  position: relative;
  z-index: 1;
  border-radius: 16px;
}

.head { text-align: center; margin-bottom: 20px; }
.head-icon {
  width: 54px;
  height: 54px;
  border-radius: 14px;
  background: #ecf3fe;
  color: #1f6feb;
  font-size: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 14px;
}
.title { font-size: 19px; margin: 0 0 8px; color: #1f2d3d; }
.subtitle { color: #90a4bf; font-size: 13px; margin: 0; }

.form { margin-top: 8px; }
.login-btn { width: 100%; }

.quick {
  margin-top: 16px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  justify-content: center;
}
.quick-label { color: #90a4bf; font-size: 12px; }
.quick-tag { cursor: pointer; color: #1f6feb; border-color: #bfd7fa; }

.tip { text-align: center; color: #b0becf; font-size: 12px; margin: 14px 0 0; }
</style>
