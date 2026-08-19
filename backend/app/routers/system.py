"""M5 系统管理路由：管理员 / 角色权限（仅超级管理员，require_perm("*")）。

路径前缀：/api/admin
- GET  /admins           管理员列表（含角色/部门名）
- POST /admins           新建管理员（默认角色由调用方指定）
- PUT  /admins/{id}      启用/禁用、改角色
- GET  /roles            角色 + 权限点列表
- PUT  /roles/{id}       更新角色权限点（['*'] 表示全部）
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import hash_password
from app.deps.auth import require_perm
from app.models.admin_user import AdminUser
from app.models.department import Department
from app.models.role import Role
from app.routers.cms import _get_or_404
from app.schemas.common import Envelope
from app.schemas.system import AdminCreate, AdminOut, AdminUpdate, RoleOut, RoleUpdate

router = APIRouter(prefix="/api/admin", tags=["系统管理"])


def _admin_out(db: Session, u: AdminUser) -> AdminOut:
    role = db.get(Role, u.role_id) if u.role_id else None
    dep = db.get(Department, u.department_id) if u.department_id else None
    return AdminOut(
        id=u.id, username=u.username, name=u.name, nickname=u.nickname,
        phone=u.phone, email=u.email, position=u.position,
        role_id=u.role_id, role_name=role.name if role else None,
        department_name=dep.name if dep else None,
        is_activate=u.is_activate, created_at=u.created_at, created_date=u.created_date,
    )


@router.get("/admins", response_model=Envelope)
def list_admins(
    _user: AdminUser = Depends(require_perm("*")),
    db: Session = Depends(get_db),
):
    """管理员列表（仅超管）。"""
    rows = db.query(AdminUser).order_by(AdminUser.id.asc()).all()
    return Envelope(code=0, message="ok", data=[_admin_out(db, r) for r in rows])


@router.post("/admins", response_model=Envelope)
def create_admin(
    body: AdminCreate,
    user: AdminUser = Depends(require_perm("*")),
    db: Session = Depends(get_db),
):
    """新建管理员（仅超管）。"""
    if db.query(AdminUser).filter(AdminUser.username == body.username).first():
        raise HTTPException(status_code=409, detail="用户名已存在")
    _get_or_404(db, Role, body.role_id)
    obj = AdminUser(
        username=body.username, password_hash=hash_password(body.password),
        name=body.name, nickname=body.nickname, phone=body.phone, email=body.email,
        role_id=body.role_id, is_activate=True, created_at=user.username,
    )
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return Envelope(code=0, message="ok", data=_admin_out(db, obj))


@router.put("/admins/{admin_id}", response_model=Envelope)
def update_admin(
    admin_id: int, body: AdminUpdate,
    user: AdminUser = Depends(require_perm("*")),
    db: Session = Depends(get_db),
):
    """启用/禁用管理员、调整角色（仅超管；不能禁用自己）。"""
    obj = _get_or_404(db, AdminUser, admin_id)
    if body.is_activate is not None:
        if obj.id == user.id and not body.is_activate:
            raise HTTPException(status_code=400, detail="不能禁用当前登录账号")
        obj.is_activate = body.is_activate
    if body.role_id is not None:
        _get_or_404(db, Role, body.role_id)
        obj.role_id = body.role_id
    obj.updated_at = user.username
    db.commit()
    db.refresh(obj)
    return Envelope(code=0, message="ok", data=_admin_out(db, obj))


@router.get("/roles", response_model=Envelope)
def list_roles(
    _user: AdminUser = Depends(require_perm("*")),
    db: Session = Depends(get_db),
):
    """角色 + 权限点列表（仅超管）。"""
    rows = db.query(Role).order_by(Role.id.asc()).all()
    return Envelope(code=0, message="ok", data=[RoleOut(id=r.id, name=r.name, permissions=r.permissions or [], created_at=r.created_at) for r in rows])


@router.put("/roles/{role_id}", response_model=Envelope)
def update_role(
    role_id: int, body: RoleUpdate,
    user: AdminUser = Depends(require_perm("*")),
    db: Session = Depends(get_db),
):
    """更新角色权限点（仅超管）。"""
    obj = _get_or_404(db, Role, role_id)
    if body.permissions is not None:
        obj.permissions = body.permissions
    obj.updated_at = user.username
    db.commit()
    db.refresh(obj)
    return Envelope(code=0, message="ok", data=RoleOut(id=obj.id, name=obj.name, permissions=obj.permissions or [], created_at=obj.created_at))
