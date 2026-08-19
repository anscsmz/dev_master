"""路由包：集中导出各路由模块。"""
from __future__ import annotations

from app.routers import admin, auth, public

__all__ = ["auth", "public", "admin"]
