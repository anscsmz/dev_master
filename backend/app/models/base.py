"""审计列混合类：所有 15 张表统一继承。

⚠️ 关键语义（数据库设计文档 §1.4，命名与业界相反，务必注意）：
- created_at / updated_at 存“人”（创建人 / 修改人的「用户名文本」），【不是时间】。
- created_date / updated_date 存时间（TIMESTAMPTZ，UTC）。
- is_activate：启用/禁用总开关（软删除），true=激活，覆盖原各表 enabled / 后台 status。
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class AuditMixin(Base):
    """统一审计列混合。

    提供 is_activate / created_at / created_date / updated_at / updated_date 五列。
    created_date 默认当前 UTC 时间；updated_date 在更新时自动刷新。
    created_at / updated_at 由业务层（Service/路由）写入操作人用户名。

    注意：声明 __abstract__ = True，使其作为“抽象混合”仅向子类贡献列，
    自身不生成数据表（否则 SQLAlchemy 会尝试为 AuditMixin 建表而报错）。
    """

    __abstract__ = True

    # 启用/禁用总开关（默认激活）
    is_activate: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False, comment="启用/禁用总开关 true=激活"
    )

    # 创建人（用户名文本，非时间）
    created_at: Mapped[str | None] = mapped_column(
        String(64), nullable=True, comment="创建人（用户名文本）"
    )
    # 创建时间（UTC）
    created_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, comment="创建时间(UTC)"
    )
    # 修改人（用户名文本，非时间）
    updated_at: Mapped[str | None] = mapped_column(
        String(64), nullable=True, comment="修改人（用户名文本）"
    )
    # 修改时间（UTC），更新时自动刷新
    updated_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
        comment="修改时间(UTC)",
    )
