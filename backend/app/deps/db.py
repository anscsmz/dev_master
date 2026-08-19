"""数据库依赖再导出：便于路由统一 `from app.deps.db import get_db`。"""
from __future__ import annotations

from app.core.database import get_db

__all__ = ["get_db"]
