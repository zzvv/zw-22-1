# zw-022 宠物寄养训练中心 CRM

面向宠物店的一站式客户、宠物、寄养、训练、商品销售管理系统。

## 技术栈

- 后端：Python 3.9 + FastAPI + SQLAlchemy + PyMySQL
- 前端：Vue 3 + Vite + Element Plus + Pinia + Vue Router

## 快速启动

### 1. 初始化数据库

```bash
mysql -u root -p < backend/sql/init.sql
```

### 2. 启动后端

```bash
cd backend
cp .env.example .env
pip install -r requirements.txt
python run.py
```

后端默认运行在 http://localhost:8000。

### 3. 启动前端

```bash
cd frontend
npm install
npm run dev
```

前端默认运行在 http://localhost:5173。

## 默认账号

- 管理员：`admin / admin123`
- 店员：`staff / staff123`

## 构建

```bash
cd frontend
npm run build
```

构建产物位于 `frontend/dist`。

## 主要模块

- 客户与宠物档案
- 疫苗/驱虫/体检提醒
- 笼位与寄养管理（入住、退房结算、每日护理）
- 员工教练、训练课程、训练订单与课时安排
- 商品库存与销售订单
- 数据看板
