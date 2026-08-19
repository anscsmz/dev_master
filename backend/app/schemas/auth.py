"""鉴权相关 Pydantic 模型（请求体 / 响应体）。"""
from __future__ import annotations

from pydantic import BaseModel, Field


class LoginIn(BaseModel):
    """登录请求体（application/x-www-form-urlencoded 也可，字段一致）。"""

    username: str = Field(..., min_length=1, description="登录名")
    password: str = Field(..., min_length=1, description="密码")


class RegisterIn(BaseModel):
    """注册请求体：默认角色「内容编辑」（决策 D2）。"""

    username: str = Field(..., min_length=3, max_length=32, description="登录名")
    password: str = Field(..., min_length=6, max_length=128, description="密码（≥6 位）")
    name: str | None = Field(None, description="姓名")
    nickname: str | None = Field(None, description="昵称")
    email: str | None = Field(None, description="邮箱")
    phone: str | None = Field(None, description="手机")


class TokenOut(BaseModel):
    """令牌响应：访问令牌 + 刷新令牌。"""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshIn(BaseModel):
    """刷新令牌请求体。"""

    refresh_token: str


class ProfileOut(BaseModel):
    """当前用户资料响应。"""

    id: int
    username: str
    name: str | None
    nickname: str | None
    email: str | None
    phone: str | None
    gender: str
    position: str | None
    role: str
    role_permissions: list


class ProfileUpdate(BaseModel):
    """资料更新请求体（仅允许修改部分字段）。"""

    nickname: str | None = None
    email: str | None = None
    phone: str | None = None


class PasswordUpdate(BaseModel):
    """修改密码请求体。"""

    old_password: str = Field(..., min_length=1, description="原密码")
    new_password: str = Field(..., min_length=6, max_length=128, description="新密码（≥6 位）")
