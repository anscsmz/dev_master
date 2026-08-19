"""CMS 内容管理路由：Banner/产品/案例/新闻/招聘/关于（site-contents）+ 分类下拉 + 图片上传。

路径前缀：/api/admin（由 main.py 挂载）
鉴权：require_perm(<res>:read/write)；超级管理员 ["*"] 通配。
删除语义：软删除（is_activate=False），后台列表展示全部（含禁用）供编辑/恢复，
避免触碰主数据 RESTRICT 外键（如 jobs 被 resumes 引用）。
审计列语义（models/base.py）：created_at/updated_at 存“人”（操作人用户名）。
"""
from __future__ import annotations

import os

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.storage import get_storage
from app.deps.auth import get_current_user, require_perm
from app.models.admin_user import AdminUser
from app.models.banner import Banner
from app.models.case import Case
from app.models.department import Department
from app.models.job import Job
from app.models.job_category import JobCategory
from app.models.news import News
from app.models.news_category import NewsCategory
from app.models.product import Product
from app.models.product_series import ProductSeries
from app.models.site_content import SiteContent
from app.models.space import Space
from app.schemas.cms import (
    BannerIn,
    BannerOut,
    CaseIn,
    CaseOut,
    DepartmentOut,
    JobCategoryOut,
    JobIn,
    JobOut,
    NewsCategoryOut,
    NewsIn,
    NewsOut,
    ProductIn,
    ProductOut,
    ProductSeriesOut,
    SiteContentIn,
    SiteContentOut,
    SpaceOut,
)
from app.schemas.common import Envelope, Page

router = APIRouter(prefix="/api/admin", tags=["CMS"])


# ================= 通用辅助 =================
def _get_or_404(db: Session, model, obj_id: int):
    """按主键取对象，不存在抛 404（信封 1004）。"""
    obj = db.get(model, obj_id)
    if obj is None:
        raise HTTPException(status_code=404, detail="记录不存在")
    return obj


def _paged(query, page: int, size: int, mapper) -> Envelope:
    """分页包装：total + 转 Out 列表。

    注意：必须用 query.count()（内部自动剥离 ORDER BY 生成合法 count SQL）；
    不能用 query.with_entities(func.count()) —— 它保留 ORDER BY，
    会生成 “SELECT count(*) ... ORDER BY x” 的无 FROM 非法 SQL（SQLite 报 no such column）。
    """
    total = query.count()
    rows = query.offset((max(page, 1) - 1) * size).limit(size).all()
    return Envelope(code=0, message="ok", data=Page(page=page, size=size, total=total, items=[mapper(r) for r in rows]))


def _banner_out(b: Banner) -> BannerOut:
    return BannerOut(
        id=b.id, image=b.image, title=b.title, url=b.url, sort=b.sort, is_activate=b.is_activate,
        created_at=b.created_at, created_date=b.created_date, updated_at=b.updated_at, updated_date=b.updated_date,
    )


def _product_out(db: Session, p: Product) -> ProductOut:
    space = db.get(Space, p.space_id) if p.space_id else None
    series = db.get(ProductSeries, p.series_id) if p.series_id else None
    return ProductOut(
        id=p.id, space_id=p.space_id, series_id=p.series_id, product_no=p.product_no, name=p.name,
        description=p.description, spec_params=p.spec_params, cover_url=p.cover_url,
        other_images=p.other_images, publish_status=p.publish_status, is_top=p.is_top, sort=p.sort,
        is_activate=p.is_activate, space_name=space.name if space else None,
        series_name=series.name if series else None,
        created_at=p.created_at, created_date=p.created_date, updated_at=p.updated_at, updated_date=p.updated_date,
    )


def _case_out(c: Case) -> CaseOut:
    return CaseOut(
        id=c.id, title=c.title, cover=c.cover, gallery=c.gallery, tags=c.tags, desc=c.desc,
        published_at=c.published_at, sort=c.sort, is_activate=c.is_activate,
        created_at=c.created_at, created_date=c.created_date, updated_at=c.updated_at, updated_date=c.updated_date,
    )


def _news_out(db: Session, n: News) -> NewsOut:
    cat = db.get(NewsCategory, n.category_id) if n.category_id else None
    return NewsOut(
        id=n.id, category_id=n.category_id, title=n.title, cover_url=n.cover_url, summary=n.summary,
        body=n.body, source=n.source, is_published=n.is_published, is_top=n.is_top,
        published_at=n.published_at, expire_at=n.expire_at, is_activate=n.is_activate,
        category_name=cat.name if cat else None,
        created_at=n.created_at, created_date=n.created_date, updated_at=n.updated_at, updated_date=n.updated_date,
    )


