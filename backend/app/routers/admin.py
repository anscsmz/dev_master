"""后台路由（需鉴权）：M1 仅放一个受保护示例 /me。

完整 CMS（Banner/产品/案例/新闻/招聘/关于/预约/简历/系统）在 M2 实现。
路径前缀：/api/admin
"""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.deps.auth import get_current_user
from app.models.admin_user import AdminUser
from app.models.role import Role
from app.schemas.common import Envelope

router = APIRouter(prefix="/api/admin", tags=["后台"])


@router.get("/me", response_model=Envelope)
def me(user: AdminUser = Depends(get_current_user), db: Session = Depends(get_db)):
    """返回当前登录用户信息（含角色与权限点），供后台初始化与权限判断使用。"""
    role = db.get(Role, user.role_id)
    return Envelope(code=0, message="ok", data={
        "id": user.id,
        "username": user.username,
        "name": user.name,
        "nickname": user.nickname,
        "role": role.name if role else None,
        "permissions": role.permissions if (role and role.permissions) else [],
    })
