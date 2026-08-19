"""依赖注入包。"""
from __future__ import annotations

from app.deps.auth import get_current_user, require_perm
from app.deps.db import get_db
from app.deps.paginate import paginate

__all__ = ["get_db", "get_current_user", "require_perm", "paginate"]