def _job_out(db: Session, j: Job) -> JobOut:
    cat = db.get(JobCategory, j.category_id) if j.category_id else None
    dep = db.get(Department, j.department_id) if j.department_id else None
    return JobOut(
        id=j.id, category_id=j.category_id, title=j.title, department_id=j.department_id,
        location=j.location, type=j.type, desc=j.desc, status=j.status, published_at=j.published_at,
        is_activate=j.is_activate, category_name=cat.name if cat else None,
        department_name=dep.name if dep else None,
        created_at=j.created_at, created_date=j.created_date, updated_at=j.updated_at, updated_date=j.updated_date,
    )


def _site_out(s: SiteContent) -> SiteContentOut:
    return SiteContentOut(
        id=s.id, key=s.key, value=s.value, is_activate=s.is_activate,
        created_at=s.created_at, created_date=s.created_date, updated_at=s.updated_at, updated_date=s.updated_date,
    )


# ================= Banner =================
@router.get("/banners", response_model=Envelope)
def list_banners(
    page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100),
    keyword: str | None = Query(None, description="标题模糊搜索"),
    _user: AdminUser = Depends(require_perm("banner:read")),
    db: Session = Depends(get_db),
):
    """Banner 分页列表（含禁用，供编辑/恢复）。"""
    q = db.query(Banner)
    if keyword:
        q = q.filter(Banner.title.like(f"%{keyword}%"))
    q = q.order_by(Banner.sort.asc(), Banner.id.desc())
    return _paged(q, page, size, _banner_out)


@router.get("/banners/{banner_id}", response_model=Envelope)
def get_banner(
    banner_id: int,
    _user: AdminUser = Depends(require_perm("banner:read")),
    db: Session = Depends(get_db),
):
    """Banner 详情。"""
    return Envelope(code=0, message="ok", data=_banner_out(_get_or_404(db, Banner, banner_id)))


@router.post("/banners", response_model=Envelope)
def create_banner(
    body: BannerIn,
    user: AdminUser = Depends(require_perm("banner:write")),
    db: Session = Depends(get_db),
):
    """新增 Banner。"""
    obj = Banner(**body.model_dump(), created_at=user.username)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return Envelope(code=0, message="ok", data=_banner_out(obj))


@router.put("/banners/{banner_id}", response_model=Envelope)
def update_banner(
    banner_id: int, body: BannerIn,
    user: AdminUser = Depends(require_perm("banner:write")),
    db: Session = Depends(get_db),
):
    """修改 Banner。"""
    obj = _get_or_404(db, Banner, banner_id)
    for k, v in body.model_dump().items():
        setattr(obj, k, v)
    obj.updated_at = user.username
    db.commit()
    db.refresh(obj)
    return Envelope(code=0, message="ok", data=_banner_out(obj))


@router.delete("/banners/{banner_id}", response_model=Envelope)
def delete_banner(
    banner_id: int,
    user: AdminUser = Depends(require_perm("banner:write")),
    db: Session = Depends(get_db),
):
    """软删除 Banner（is_activate=False）。"""
    obj = _get_or_404(db, Banner, banner_id)
    obj.is_activate = False
    obj.updated_at = user.username
    db.commit()
    return Envelope(code=0, message="ok", data=None)


# ================= 产品 =================
@router.get("/products", response_model=Envelope)
def list_products(
    page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100),
    keyword: str | None = Query(None, description="名称/编号模糊搜索"),
    series_id: int | None = Query(None, description="系列筛选"),
    space_id: int | None = Query(None, description="空间筛选"),
    publish_status: str | None = Query(None, description="发布状态筛选"),
    _user: AdminUser = Depends(require_perm("product:read")),
    db: Session = Depends(get_db),
):
    """产品分页列表（含禁用）。"""
    q = db.query(Product)
    if keyword:
        q = q.filter((Product.name.like(f"%{keyword}%")) | (Product.product_no.like(f"%{keyword}%")))
    if series_id:
        q = q.filter(Product.series_id == series_id)
    if space_id:
        q = q.filter(Product.space_id == space_id)
    if publish_status:
        q = q.filter(Product.publish_status == publish_status)
    q = q.order_by(Product.sort.asc(), Product.id.desc())
    return _paged(q, page, size, lambda p: _product_out(db, p))


@router.get("/products/{product_id}", response_model=Envelope)
def get_product(
    product_id: int,
    _user: AdminUser = Depends(require_perm("product:read")),
    db: Session = Depends(get_db),
):
    """产品详情。"""
    return Envelope(code=0, message="ok", data=_product_out(db, _get_or_404(db, Product, product_id)))


