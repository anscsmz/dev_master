"""数据库模块：创建引擎、会话工厂与声明基类。

功能说明：
- 依据 settings.DB_DRIVER 选择 SQLite 或 PostgreSQL，ORM 屏蔽方言差异（见数据库设计文档 §1.2）。
- SQLite 需设置 check_same_thread=False（FastAPI 多线程）并开启外键约束（PRAGMA foreign_keys=ON，
  见数据库设计文档 §4.2 SQLite 变体说明：SQLite 默认不强制外键）。
- Base 为所有 ORM 实体的声明基类；get_db 为 FastAPI 依赖，提供请求级数据库会话。
"""
from __future__ import annotations

import sqlite3
from collections.abc import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import DATA_DIR, settings


class Base(DeclarativeBase):
    """所有 ORM 实体的声明基类。

    说明：所有表统一包含审计列（is_activate/created_at/created_date/updated_at/updated_date），
    由 app/models/base.py 的 AuditMixin 统一提供；本基类仅负责声明映射元信息。
    """
    pass


def _build_engine():
    """根据数据库驱动构建引擎。

    - sqlite：将相对 ./app/app.db 解析为 backend/app/data/app.db 绝对路径；
      关闭同线程检查，连接时开启外键约束。
    - postgres：直连 DATABASE_URL（需安装 psycopg 驱动），开启连接健康探测。
    """
    url = settings.DATABASE_URL
    if settings.DB_DRIVER == "sqlite":
        # 处理相对路径：约定 sqlite:///./app/... 中的首个 app/ 段映射到 backend/app/data 目录。
        # 例：sqlite:///./app/app.db -> backend/app/data/app.db
        if url.startswith("sqlite:///./"):
            rel = url[len("sqlite:///./"):]  # 去掉协议前缀，如 "app/app.db"
            if rel.startswith("app/"):  # 首个 app/ 段指向数据目录
                rel = rel[len("app/"):]  # 余下 "app.db"
            db_file = DATA_DIR / rel  # backend/app/data/app.db
            db_file.parent.mkdir(parents=True, exist_ok=True)  # 确保 DB 文件父目录存在
            url = f"sqlite:///{db_file.as_posix()}"
        engine = create_engine(
            url,
            connect_args={"check_same_thread": False},
            future=True,
        )

        # 每次新建连接时开启外键约束（SQLite 默认关闭）
        @event.listens_for(Engine, "connect")
        def _fk_pragma(dbapi_con, con_record):  # noqa: ANN001
            if isinstance(dbapi_con, sqlite3.Connection):
                cursor = dbapi_con.cursor()
                cursor.execute("PRAGMA foreign_keys=ON")
                cursor.close()
    else:
        engine = create_engine(url, future=True, pool_pre_ping=True)
    return engine


# 全局引擎与会话工厂
engine = _build_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def get_db() -> Generator[Session, None, None]:
    """FastAPI 依赖：为每个请求提供独立数据库会话，结束自动关闭。"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
