"""TP全屋家居网站 后端应用包。

本包为 FastAPI 后端根包，包含：
- core/      ：配置、数据库、安全、存储等基础设施
- models/    ：SQLAlchemy ORM 实体（15 张表）
- schemas/   ：Pydantic 请求/响应模型
- deps/      ：依赖注入（数据库会话、当前用户、RBAC、分页）
- routers/   ：路由（公开 public / 后台 admin / 鉴权 auth）
- services/  ：业务逻辑
- main.py    ：应用入口（创建 app、挂载路由、静态托管、SPA fallback）

编码约定：所有对外响应统一使用「信封」结构 {code, data, message}（见 app/schemas/common.py）。
"""