@router.post("/products", response_model=Envelope)
def create_product(
    body: ProductIn,
    user: AdminUser = Depends(require_perm("product:write")),
    db: Session = Depends(get_db),
):
    """新增产品（校验空间/系列存在）。"""
    _get_or_404(db, Space, body.space_id)
    _get_or_404(db, ProductSeries, body.series_id)
    if db.query(Product).filter(Product.product_no == body.product_no).first():
        raise HTTPException(status_code=409, detail="产品编号已存在")
    obj = Product(**body.model_dump(), created_at=user.username)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return Envelope(code=0, message="ok", data=_product_out(db, obj))


@router.put("/products/{product_id}", response_model=Envelope)
def update_product(
    product_id: int, body: ProductIn,
    user: AdminUser = Depends(require_perm("product:write")),
    db: Session = Depends(get_db),
):
    """修改产品。"""
    obj = _get_or_404(db, Product, product_id)
    _get_or_404(db, Space, body.space_id)
    _get_or_404(db, ProductSeries, body.series_id)
    dup = db.query(Product).filter(Product.product_no == body.product_no, Product.id != obj.id).first()
    if dup:
        raise HTTPException(status_code=409, detail="产品编号已存在")
    for k, v in body.model_dump().items():
        setattr(obj, k, v)
    obj.updated_at = user.username
    db.commit()
    db.refresh(obj)
    return Envelope(code=0, message="ok", data=_product_out(db, obj))


@router.delete("/products/{product_id}", response_model=Envelope)
def delete_product(
    product_id: int,
    user: AdminUser = Depends(require_perm("product:write")),
    db: Session = Depends(get_db),
):
    """软删除产品。"""
    obj = _get_or_404(db, Product, product_id)
    obj.is_activate = False
    obj.updated_at = user.username
    db.commit()
    return Envelope(code=0, message="ok", data=None)


# ================= 案例 =================
@router.get("/cases", response_model=Envelope)
def list_cases(
    page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100),
    keyword: str | None = Query(None, description="标题模糊搜索"),
    _user: AdminUser = Depends(require_perm("case:read")),
    db: Session = Depends(get_db),
):
    """案例分页列表（含禁用）。"""
    q = db.query(Case)
    if keyword:
        q = q.filter(Case.title.like(f"%{keyword}%"))
    q = q.order_by(Case.sort.asc(), Case.id.desc())
    return _paged(q, page, size, _case_out)


@router.get("/cases/{case_id}", response_model=Envelope)
def get_case(
    case_id: int,
    _user: AdminUser = Depends(require_perm("case:read")),
    db: Session = Depends(get_db),
):
    """案例详情。"""
    return Envelope(code=0, message="ok", data=_case_out(_get_or_404(db, Case, case_id)))


@router.post("/cases", response_model=Envelope)
def create_case(
    body: CaseIn,
    user: AdminUser = Depends(require_perm("case:write")),
    db: Session = Depends(get_db),
):
    """新增案例。"""
    obj = Case(**body.model_dump(), created_at=user.username)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return Envelope(code=0, message="ok", data=_case_out(obj))


@router.put("/cases/{case_id}", response_model=Envelope)
def update_case(
    case_id: int, body: CaseIn,
    user: AdminUser = Depends(require_perm("case:write")),
    db: Session = Depends(get_db),
):
    """修改案例。"""
    obj = _get_or_404(db, Case, case_id)
    for k, v in body.model_dump().items():
        setattr(obj, k, v)
    obj.updated_at = user.username
    db.commit()
    db.refresh(obj)
    return Envelope(code=0, message="ok", data=_case_out(obj))


@router.delete("/cases/{case_id}", response_model=Envelope)
def delete_case(
    case_id: int,
    user: AdminUser = Depends(require_perm("case:write")),
    db: Session = Depends(get_db),
):
    """软删除案例。"""
    obj = _get_or_404(db, Case, case_id)
    obj.is_activate = False
    obj.updated_at = user.username
    db.commit()
    return Envelope(code=0, message="ok", data=None)


# ================= 新闻 =================
@router.get("/news", response_model=Envelope)
def list_news(
    page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100),
    keyword: str | None = Query(None, description="标题模糊搜索"),
    category_id: int | None = Query(None, description="分类筛选"),
    is_published: bool | None = Query(None, description="发布状态筛选"),
    _user: AdminUser = Depends(require_perm("news:read")),
    db: Session = Depends(get_db),
):
    """新闻分页列表（含禁用）。"""
    q = db.query(News)
    if keyword:
        q = q.filter(News.title.like(f"%{keyword}%"))
    if category_id:
        q = q.filter(News.category_id == category_id)
    if is_published is not None:
        q = q.filter(News.is_published == is_published)
    q = q.order_by(News.is_top.desc(), News.published_at.desc().nullslast(), News.id.desc())
    return _paged(q, page, size, lambda n: _news_out(db, n))


