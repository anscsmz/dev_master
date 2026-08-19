"""鉴权路由：登录 / 注册 / 刷新令牌 / 个人资料 / 修改密码。

路径前缀：/api/admin
- login/register/refresh：无需鉴权（公开注册为决策 D2，默认角色「内容编辑」）。
- profile/password：需 Bearer 访问令牌。
- 注册限频由 REGISTER_RATE_LIMIT_ENABLED 控制（IP+账号维度，默认关闭）。
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import (
    check_register_rate_limit,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.deps.auth import get_current_user
from app.models.admin_user import AdminUser
from app.models.role import Role
from app.schemas.auth import (
    PasswordUpdate,
    ProfileOut,
    ProfileUpdate,
    RefreshIn,
    RegisterIn,
    TokenOut,
)
from app.schemas.common import Envelope

router = APIRouter(prefix="/api/admin", tags=["鉴权"])


def _role_name(db: Session, role_id: int | None) -> str:
    """根据角色 id 取角色名（不存在返回空串）。"""
    if role_id is None:
        return ""
    role = db.get(Role, role_id)
    return role.name if role else ""


def _role_permissions(db: Session, role_id: int | None) -> list:
    """根据角色 id 取权限点列表。"""
    if role_id is None:
        return []
    role = db.get(Role, role_id)
    return role.permissions if (role and role.permissions) else []


def _issue_tokens(db: Session, user: AdminUser) -> TokenOut:
    """为指定用户签发 access + refresh 令牌。"""
    role_name = _role_name(db, user.role_id)
    access = create_access_token(str(user.id), role_name, user.username)
    refresh = create_refresh_token(str(user.id))
    return TokenOut(access_token=access, refresh_token=refresh)


@router.post("/login", response_model=Envelope)
def login(
    username: str = Form(..., description="登录名"),
    password: str = Form(..., description="密码"),
    request: Request = None,
    db: Session = Depends(get_db),
):
    """管理员登录：校验用户名/密码，成功签发双令牌。

    说明：按开发技术文档设计，登录接口使用 application/x-www-form-urlencoded
    （表单字段），故参数用 Form(...) 接收，而非 JSON 请求体。
    """
    user = db.query(AdminUser).filter(AdminUser.username == username).first()
    if user is None or not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    if not user.is_activate:
        raise HTTPException(status_code=403, detail="账号已被禁用")
    return Envelope(code=0, message="ok", data=_issue_tokens(db, user))


@router.post("/register", response_model=Envelope)
def register(body: RegisterIn, request: Request, db: Session = Depends(get_db)):
    """公开注册：默认角色「内容编辑」，限频受开关控制（决策 D2）。"""
    # 限频检查（IP + 账号维度）
    client_ip = request.client.host if request.client else "unknown"
    if not check_register_rate_limit(client_ip, body.username):
        raise HTTPException(status_code=429, detail="注册过于频繁，请稍后再试")
    # 用户名唯一性
    if db.query(AdminUser).filter(AdminUser.username == body.username).first():
        raise HTTPException(status_code=409, detail="用户名已存在")
    # 默认角色：内容编辑（不存在则取首个角色兜底）
    role = db.query(Role).filter(Role.name == "内容编辑").first() or db.query(Role).first()
    user = AdminUser(
        username=body.username,
        password_hash=hash_password(body.password),
        name=body.name,
        nickname=body.nickname,
        email=body.email,
        phone=body.phone,
        role_id=role.id if role else None,
        is_activate=True,
        created_at="system",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return Envelope(code=0, message="ok", data=_issue_tokens(db, user))


@router.post("/refresh", response_model=Envelope)
def refresh(body: RefreshIn, db: Session = Depends(get_db)):
    """用刷新令牌换发新的访问令牌（refresh 不变）。"""
    payload = decode_token(body.refresh_token)
    if payload is None:
        raise HTTPException(status_code=401, detail="刷新令牌无效或已过期")
    user_id = payload.get("sub")
    user = db.get(AdminUser, int(user_id)) if user_id else None
    if user is None or not user.is_activate:
        raise HTTPException(status_code=401, detail="账号不存在或已被禁用")
    # 仅重签 access，refresh 沿用原值
    access = create_access_token(str(user.id), _role_name(db, user.role_id), user.username)
    return Envelope(code=0, message="ok", data=TokenOut(access_token=access, refresh_token=body.refresh_token))


@router.get("/profile", response_model=Envelope)
def get_profile(user: AdminUser = Depends(get_current_user), db: Session = Depends(get_db)):
    """获取当前登录用户资料。"""
    return Envelope(code=0, message="ok", data=ProfileOut(
        id=user.id, username=user.username, name=user.name, nickname=user.nickname,
        email=user.email, phone=user.phone, gender=user.gender, position=user.position,
        role=_role_name(db, user.role_id),
        role_permissions=_role_permissions(db, user.role_id),
    ))


@router.put("/profile", response_model=Envelope)
def update_profile(
    body: ProfileUpdate,
    user: AdminUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """更新当前用户资料（昵称/邮箱/手机）。"""
    if body.nickname is not None:
        user.nickname = body.nickname
    if body.email is not None:
        user.email = body.email
    if body.phone is not None:
        user.phone = body.phone
    user.updated_at = user.username  # 修改人=当前用户
    db.commit()
    db.refresh(user)
    return Envelope(code=0, message="ok", data=ProfileOut(
        id=user.id, username=user.username, name=user.name, nickname=user.nickname,
        email=user.email, phone=user.phone, gender=user.gender, position=user.position,
        role=_role_name(db, user.role_id),
        role_permissions=_role_permissions(db, user.role_id),
    ))


@router.put("/password", response_model=Envelope)
def change_password(
    body: PasswordUpdate,
    user: AdminUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """修改密码：校验原密码，更新为 bcrypt 新哈希。"""
    if not verify_password(body.old_password, user.password_hash):
        raise HTTPException(status_code=400, detail="原密码错误")
    user.password_hash = hash_password(body.new_password)
    user.updated_at = user.username
    db.commit()
    return Envelope(code=0, message="ok", data=None)
