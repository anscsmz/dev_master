"""站点内容表（分类/配置类）：关于/品牌/历程/联系 等键值内容。

key 唯一，取值 about/brand/history/contact（见 enums.SITE_KEYS）。
value 为结构化 JSON：about={summary,image}；brand={slogan,story}；
history=[{year,event}]；contact={address,hotline,email,map_embed}。
"""
from __future__ import annotations

from sqlalchemy import Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import AuditMixin


class SiteContent(AuditMixin):
    """站点内容实体：键值结构，承载关于/品牌/历程/联系等页面内容。"""

    __tablename__ = "site_contents"

    # 主键
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # 内容键（唯一）
    key: Mapped[str] = mapped_column(String(32), nullable=False, unique=True, comment="键 about/brand/history/contact")
    # 结构化内容（JSON）
    value: Mapped[dict | None] = mapped_column(JSON, comment="结构化内容 JSON")
