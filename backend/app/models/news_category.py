"""新闻类别表（分类/配置类）：企业新闻 / 行业资讯。

被 news.category_id 引用（RESTRICT）。唯一：name。
"""
from __future__ import annotations

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import AuditMixin


class NewsCategory(AuditMixin):
    """新闻类别实体。"""

    __tablename__ = "news_categories"

    # 主键
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # 类别名称（唯一）
    name: Mapped[str] = mapped_column(String(32), nullable=False, unique=True, comment="类别名（企业新闻/行业资讯）")
