# 🛠️ 企业级 IT 工单报修系统 (IT Ticket System)

基于 FastAPI + Streamlit + SQLite 开发的轻量级内部工单流转系统。

## ✨ 核心功能
- **多角色权限控制 (RBAC)**：区分普通员工与IT管理员权限。
- **安全鉴权 (JWT)**：采用 JWT Token 无状态认证，密码使用 bcrypt 哈希加密存储。
- **业务闭环**：员工一键报修 -> 管理员查看列表 -> 管理员接单/结单。

## 🚀 技术栈
- 后端：FastAPI, SQLAlchemy, PyJWT, Passlib
- 前端：Streamlit
- 数据库：SQLite

## 💻 如何运行
1. 安装依赖：`pip install fastapi uvicorn sqlalchemy pyjwt passlib streamlit requests bcrypt`
2. 启动后端：`uvicorn backend:app --reload`
3. 启动前端：`streamlit run frontend.py`