@router.get("/news/{news_id}", response_model=Envelope)
def get_news(
    news_id: int,
    _user: AdminUser = Depends(require_perm("news:read")),
    db: Session = Depends(get_db),
):
    """新闻详情。"""
    return Envelope(code=0, message="ok", data=_news_out(db, _get_or_404(db, News, news_id)))


@router.post("/news", response_model=Envelope)
def create_news(
    body: NewsIn,
    user: AdminUser = Depends(require_perm("news:write")),
    db: Session = Depends(get_db),
):
    """新增新闻。"""
    _get_or_404(db, NewsCategory, body.category_id)
    obj = News(**body.model_dump(), created_at=user.username)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return Envelope(code=0, message="ok", data=_news_out(db, obj))


@router.put("/news/{news_id}", response_model=Envelope)
def update_news(
    news_id: int, body: NewsIn,
    user: AdminUser = Depends(require_perm("news:write")),
    db: Session = Depends(get_db),
):
    """修改新闻。"""
    obj = _get_or_404(db, News, news_id)
    _get_or_404(db, NewsCategory, body.category_id)
    for k, v in body.model_dump().items():
        setattr(obj, k, v)
    obj.updated_at = user.username
    db.commit()
    db.refresh(obj)
    return Envelope(code=0, message="ok", data=_news_out(db, obj))


@router.delete("/news/{news_id}", response_model=Envelope)
def delete_news(
    news_id: int,
    user: AdminUser = Depends(require_perm("news:write")),
    db: Session = Depends(get_db),
):
    """软删除新闻。"""
    obj = _get_or_404(db, News, news_id)
    obj.is_activate = False
    obj.updated_at = user.username
    db.commit()
    return Envelope(code=0, message="ok", data=None)


# ================= 招聘职位 =================
@router.get("/jobs", response_model=Envelope)
def list_jobs(
    page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100),
    keyword: str | None = Query(None, description="职位名模糊搜索"),
    category_id: int | None = Query(None, description="招聘类别筛选"),
    status: str | None = Query(None, description="状态筛选 draft/published"),
    _user: AdminUser = Depends(require_perm("job:read")),
    db: Session = Depends(get_db),
):
    """职位分页列表（含禁用）。"""
    q = db.query(Job)
    if keyword:
        q = q.filter(Job.title.like(f"%{keyword}%"))
    if category_id:
        q = q.filter(Job.category_id == category_id)
    if status:
        q = q.filter(Job.status == status)
    q = q.order_by(Job.id.desc())
    return _paged(q, page, size, lambda j: _job_out(db, j))


@router.get("/jobs/{job_id}", response_model=Envelope)
def get_job(
    job_id: int,
    _user: AdminUser = Depends(require_perm("job:read")),
    db: Session = Depends(get_db),
):
    """职位详情。"""
    return Envelope(code=0, message="ok", data=_job_out(db, _get_or_404(db, Job, job_id)))


@router.post("/jobs", response_model=Envelope)
def create_job(
    body: JobIn,
    user: AdminUser = Depends(require_perm("job:write")),
    db: Session = Depends(get_db),
):
    """新增职位。"""
    _get_or_404(db, JobCategory, body.category_id)
    if body.department_id:
        _get_or_404(db, Department, body.department_id)
    obj = Job(**body.model_dump(), created_at=user.username)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return Envelope(code=0, message="ok", data=_job_out(db, obj))


@router.put("/jobs/{job_id}", response_model=Envelope)
def update_job(
    job_id: int, body: JobIn,
    user: AdminUser = Depends(require_perm("job:write")),
    db: Session = Depends(get_db),
):
    """修改职位。"""
    obj = _get_or_404(db, Job, job_id)
    _get_or_404(db, JobCategory, body.category_id)
    if body.department_id:
        _get_or_404(db, Department, body.department_id)
    for k, v in body.model_dump().items():
        setattr(obj, k, v)
    obj.updated_at = user.username
    db.commit()
    db.refresh(obj)
    return Envelope(code=0, message="ok", data=_job_out(db, obj))


