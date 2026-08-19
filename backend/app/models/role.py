"""角色权限表（系统类）：存储角色名与权限点数组。

权限点字典见「开发技术文档附录 B」；permissions 为 JSON 数组，['*'] 表示全部权限。
唯一：name。
"""
from __future__ import annotations

from sqlalchemy import JSON, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import AuditMixin


class Role(AuditMixin):
    """角色实体：绑定一组权限点。"""

    __tablename__ = "roles"

    # 主键
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # 角色名称（唯一）
    name: Mapped[str] = mapped_column(String(32), nullable=False, unique=True, comment="角色名（超级管理员/内容编辑/客服/招聘专员）")
    # 权限点数组：['*'] 表示全部
    permissions: Mapped[list | None] = mapped_column(JSON, comment="权限点数组，['*'] 表示全部")
