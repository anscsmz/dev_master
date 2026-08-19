"""后台管理员账号表（系统类）：登录鉴权与组织归属。

字段（v1.1 重构）：用户名/姓名/昵称/手机号/邮箱/性别/岗位/部门/角色。
- password_hash：bcrypt 哈希（登录必需）。
- 启用/禁用由统一审计列 is_activate 承担（原 status 已移除）。
- 外键：role_id RESTRICT（删除角色前需先解绑用户）；department_id SET NULL（删部门仅解除归属）。
唯一：username。CHECK：gender ∈ {male,female,unknown}。
"""
from __future__ import annotations

from sqlalchemy import Integer, CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import AuditMixin
from app.models.enums import GENDERS, GENDER_UNKNOWN


class AdminUser(AuditMixin):
    """管理员实体：后台登录账号。"""

    __tablename__ = "admin_users"

    # 主键
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # 登录名（唯一）
    username: Mapped[str] = mapped_column(String(32), nullable=False, unique=True, comment="用户名（登录名）")
    # bcrypt 密码哈希
    password_hash: Mapped[str] = mapped_column(String(128), nullable=False, comment="bcrypt 密码哈希")
    # 姓名
    name: Mapped[str | None] = mapped_column(String(32), comment="姓名")
    # 昵称
    nickname: Mapped[str | None] = mapped_column(String(32), comment="昵称")
    # 手机号
    phone: Mapped[str | None] = mapped_column(String(20), comment="手机号")
    # 邮箱
    email: Mapped[str | None] = mapped_column(String(128), comment="邮箱")
    # 性别（默认 unknown）
    gender: Mapped[str] = mapped_column(String(8), nullable=False, default=GENDER_UNKNOWN, comment="性别 male/female/unknown")
    # 岗位
    position: Mapped[str | None] = mapped_column(String(64), comment="岗位")
    # 归属部门（删除部门时置 NULL）
    department_id: Mapped[int | None] = mapped_column(
        ForeignKey("departments.id", ondelete="SET NULL"),
        nullable=True,
        comment="部门编号（归属部门）",
    )
    # 角色（删除角色被 RESTRICT 拦截）
    role_id: Mapped[int] = mapped_column(
        ForeignKey("roles.id", ondelete="RESTRICT"),
        nullable=False,
        comment="角色编号",
    )

    # 性别取值约束
    __table_args__ = (
        CheckConstraint(f"gender IN {GENDERS}", name="ck_admin_users_gender"),
    )
