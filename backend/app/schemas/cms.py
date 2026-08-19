"""CMS 内容管理 Pydantic 模型（请求体 / 响应体）。

对齐「数据库设计文档」字段；Out 模型带关联名称字段（space_name/series_name 等），
供后台表格列与前台展示直接使用。审计列（created_at 存“人”/ created_date 存时间）语义见 models/base.py。
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


# ================= 公共审计列（Out 用） =================
class AuditOut(BaseModel):
    """响应公共字段：id + 审计列。"""

    id: int
    is_activate: bool = True
    created_at: str | None = Field(None, description="创建人（用户名文本）")
    created_date: datetime | None = Field(None, description="创建时间(UTC)")
    updated_at: str | None = Field(None, description="修改人（用户名文本）")
    updated_date: datetime | None = Field(None, description="修改时间(UTC)")


# ================= Banner 轮播 =================
class BannerIn(BaseModel):
    """Banner 写入模型。"""

    image: str = Field(..., max_length=512, description="图片 URL")
    title: str | None = Field(None, max_length=128, description="标题文案")
    url: str | None = Field(None, max_length=512, description="跳转链接")
    sort: int = Field(0, description="排序，小在前")
    is_activate: bool = Field(True, description="启用/禁用总开关")


class BannerOut(BannerIn, AuditOut):
    """Banner 响应模型。"""


# ================= 产品 =================
class ProductIn(BaseModel):
    """产品写入模型（无 price，见决策 D4）。"""

    space_id: int = Field(..., description="所属空间 id")
    series_id: int = Field(..., description="所属系列 id")
    product_no: str = Field(..., max_length=64, description="产品编号（唯一）")
    name: str = Field(..., max_length=128, description="产品名称")
    description: str | None = Field(None, description="产品描述（富文本）")
    spec_params: dict | None = Field(None, description="规格参数 JSON")
    cover_url: str | None = Field(None, max_length=512, description="封面图 URL")
    other_images: list | None = Field(None, description="其它图片 URL（JSON 数组）")
    publish_status: str = Field("draft", description="on_sale/off_shelf/draft")
    is_top: bool = Field(False, description="是否置顶（影响排序）")
    sort: int = Field(0, description="排序值，小在前")
    is_activate: bool = Field(True, description="启用/禁用总开关")


class ProductOut(ProductIn, AuditOut):
    """产品响应模型（含关联名称）。"""

    space_name: str | None = Field(None, description="所属空间名")
    series_name: str | None = Field(None, description="所属系列名")


# ================= 案例 =================
class CaseIn(BaseModel):
    """案例写入模型。"""

    title: str = Field(..., max_length=128, description="案例标题")
    cover: str | None = Field(None, max_length=512, description="封面")
    gallery: list | None = Field(None, description="图册（JSON 数组）")
    tags: list | None = Field(None, description="标签（风格/面积）")
    desc: str | None = Field(None, description="描述/亮点")
    published_at: datetime | None = Field(None, description="发布时间(UTC)")
    sort: int = Field(0, description="排序值，小在前")
    is_activate: bool = Field(True, description="启用/禁用总开关")


class CaseOut(CaseIn, AuditOut):
    """案例响应模型。"""


# ================= 新闻 =================
class NewsIn(BaseModel):
    """新闻写入模型。"""

    category_id: int = Field(..., description="分类 id")
    title: str = Field(..., max_length=128, description="标题")
    cover_url: str | None = Field(None, max_length=512, description="封面图 URL")
    summary: str | None = Field(None, max_length=255, description="摘要")
    body: str | None = Field(None, description="正文（富文本 HTML）")
    source: str | None = Field(None, max_length=128, description="来源")
    is_published: bool = Field(False, description="是否发布")
    is_top: bool = Field(False, description="是否置顶/推荐")
    published_at: datetime | None = Field(None, description="发布时间(UTC)")
    expire_at: datetime | None = Field(None, description="截止时间(UTC)")
    is_activate: bool = Field(True, description="启用/禁用总开关")


class NewsOut(NewsIn, AuditOut):
    """新闻响应模型（含分类名）。"""

    category_name: str | None = Field(None, description="分类名")


# ================= 招聘职位 =================
class JobIn(BaseModel):
    """职位写入模型。"""

    category_id: int = Field(..., description="招聘类别 id")
    title: str = Field(..., max_length=128, description="职位名称")
    department_id: int | None = Field(None, description="用人部门 id（可空）")
    location: str | None = Field(None, max_length=64, description="工作地点")
    type: str | None = Field(None, max_length=32, description="类型（全职/兼职/实习）")
    desc: str | None = Field(None, description="职位描述")
    status: str = Field("draft", description="draft/published")
    published_at: datetime | None = Field(None, description="发布时间(UTC)")
    is_activate: bool = Field(True, description="启用/禁用总开关")


class JobOut(JobIn, AuditOut):
    """职位响应模型（含类别/部门名）。"""

    category_name: str | None = Field(None, description="招聘类别名")
    department_name: str | None = Field(None, description="部门名")


# ================= 站点内容（关于/品牌/历程/联系） =================
class SiteContentIn(BaseModel):
    """站点内容写入模型：按 key 读写 value（任意 JSON，如 history 为数组）。"""

    value: Any | None = Field(None, description="结构化内容 JSON（dict 或 list）")


class SiteContentOut(SiteContentIn, AuditOut):
    """站点内容响应模型。"""

    key: str = Field(..., max_length=32, description="键 about/brand/history/contact")


# ================= 分类 / 主数据（下拉选择用） =================
class ProductSeriesOut(BaseModel):
    """风格系列下拉项。"""

    id: int
    name: str
    sort: int = 0


class SpaceOut(BaseModel):
    """空间维度下拉项。"""

    id: int
    name: str


class NewsCategoryOut(BaseModel):
    """新闻类别下拉项。"""

    id: int
    name: str


class JobCategoryOut(BaseModel):
    """招聘类别下拉项。"""

    id: int
    name: str


class DepartmentOut(BaseModel):
    """部门下拉项。"""

    id: int
    name: str
    parent_id: int | None = None
