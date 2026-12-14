<template>
  <div class="app-shell">
    <div class="bg-deco" aria-hidden="true"></div>
    <router-view />
  </div>
</template>

<style>
:root {
  --brand: #2563eb;
  --brand-2: #0ea5e9;
  --mint: #34d399;
  --coral: #fb7185;
  --ink: #16263d;
  --sub: #647c9e;
  --bg: #f3f7ff;
  --el-color-primary: #2563eb;
  --el-color-primary-light-3: #6093f2;
  --el-color-primary-light-5: #93b7f6;
  --el-color-primary-light-7: #c2d8fb;
  --el-color-primary-light-8: #d9e8fd;
  --el-color-primary-light-9: #eef4ff;
  --el-color-primary-dark-2: #1d4fc0;
  --el-font-size-base: 14px;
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
    radial-gradient(600px 400px at 12% -8%, rgba(37, 99, 235, 0.10), transparent 60%),
    radial-gradient(500px 360px at 108% 12%, rgba(14, 165, 233, 0.12), transparent 60%),
    radial-gradient(520px 420px at 50% 118%, rgba(52, 211, 153, 0.08), transparent 60%);
}

.app-shell > * {
  position: relative;
  z-index: 1;
}

.el-card {
  border: 1px solid #e3edfb;
  border-radius: 16px;
  box-shadow: 0 6px 20px rgba(37, 99, 235, 0.07);
  transition: box-shadow 0.25s ease, transform 0.25s ease;
}

.el-card:hover {
  box-shadow: 0 10px 28px rgba(37, 99, 235, 0.12);
}

.el-table th.el-table__cell {
  background: #eef4ff;
  color: #2b4a73;
  font-weight: 600;
  font-size: 13px;
}

.el-table .el-table__cell {
  font-size: 13.5px;
}

.el-button--primary {
  background: linear-gradient(135deg, #2563eb 0%, #0ea5e9 100%);
  border: none;
  border-radius: 10px;
  font-weight: 500;
  letter-spacing: 0.02em;
}
.el-button--primary:hover,
.el-button--primary:focus {
  background: linear-gradient(135deg, #1d4fc0 0%, #0284c7 100%);
  border: none;
}
.el-button--primary:active {
  background: #1d4fc0;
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
</style>
