"""存储抽象模块：统一文件落盘接口，预留云存储扩展。

功能说明：
- StorageProtocol：抽象接口（保存 / 生成访问 URL）。
- LocalStorage  ：本地磁盘实现，写入 uploads/{sub}/uuid.ext，返回 /uploads/... URL。
- get_storage() ：工厂，当前返回本地实现；未来可据配置切换 OSS/COS（见实施方案 §4.6）。
"""
from __future__ import annotations

import os
import uuid
from abc import ABC, abstractmethod
from pathlib import Path

from app.core.config import UPLOAD_PATH


class StorageProtocol(ABC):
    """存储抽象接口，便于后续替换云存储而不动业务代码。"""

    @abstractmethod
    def save(self, sub: str, filename: str, content: bytes) -> str:
        """保存文件，返回可访问的 URL 路径（如 /uploads/resumes/xxx.pdf）。"""
        ...

    @abstractmethod
    def url(self, sub: str, filename: str) -> str:
        """根据子目录与文件名生成访问 URL。"""
        ...


class LocalStorage(StorageProtocol):
    """本地磁盘存储实现（开发期默认）。"""

    def __init__(self, root: Path = UPLOAD_PATH):
        self.root = root

    def save(self, sub: str, filename: str, content: bytes) -> str:
        """保存文件到 uploads/{sub}/，用 uuid 重命名防止重名覆盖，返回访问 URL。"""
        # 仅取文件名避免路径穿越攻击
        safe_name = os.path.basename(filename)
        ext = os.path.splitext(safe_name)[1]
        new_name = f"{uuid.uuid4().hex}{ext}"
        target_dir = self.root / sub
        target_dir.mkdir(parents=True, exist_ok=True)
        (target_dir / new_name).write_bytes(content)
        return self.url(sub, new_name)

    def url(self, sub: str, filename: str) -> str:
        """生成静态访问 URL（由 main.py 的 /uploads 静态挂载提供服务）。"""
        return f"/uploads/{sub}/{filename}"


# 当前存储实例（本地）
_storage = LocalStorage()


def get_storage() -> StorageProtocol:
    """获取存储实例（当前为本地实现）。"""
    return _storage
