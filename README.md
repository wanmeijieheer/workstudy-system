# 校园勤工助学岗位排班与薪酬管理系统（初版）

课程设计初版，前后端分离。技术栈：后端 Python 3.11 + FastAPI + SQLAlchemy，前端 Vue 3 + Vite + Element Plus，数据库 MySQL 8.0（开发期默认 SQLite，可切换 MySQL）。

## 目录结构

```
勤工助学系统-初版/
├── backend/                  # 后端 FastAPI
│   ├── app/
│   │   ├── main.py           # 入口、CORS、建表与种子数据
│   │   ├── db.py             # 数据库连接
│   │   ├── models.py         # 14 张表 ORM
│   │   ├── routes.py         # 全部接口
│   │   └── seed.py           # 演示数据
│   └── requirements.txt
├── frontend/                 # 前端 Vue3 + Element Plus
│   ├── src/
│   │   ├── views/            # 看板、岗位、申请录用、排班、考勤工时、薪酬
│   │   ├── router/           # 路由与角色菜单
│   │   └── api/              # axios 封装
│   └── package.json
└── db/
    └── mysql_schema.sql      # MySQL 建表、视图、触发器
```

## 本地运行

### 1. 后端（默认 SQLite，无需装 MySQL）

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

启动后自动建库并写入演示数据，接口文档：http://127.0.0.1:8000/docs

### 2. 前端

```bash
cd frontend
npm install
npm run dev
```

浏览器打开 http://127.0.0.1:5173 ，Vite 已代理 `/api` 到后端 8000 端口。

### 3. 切换到 MySQL（可选）

先在 MySQL 执行 `db/mysql_schema.sql` 建库，再用环境变量指定连接串：

```bash
export DATABASE_URL="mysql+pymysql://用户名:密码@127.0.0.1:3306/workstudy"
pip install pymysql
uvicorn app.main:app --port 8000
```

## 演示账号（密码均为 123456）

| 账号 | 角色 | 主要功能 |
|---|---|---|
| student1 | 学生 | 申请岗位、查看排班、考勤与工时查询 |
| manager1 | 岗位负责人 | 岗位管理、申请录用、排班、考勤工时审核 |
| admin1 | 中心管理员 | 上述全部 + 工时审核、月度薪酬核算复核 |
| finance1 | 财务人员 | 薪酬单发放与发放记录 |
| sys1 | 系统管理员 | 账号与参数（初版未展开界面） |

## 演示数据规模（种子库自动生成）

- 6 个用人部门、12 个岗位、40 名学生
- 49 条申请（已录用 / 通过 / 待审核 / 驳回）、26 名在岗录用
- 92 条班次与考勤（正常 / 缺卡 / 迟到）、47 条工时单、21 张薪酬单、12 条发放记录

## 已实现的主流程

岗位发布 → 学生申请 → 负责人录用 → 排班（冲突校验）→ 打卡考勤 → 工时汇总与审核 → 月度薪酬核算（工时×时薪×系数，月度封顶）→ 复核锁定 → 财务发放 → 看板统计。

前端为蓝色主题（Element Plus 主色 #1f6feb），侧边栏深蓝渐变，看板、岗位、申请、排班、考勤、薪酬六个页面均为卡片式布局。

## 初版未做 / 后续可补

- 登录鉴权为本地账号密码，未接统一身份认证；无 token 会话机制。
- 角色权限在前端菜单层面区分，服务端未做逐接口鉴权。
- 补卡审批流、调班/请假、代班、退岗换岗仅留了数据字段，界面流程待补。
- 报表导出 Excel、工时看板图表、移动端适配待补。
- 触发器在 MySQL 脚本中实现；SQLite 不支持触发器，冲突与封顶规则当前由后端代码校验。
