"""鉴权依赖：解析 JWT、加载当前用户、校验权限点（RBAC）。

- get_current_user：解析 Authorization: Bearer <access>，失败抛 401（业务码 1001）。
- require_perm(point)：依赖工厂，校验当前用户角色权限点是否含 point 或 '*'，缺权抛 403（1003）。
"""
from __future__ import annotations

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_token
from app.models.admin_user import AdminUser
from app.models.role import Role

# Bearer 提取器（auto_error=False 以便自定义 401 文案）
bearer = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> AdminUser:
    """解析访问令牌并返回当前管理员；失败或账号禁用抛 401。"""
    if credentials is None or not credentials.credentials:
        raise HTTPException(status_code=401, detail="未提供认证令牌")
    payload = decode_token(credentials.credentials)
    if payload is None:
        raise HTTPException(status_code=401, detail="令牌无效或已过期")
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(status_code=401, detail="令牌无效")
    user = db.get(AdminUser, int(user_id))
    if user is None or not user.is_activate:
        raise HTTPException(status_code=401, detail="账号不存在或已被禁用")
    return user


def require_perm(point: str):
    """权限校验依赖工厂。

    :param point: 所需权限点（如 'product:write'）。
    :return: 依赖函数，校验通过返回当前用户，否则抛 403。
    """

    def _dep(user: AdminUser = Depends(get_current_user), db: Session = Depends(get_db)) -> AdminUser:
        role = db.get(Role, user.role_id)
        perms = role.permissions if (role and role.permissions) else []
        if "*" in perms or point in perms:
            return user
        raise HTTPException(status_code=403, detail="无权限执行该操作")

    return _dep