@router.delete("/jobs/{job_id}", response_model=Envelope)
def delete_job(
    job_id: int,
    user: AdminUser = Depends(require_perm("job:write")),
    db: Session = Depends(get_db),
):
    """软删除职位（避免触碰 resumes RESTRICT 外键）。"""
    obj = _get_or_404(db, Job, job_id)
    obj.is_activate = False
    obj.updated_at = user.username
    db.commit()
    return Envelope(code=0, message="ok", data=None)


# ================= 站点内容（关于/品牌/历程/联系） =================
@router.get("/site-contents", response_model=Envelope)
def list_site_contents(
    user: AdminUser = Depends(require_perm("site:write")),
    db: Session = Depends(get_db),
):
    """站点内容全量列表（按 key 读写，内容编辑权限 site:write）。"""
    rows = db.query(SiteContent).order_by(SiteContent.id.asc()).all()
    return Envelope(code=0, message="ok", data=[_site_out(r) for r in rows])


@router.put("/site-contents/{key}", response_model=Envelope)
def upsert_site_content(
    key: str, body: SiteContentIn,
    user: AdminUser = Depends(require_perm("site:write")),
    db: Session = Depends(get_db),
):
    """按 key 写入站点内容（不存在则创建，存在则更新）。"""
    if key not in ("about", "brand", "history", "contact"):
        raise HTTPException(status_code=404, detail="不支持的站点内容 key")
    obj = db.query(SiteContent).filter(SiteContent.key == key).first()
    if obj is None:
        obj = SiteContent(key=key, value=body.value, created_at=user.username)
        db.add(obj)
    else:
        obj.value = body.value
        obj.updated_at = user.username
    db.commit()
    db.refresh(obj)
    return Envelope(code=0, message="ok", data=_site_out(obj))


# ================= 分类 / 主数据下拉 =================
@router.get("/product-series", response_model=Envelope)
def list_product_series(
    _user: AdminUser = Depends(require_perm("product:read")),
    db: Session = Depends(get_db),
):
    """风格系列下拉（含禁用项，编辑旧数据需要）。"""
    rows = db.query(ProductSeries).order_by(ProductSeries.sort.asc(), ProductSeries.id.asc()).all()
    return Envelope(code=0, message="ok", data=[ProductSeriesOut(id=r.id, name=r.name, sort=r.sort) for r in rows])


@router.get("/spaces", response_model=Envelope)
def list_spaces(
    _user: AdminUser = Depends(require_perm("product:read")),
    db: Session = Depends(get_db),
):
    """空间维度下拉。"""
    rows = db.query(Space).order_by(Space.id.asc()).all()
    return Envelope(code=0, message="ok", data=[SpaceOut(id=r.id, name=r.name) for r in rows])


@router.get("/news-categories", response_model=Envelope)
def list_news_categories(
    _user: AdminUser = Depends(require_perm("news:read")),
    db: Session = Depends(get_db),
):
    """新闻类别下拉。"""
    rows = db.query(NewsCategory).order_by(NewsCategory.id.asc()).all()
    return Envelope(code=0, message="ok", data=[NewsCategoryOut(id=r.id, name=r.name) for r in rows])


@router.get("/job-categories", response_model=Envelope)
def list_job_categories(
    _user: AdminUser = Depends(require_perm("job:read")),
    db: Session = Depends(get_db),
):
    """招聘类别下拉。"""
    rows = db.query(JobCategory).order_by(JobCategory.id.asc()).all()
    return Envelope(code=0, message="ok", data=[JobCategoryOut(id=r.id, name=r.name) for r in rows])


@router.get("/departments", response_model=Envelope)
def list_departments(
    _user: AdminUser = Depends(require_perm("job:read")),
    db: Session = Depends(get_db),
):
    """部门下拉。"""
    rows = db.query(Department).order_by(Department.id.asc()).all()
    return Envelope(code=0, message="ok", data=[DepartmentOut(id=r.id, name=r.name, parent_id=r.parent_id) for r in rows])


# ================= 图片上传 =================
@router.post("/upload", response_model=Envelope)
def upload_image(
    file: UploadFile = File(..., description="图片文件"),
    user: AdminUser = Depends(get_current_user),
):
    """通用图片上传（CMS 封面/内容图）。

    白名单：png/jpg/jpeg/gif/webp/svg；大小 ≤5MB。
    保存到 uploads/cms/ 并返回 /uploads/... URL。
    """
    ALLOWED_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}
    filename = file.filename or "image"
    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED_EXTS:
        raise HTTPException(status_code=400, detail="仅支持 png/jpg/jpeg/gif/webp/svg 图片")
    content = file.file.read()
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="图片大小不能超过 5MB")
    url = get_storage().save("cms", filename, content)
    return Envelope(code=0, message="ok", data={"url": url})
