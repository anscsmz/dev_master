"""M5 系统管理 Pydantic 模型：管理员 / 角色权限。"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

# 全部可用权限点（开发技术文档附录 B 10 组 + site:write）
PERM_POINTS: list[str] = [
    "banner:read", "banner:write",
    "product:read", "product:write",
    "case:read", "case:write",
    "news:read", "news:write",
    "site:write",
    "appt:read", "appt:write",
    "job:read", "job:write",
    "resume:read", "resume:write",
]


class AdminCreate(BaseModel):
    """新建管理员。"""

    username: str = Field(..., min_length=3, max_length=32, description="登录名")
    password: str = Field(..., min_length=6, max_length=128, description="密码（≥6 位）")
    name: str | None = Field(None, max_length=32, description="姓名")
    nickname: str | None = Field(None, max_length=32, description="昵称")
    phone: str | None = Field(None, max_length=20, description="手机")
    email: str | None = Field(None, max_length=128, description="邮箱")
    role_id: int = Field(..., description="角色 id")


class AdminUpdate(BaseModel):
    """管理员更新（启用/禁用、改角色）。"""

    is_activate: bool | None = Field(None, description="启用/禁用")
    role_id: int | None = Field(None, description="角色 id")


class RoleUpdate(BaseModel):
    """角色权限点更新。"""

    permissions: list[str] | None = Field(None, description="权限点数组，['*'] 表示全部")


class AdminOut(BaseModel):
    """管理员列表项。"""

    id: int
    username: str
    name: str | None = None
    nickname: str | None = None
    phone: str | None = None
    email: str | None = None
    position: str | None = None
    role_id: int | None = None
    role_name: str | None = None
    department_name: str | None = None
    is_activate: bool = True
    created_at: str | None = None
    created_date: datetime | None = None


class RoleOut(BaseModel):
    """角色列表项。"""

    id: int
    name: str
    permissions: list = []
    created_at: str | None = None
