"""模型包：集中导入所有 ORM 实体。

作用：本模块导入时会注册全部 15 张表到 Base.metadata，
供 database.py 的 create_all（开发期建表）与 seed.py（写种子）使用。
"""
from __future__ import annotations

from app.models.base import AuditMixin
from app.models.appointment import Appointment
from app.models.banner import Banner
from app.models.case import Case
from app.models.department import Department
from app.models.job import Job
from app.models.job_category import JobCategory
from app.models.admin_user import AdminUser
from app.models.news import News
from app.models.news_category import NewsCategory
from app.models.product import Product
from app.models.product_series import ProductSeries
from app.models.resume import Resume
from app.models.role import Role
from app.models.site_content import SiteContent
from app.models.space import Space

# 方便通过 `from app.models import Product` 直接引用
__all__ = [
    "AuditMixin",
    "Department", "Role", "AdminUser", "ProductSeries", "Space",
    "Product", "Case", "NewsCategory", "News", "JobCategory", "Job",
    "Banner", "SiteContent", "Appointment", "Resume",
]
