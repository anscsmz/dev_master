"""安全模块：密码哈希、JWT 双令牌签发/校验、注册限频。

功能说明：
- 密码使用 passlib 的 bcrypt 进行单向哈希（不可逆），存储于 admin_users.password_hash。
- JWT 双令牌：access（短期，接口鉴权）/ refresh（长期，换发 access）。
- 注册限频（决策 D2）：基于「IP + 账号」的内存计数，受 REGISTER_RATE_LIMIT_ENABLED 开关控制。
"""
from __future__ import annotations

import time
from collections import defaultdict
from typing import Any

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

# bcrypt 哈希上下文；deprecated="auto" 兼容历史算法
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """对明文密码进行 bcrypt 哈希，返回可存储的哈希串。"""
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    """校验明文密码与存储哈希是否匹配。"""
    return pwd_context.verify(plain, hashed)


def _create_token(
    data: dict,
    expires_delta_minutes: int | None = None,
    expires_delta_days: int | None = None,
) -> str:
    """内部工具：生成 JWT。

    data 至少包含 sub（用户标识）；exp 由有效期推导。
    """
    to_encode = data.copy()
    now = int(time.time())
    if expires_delta_days is not None:
        exp = now + expires_delta_days * 86400
    elif expires_delta_minutes is not None:
        exp = now + expires_delta_minutes * 60
    else:
        exp = now + settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    to_encode["exp"] = exp
    return jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def create_access_token(sub: str, role: str, username: str) -> str:
    """签发访问令牌（access），有效期 ACCESS_TOKEN_EXPIRE_MINUTES。"""
    return _create_token(
        {"sub": sub, "role": role, "username": username},
        expires_delta_minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES,
    )


def create_refresh_token(sub: str) -> str:
    """签发刷新令牌（refresh），有效期 REFRESH_TOKEN_EXPIRE_DAYS。"""
    return _create_token({"sub": sub}, expires_delta_days=settings.REFRESH_TOKEN_EXPIRE_DAYS)


def decode_token(token: str) -> dict[str, Any] | None:
    """解码并校验 JWT；失败（过期/签名错误）返回 None。"""
    try:
        return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
    except JWTError:
        return None


# ---------- 注册限频（决策 D2）----------
# 内存计数器：key=(ip, account) -> 命中时间戳列表
_rate_limit_store: dict[tuple[str, str], list[float]] = defaultdict(list)
_RATE_WINDOW = 60  # 限频窗口（秒）
_RATE_MAX = 5      # 窗口内最大尝试次数


def check_register_rate_limit(ip: str, account: str) -> bool:
    """检查注册是否超限。

    返回 True=允许；False=被限流。
    仅当 REGISTER_RATE_LIMIT_ENABLED 为 True 时生效；关闭时直接放行（便于演示）。
    """
    if not settings.REGISTER_RATE_LIMIT_ENABLED:
        return True
    key = (ip, account)
    now = time.time()
    # 清理窗口外的历史记录
    _rate_limit_store[key] = [t for t in _rate_limit_store[key] if now - t < _RATE_WINDOW]
    if len(_rate_limit_store[key]) >= _RATE_MAX:
        return False
    _rate_limit_store[key].append(now)
    return True
