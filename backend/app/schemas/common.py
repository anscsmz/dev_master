"""统一响应与分页模型。

所有接口响应统一为信封：{ "code": int, "message": str, "data": any }
- 成功：code=0。
- 列表分页：data = { page, size, total, items }。

前端约定按 code 判断成功（0）或失败（非 0），并从 data 解包业务数据。
"""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel


class Envelope(BaseModel):
    """统一响应信封（泛型 data 用 Any 以兼容任意业务结构）。"""

    code: int = 0
    message: str = "ok"
    data: Any = None


class Page(BaseModel):
    """分页结构。"""

    page: int
    size: int
    total: int
    items: list = []


def ok(data: Any = None, message: str = "ok") -> Envelope:
    """构造成功信封。"""
    return Envelope(code=0, message=message, data=data)


def page(items: list, total: int, page: int, size: int) -> Envelope:
    """构造分页信封。"""
    return Envelope(code=0, message="ok", data=Page(page=page, size=size, total=total, items=items))
