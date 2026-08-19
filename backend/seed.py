"""种子数据脚本：初始化部门/角色/管理员(admin:123456)/系列/空间/类别/站点内容。

用途：开发期与演示环境一键初始化基础数据。
运行（在 backend 目录，激活 venv 后）：
    python seed.py

说明：
- 先 create_all 建表（开发期；生产请用 Alembic）。
- 审计列 created_at/updated_at 填 "system"，created_date/updated_date 取当前时间。
- 密码 123456 以 bcrypt 哈希写入（上线前务必修改）。
"""
from __future__ import annotations

from app.core.database import Base, SessionLocal, engine
from app.core.security import hash_password
from app.models import (
    AdminUser,
    Department,
    JobCategory,
    NewsCategory,
    ProductSeries,
    Role,
    SiteContent,
    Space,
)
from app.models.enums import SITE_KEYS


def seed() -> None:
    """写入种子数据（幂等：已存在则跳过对应表）。"""
    # 开发期建表（生产环境应使用 Alembic 迁移，禁止 create_all 覆盖）
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # ---------- 部门：总部 + 下属 4 个部门 ----------
        if db.query(Department).count() == 0:
            db.add_all([Department(name=n, created_at="system") for n in ["总部", "市场部", "设计部", "客服部", "人事部"]])
            db.commit()
            # 设置子部门 parent_id 指向总部
            hq = db.query(Department).filter(Department.name == "总部").first()
            for d in db.query(Department).filter(Department.name != "总部").all():
                d.parent_id = hq.id
            db.commit()

        # ---------- 角色与权限点（见开发技术文档附录 B）----------
        if db.query(Role).count() == 0:
            roles = [
                Role(name="超级管理员", permissions=["*"], created_at="system"),
                Role(name="内容编辑", permissions=[
                    "banner:read", "banner:write", "product:read", "product:write",
                    "case:read", "case:write", "news:read", "news:write", "site:write",
                ], created_at="system"),
                Role(name="客服", permissions=["appt:read", "appt:write"], created_at="system"),
                Role(name="招聘专员", permissions=[
                    "job:read", "job:write", "resume:read", "resume:write",
                ], created_at="system"),
            ]
            db.add_all(roles)
            db.commit()

        # ---------- 管理员 admin / 123456（超级管理员）----------
        if db.query(AdminUser).count() == 0:
            admin_role = db.query(Role).filter(Role.name == "超级管理员").first()
            hq = db.query(Department).filter(Department.name == "总部").first()
            admin = AdminUser(
                username="admin",
                password_hash=hash_password("123456"),
                name="系统管理员",
                nickname="管理员",
                phone="13800000000",
                email="admin@tphome.cn",
                gender="unknown",
                position="IT管理员",
                department_id=hq.id if hq else None,
                role_id=admin_role.id if admin_role else None,
                is_activate=True,
                created_at="system",
            )
            db.add(admin)
            db.commit()

        # ---------- 风格系列 ----------
        if db.query(ProductSeries).count() == 0:
            db.add_all([ProductSeries(name=n, created_at="system")
                        for n in ["现代简约", "轻奢", "新中式", "北欧", "工业风", "胡桃禮"]])
            db.commit()

        # ---------- 空间维度 ----------
        if db.query(Space).count() == 0:
            db.add_all([Space(name=n, created_at="system")
                        for n in ["客厅", "卧室", "餐厅", "书房", "儿童房", "全屋定制"]])
            db.commit()

        # ---------- 新闻 / 招聘 类别 ----------
        if db.query(NewsCategory).count() == 0:
            db.add_all([NewsCategory(name=n, created_at="system") for n in ["企业新闻", "行业资讯"]])
            db.commit()
        if db.query(JobCategory).count() == 0:
            db.add_all([JobCategory(name=n, created_at="system") for n in ["社会招聘", "校园招聘"]])
            db.commit()

        # ---------- 站点内容占位 JSON ----------
        if db.query(SiteContent).count() == 0:
            placeholders = {
                "about": {"summary": "", "image": ""},
                "brand": {"slogan": "", "story": ""},
                "history": [],
                "contact": {"address": "", "hotline": "", "email": "", "map_embed": ""},
            }
            db.add_all([SiteContent(key=k, value=placeholders[k], created_at="system") for k in SITE_KEYS])
            db.commit()

        print("✅ 种子数据写入完成。默认管理员：admin / 123456")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
