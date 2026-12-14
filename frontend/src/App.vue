<template>
  <router-view />
</template>

<style>
:root {
  --el-color-primary: #1f6feb;
  --el-color-primary-light-3: #5b93f0;
  --el-color-primary-light-5: #8fb6f5;
  --el-color-primary-light-7: #bfd7fa;
  --el-color-primary-light-8: #d6e6fc;
  --el-color-primary-light-9: #ecf3fe;
  --el-color-primary-dark-2: #1858bd;
}

* {
  box-sizing: border-box;
}

body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC",
    "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
  background: #f3f6fb;
  color: #1f2d3d;
}

.el-card {
  border: 1px solid #e6eef8;
  border-radius: 12px;
  box-shadow: 0 2px 10px rgba(31, 111, 235, 0.06);
}

.el-table th.el-table__cell {
  background: #f2f7ff;
  color: #2b4a73;
  font-weight: 600;
}

.el-button--primary {
  --el-button-bg-color: #1f6feb;
  --el-button-border-color: #1f6feb;
  --el-button-hover-bg-color: #388bfd;
  --el-button-hover-border-color: #388bfd;
  --el-button-active-bg-color: #1858bd;
  --el-button-active-border-color: #1858bd;
}
</style>
