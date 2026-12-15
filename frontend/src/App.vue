<template>
  <div class="app-shell" :data-role="role">
    <div class="bg-deco" aria-hidden="true"></div>
    <router-view />
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const role = ref('')

function syncRole() {
  const u = JSON.parse(localStorage.getItem('user') || 'null')
  role.value = u?.role || ''
}
syncRole()
watch(() => route.fullPath, syncRole)
window.addEventListener('storage', syncRole)
</script>

<style>
:root {
  /* 默认：学生 蓝 */
  --brand: #2563eb;
  --brand-2: #0ea5e9;
  --brand-strong: #1d4fc0;
  --on-brand: #fff;
  --brand-soft: #eef4ff;
  --th-bg: #eef4ff;
  --sidebar-top: #16263d;
  --sidebar-bottom: #1d4fc0;
  --menu-1: #2563eb;
  --menu-2: #0ea5e9;
  --tint: rgba(37, 99, 235, 0.07);
  --tint2: rgba(14, 165, 233, 0.12);

  --ink: #16263d;
  --sub: #647c9e;
  --bg: #f3f7ff;

  --el-font-size-base: 14px;
}

/* 岗位负责人 橙 */
.app-shell[data-role='manager'] {
  --brand: #ea7a18;
  --brand-2: #f59e0b;
  --brand-strong: #c2410c;
  --on-brand: #fff;
  --brand-soft: #fff7ed;
  --th-bg: #fff1e3;
  --sidebar-top: #3a1d0b;
  --sidebar-bottom: #d96a10;
  --menu-1: #f97316;
  --menu-2: #f59e0b;
  --tint: rgba(249, 115, 22, 0.08);
  --tint2: rgba(245, 158, 11, 0.12);
  --bg: #fff8f1;
}

/* 中心管理员 红 */
.app-shell[data-role='center_admin'] {
  --brand: #ef4444;
  --brand-2: #f43f5e;
  --brand-strong: #b91c1c;
  --on-brand: #fff;
  --brand-soft: #fef2f2;
  --th-bg: #fdecec;
  --sidebar-top: #3b1114;
  --sidebar-bottom: #c92b3a;
  --menu-1: #ef4444;
  --menu-2: #f43f5e;
  --tint: rgba(239, 68, 68, 0.08);
  --tint2: rgba(244, 63, 94, 0.12);
  --bg: #fef5f5;
}

/* 财务人员 黄 */
.app-shell[data-role='finance'] {
  --brand: #ca9a06;
  --brand-2: #f59e0b;
  --brand-strong: #a16207;
  --on-brand: #3a2c05;
  --brand-soft: #fefce8;
  --th-bg: #fdf3d6;
  --sidebar-top: #332a06;
  --sidebar-bottom: #b98a08;
  --menu-1: #eab308;
  --menu-2: #f59e0b;
  --tint: rgba(234, 179, 8, 0.10);
  --tint2: rgba(245, 158, 11, 0.12);
  --bg: #fdf9ec;
}

/* 系统管理员 绿 */
.app-shell[data-role='sysadmin'] {
  --brand: #16a34a;
  --brand-2: #10b981;
  --brand-strong: #15803d;
  --on-brand: #fff;
  --brand-soft: #f0fdf4;
  --th-bg: #e6f8ee;
  --sidebar-top: #0c2e1c;
  --sidebar-bottom: #128a57;
  --menu-1: #22c55e;
  --menu-2: #10b981;
  --tint: rgba(34, 197, 94, 0.08);
  --tint2: rgba(16, 185, 129, 0.12);
  --bg: #f2fbf5;
}

/* Element Plus 主色跟随角色品牌色（class 优先级高于 element 默认 :root） */
.app-shell[data-role] {
  --el-color-primary: var(--brand);
  --el-color-primary-light-3: color-mix(in srgb, var(--brand) 70%, #fff);
  --el-color-primary-light-5: color-mix(in srgb, var(--brand) 50%, #fff);
  --el-color-primary-light-7: color-mix(in srgb, var(--brand) 30%, #fff);
  --el-color-primary-light-8: color-mix(in srgb, var(--brand) 20%, #fff);
  --el-color-primary-light-9: color-mix(in srgb, var(--brand) 10%, #fff);
  --el-color-primary-dark-2: color-mix(in srgb, var(--brand) 82%, #000);
}

* {
  box-sizing: border-box;
}

body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC",
    "Hiragino Sans GB", "Microsoft YaHei", "Source Han Sans SC", sans-serif;
  font-size: 14px;
  line-height: 1.6;
  letter-spacing: 0.01em;
  background: var(--bg);
  color: var(--ink);
}

.app-shell {
  min-height: 100vh;
  position: relative;
}

.bg-deco {
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  background:
    radial-gradient(600px 400px at 12% -8%, var(--tint), transparent 60%),
    radial-gradient(500px 360px at 108% 12%, var(--tint2), transparent 60%),
    radial-gradient(520px 420px at 50% 118%, var(--tint2), transparent 60%);
}

.app-shell > * {
  position: relative;
  z-index: 1;
}

.el-card {
  border: 1px solid color-mix(in srgb, var(--brand) 12%, #e3edfb);
  border-radius: 16px;
  box-shadow: 0 6px 20px var(--tint);
  transition: box-shadow 0.25s ease, transform 0.25s ease;
}

.el-card:hover {
  box-shadow: 0 10px 28px var(--tint2);
}

.el-table th.el-table__cell {
  background: var(--th-bg);
  color: var(--ink);
  font-weight: 600;
  font-size: 13px;
}

.el-table .el-table__cell {
  font-size: 13.5px;
}

.el-button--primary {
  background: linear-gradient(135deg, var(--menu-1) 0%, var(--menu-2) 100%);
  border: none;
  border-radius: 10px;
  font-weight: 500;
  letter-spacing: 0.02em;
  color: var(--on-brand);
}

.el-button--primary:hover,
.el-button--primary:focus {
  background: linear-gradient(135deg, var(--brand-strong) 0%, var(--brand-2) 100%);
  border: none;
  color: var(--on-brand);
}

.el-button--primary:active {
  background: var(--brand-strong);
}

.el-button:not(.el-button--primary) {
  border-radius: 10px;
}

.el-input__wrapper,
.el-select__wrapper,
.el-date-editor.el-input__wrapper {
  border-radius: 10px;
}

h1, h2, h3 {
  letter-spacing: 0.01em;
}

/* 空状态文案 */
.el-table__empty-text {
  color: transparent;
}
.el-table__empty-text::after {
  content: "此处空空如也";
  color: var(--sub);
}
.el-empty__description,
.el-table__empty-text .el-empty__description {
  visibility: hidden;
}
.el-empty__description::after {
  content: "此处空空如也";
  visibility: visible;
  color: var(--sub);
}
</style>
