"""配置模块：从 .env 读取所有运行时配置。

功能说明：
- 使用 pydantic-settings 的 BaseSettings 自动加载 backend/.env。
- 提供全局配置单例 `settings`，供各模块直接引用。
- 预计算若干目录绝对路径（后端根目录、应用目录、上传目录、数据库目录），
  避免相对路径在不同启动目录下出错。
"""
from __future__ import annotations

import os
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# 后端根目录：本文件位于 backend/app/core/config.py，向上两级即 backend/
BACKEND_DIR = Path(__file__).resolve().parents[2]
# 应用目录：backend/app/
APP_DIR = BACKEND_DIR / "app"
# 数据库文件目录：backend/app/data/（与 DATABASE_URL 中 ./app/app.db 对应）
DATA_DIR = APP_DIR / "data"


class Settings(BaseSettings):
    """全局配置模型，字段与 .env.example 一一对应。

    字段说明：
    - DB_DRIVER                  : 数据库驱动，sqlite(开发) / postgres(生产)
    - DATABASE_URL               : 数据库连接串（SQLite 为 sqlite:/// 路径）
    - JWT_SECRET / JWT_ALGORITHM : JWT 签名密钥与算法
    - ACCESS_TOKEN_EXPIRE_MINUTES: 访问令牌有效期（分钟）
    - REFRESH_TOKEN_EXPIRE_DAYS  : 刷新令牌有效期（天）
    - UPLOAD_DIR                 : 上传文件目录（相对 backend）
    - CORS_ORIGINS               : 允许跨域来源（逗号分隔）
    - REGISTER_RATE_LIMIT_ENABLED: 注册限频开关（决策 D2）
    """

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ---------- 数据库 ----------
    DB_DRIVER: str = "sqlite"
    DATABASE_URL: str = "sqlite:///./app/app.db"

    # ---------- JWT ----------
    JWT_SECRET: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # ---------- 文件存储 ----------
    UPLOAD_DIR: str = "./app/uploads"

    # ---------- 跨域 ----------
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:5174"

    # ---------- 注册安全（决策 D2）----------
    REGISTER_RATE_LIMIT_ENABLED: bool = False


# 全局配置单例
settings = Settings()

# 上传目录绝对路径：将相对 ./app/uploads 解析为绝对路径并预创建
if settings.UPLOAD_DIR.startswith("./"):
    UPLOAD_PATH = (BACKEND_DIR / settings.UPLOAD_DIR[2:]).resolve()
else:
    UPLOAD_PATH = Path(settings.UPLOAD_DIR).resolve()
try:
    UPLOAD_PATH.mkdir(parents=True, exist_ok=True)
except Exception:
    # 目录创建失败不应阻断启动，运行到写入时再报错
    pass

# 跨域来源解析为列表，供 main.py 使用
CORS_ORIGINS_LIST = [o.strip() for o in settings.CORS_ORIGINS.split(",") if o.strip()]
