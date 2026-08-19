"""应用入口：创建 FastAPI 应用、挂载路由、CORS、静态托管、SPA fallback、异常处理器。

架构（见实施方案 §2）：
- /api/public/* ：公开读取 + 提交（无鉴权）。
- /api/admin/*  ：JWT 鉴权 + RBAC。
- /uploads/*     ：静态文件（上传资源）。
- /             ：前台 SPA（static/show/dist/index.html）。
- /admin/*      ：后台 SPA（static/admin/dist/index.html）。
"""
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.core.config import APP_DIR, CORS_ORIGINS_LIST, UPLOAD_PATH
from app.exceptions import register_exception_handlers
from app.routers import admin, auth, cms, m4, public, system

# 创建应用实例
app = FastAPI(
    title="TP全屋家居网站 API",
    description="企业家居官网展示 + 后台管理系统 后端接口（FastAPI）",
    version="0.1.0",
)

# ---------- CORS ----------
# 允许前端开发服务器（Vite）跨域请求；生产填入真实域名。
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS_LIST,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- 统一异常处理器（信封结构）----------
register_exception_handlers(app)

# ---------- 路由挂载 ----------
app.include_router(public.router)   # /api/public
app.include_router(auth.router)     # /api/admin 鉴权
app.include_router(admin.router)    # /api/admin 后台（受保护）
app.include_router(cms.router)      # /api/admin CMS 内容管理（M2）
app.include_router(m4.router)       # /api/admin 预约/简历工单（M4）
app.include_router(system.router)   # /api/admin 系统管理 admins/roles（M5）

# ---------- 静态资源：上传文件 ----------
# 上传目录由 config 预创建；以 /uploads 提供静态访问（见 §4.6 存储抽象）
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_PATH)), name="uploads")

# ---------- 静态资源：前台/后台构建产物（SPA fallback）----------
SHOW_DIR = APP_DIR / "static" / "show"
ADMIN_DIR = APP_DIR / "static" / "admin"


@app.get("/")
def root():
    """根路径：优先返回前台 SPA（实施方案 §2：/ → show/dist）；未构建时回退 API 健康检查。"""
    index = SHOW_DIR / "index.html"
    if index.exists():
        return FileResponse(str(index))
    return {"code": 0, "message": "ok", "data": {"service": "tp-home-backend"}}


@app.get("/{full_path:path}")
def spa_fallback(full_path: str):
    """SPA fallback：非 /api 路径返回对应 SPA 的 index.html。

    - /admin/* 返回后台 dist 的 index.html；
    - 其它返回前台 dist 的 index.html。
    前端尚未构建时返回 404（执行 M1 前端阶段后生效）。
    """
    # /api、/uploads、/docs、/openapi.json 由前置路由/挂载处理，未命中时统一 404
    if (full_path.startswith("api") or full_path.startswith("uploads")
            or full_path.startswith("docs") or full_path == "openapi.json"):
        raise HTTPException(status_code=404, detail="接口不存在")
    # 后台路径使用后台 SPA，其余使用前台 SPA
    index = ADMIN_DIR / "index.html" if full_path.startswith("admin") else SHOW_DIR / "index.html"
    if index.exists():
        return FileResponse(str(index))
    raise HTTPException(status_code=404, detail="前端尚未构建（请先执行 M1 前端阶段）")
