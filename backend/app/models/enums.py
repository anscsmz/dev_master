"""枚举常量：各 CHECK 约束允许值集中定义，供 ORM 模型与路由复用。

取值与「数据库设计文档 §8.1 枚举字典」严格一致，统一在此维护以避免散落拼写错误。
"""
from __future__ import annotations

# ---------- 管理员性别（admin_users.gender）----------
GENDER_MALE = "male"
GENDER_FEMALE = "female"
GENDER_UNKNOWN = "unknown"
GENDERS = (GENDER_MALE, GENDER_FEMALE, GENDER_UNKNOWN)

# ---------- 预约需求类型（appointments.need_type）----------
NEED_STORE = "到店体验"
NEED_MEASURE = "免费量房"
NEED_CONSULT = "设计咨询"
NEED_CUSTOM = "全屋定制"
NEED_TYPES = (NEED_STORE, NEED_MEASURE, NEED_CONSULT, NEED_CUSTOM)

# ---------- 职位状态（jobs.status）----------
JOB_DRAFT = "draft"
JOB_PUBLISHED = "published"
JOB_STATUSES = (JOB_DRAFT, JOB_PUBLISHED)

# ---------- 预约状态（appointments.status）----------
APPT_PENDING = "pending"
APPT_CONTACTED = "contacted"
APPT_DONE = "done"
APPT_INVALID = "invalid"
APPT_STATUSES = (APPT_PENDING, APPT_CONTACTED, APPT_DONE, APPT_INVALID)

# ---------- 简历状态（resumes.status）----------
RESUME_PENDING = "pending"
RESUME_INTERVIEW = "interview"
RESUME_HIRED = "hired"
RESUME_REJECTED = "rejected"
RESUME_STATUSES = (RESUME_PENDING, RESUME_INTERVIEW, RESUME_HIRED, RESUME_REJECTED)

# ---------- 简历来源（resumes.source）----------
RESUME_SOCIAL = "social"
RESUME_CAMPUS = "campus"
RESUME_SOURCES = (RESUME_SOCIAL, RESUME_CAMPUS)

# ---------- 产品发布状态（products.publish_status）----------
PRODUCT_ON_SALE = "on_sale"
PRODUCT_OFF_SHELF = "off_shelf"
PRODUCT_DRAFT = "draft"
PRODUCT_PUBLISH_STATUSES = (PRODUCT_ON_SALE, PRODUCT_OFF_SHELF, PRODUCT_DRAFT)

# ---------- 站点内容 key（site_contents.key）----------
SITE_ABOUT = "about"
SITE_BRAND = "brand"
SITE_HISTORY = "history"
SITE_CONTACT = "contact"
SITE_KEYS = (SITE_ABOUT, SITE_BRAND, SITE_HISTORY, SITE_CONTACT)
