"""分页依赖：对 SQLAlchemy Query 进行分页并包装为信封。

说明：M1 阶段尚未调用（列表接口在 M2 实现）。后续使用时建议将 ORM 结果
转换为对应 Pydantic Schema 再返回，以保证 JSON 序列化与字段裁剪。
"""
from __future__ import annotations

from sqlalchemy import func

from app.schemas.common import Envelope, Page


def paginate(query, page: int = 1, size: int = 20) -> Envelope:
    """对查询进行分页，返回信封 Page。

    :param query: 已构造过滤条件的 SQLAlchemy Query。
    :param page:  页码（从 1 开始）。
    :param size:  每页条数。
    """
    total = query.with_entities(func.count()).scalar() or 0
    items = query.limit(size).offset((max(page, 1) - 1) * size).all()
    return Envelope(code=0, message="ok", data=Page(page=page, size=size, total=total, items=items))
