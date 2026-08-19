"""公开路由（无需鉴权）：内容读取接口（M3 稳定化）。

路径前缀：/api/public
可见性规则（数据库设计文档 §1.5，实施方案 §4.3）：
- products：is_activate=TRUE 且 publish_status='on_sale'
- news    ：is_activate=TRUE 且 is_published=TRUE 且 (expire_at IS NULL 或 expire_at>now())
- cases / banners：仅 is_activate=TRUE
- jobs    ：is_activate=TRUE 且 status='published'（草案不对外）
列表统一分页信封 {page,size,total,items}；详情不可见时返回 404（信封 1004）。
"""
from __future__ import annotations

import os
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.storage import get_storage
from app.models.appointment import Appointment
from app.models.banner import Banner
from app.models.case import Case
from app.models.enums import APPT_PENDING, RESUME_PENDING, RESUME_SOURCES
from app.models.job import Job
from app.models.job_category import JobCategory
from app.models.news import News
from app.models.news_category import NewsCategory
from app.models.product import Product
from app.models.product_series import ProductSeries
from app.models.resume import Resume
from app.models.site_content import SiteContent
from app.models.space import Space
from app.routers.cms import _banner_out, _case_out, _job_out, _news_out, _product_out, _site_out
from app.schemas.common import Envelope, Page
from app.schemas.m4 import AppointmentIn

router = APIRouter(prefix="/api/public", tags=["公开"])


@router.get("/health", response_model=Envelope)
def health():
    """健康检查：服务探活（/api/public/health）。"""
    return Envelope(code=0, message="ok", data={"status": "up"})


def _utcnow() -> datetime:
    """当前 UTC 时间（news 过期判断）。"""
    return datetime.now(timezone.utc)


def _news_expired(n: News) -> bool:
    """新闻是否过期。

    SQLite 的 DateTime(timezone=True) 读出时无 tzinfo（naive），
    与 aware 的 _utcnow() 直接比较会 TypeError，故统一按 UTC 补 tzinfo 再比较。
    """
    if n.expire_at is None:
        return False
    exp = n.expire_at
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    return exp <= _utcnow()


def _paged(query, page: int, size: int, mapper) -> Envelope:
    """公开接口分页包装（与 CMS 相同：query.count() 避免 ORDER BY 计数坑）。"""
    total = query.count()
    rows = query.offset((max(page, 1) - 1) * size).limit(size).all()
    return Envelope(code=0, message="ok", data=Page(page=page, size=size, total=total, items=[mapper(r) for r in rows]))


def _get_visible_or_404(db: Session, model, obj_id: int):
    """取可见对象（is_activate=True），不可见/不存在抛 404。"""
    obj = db.get(model, obj_id)
    if obj is None or not obj.is_activate:
        raise HTTPException(status_code=404, detail="内容不存在")
    return obj


# ================= 轮播 Banner =================
@router.get("/banners", response_model=Envelope)
def public_banners(db: Session = Depends(get_db)):
    """首页轮播（仅 is_activate）。"""
    rows = db.query(Banner).filter(Banner.is_activate.is_(True)).order_by(Banner.sort.asc(), Banner.id.asc()).all()
    return Envelope(code=0, message="ok", data=[_banner_out(b) for b in rows])


# ================= 产品 =================
@router.get("/products", response_model=Envelope)
def public_products(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    series_id: list[int] | None = Query(None, description="系列筛选（多选）"),
    space_id: list[int] | None = Query(None, description="空间筛选（多选）"),
    keyword: str | None = Query(None, description="名称/编号模糊搜索"),
    db: Session = Depends(get_db),
):
    """产品列表：is_activate AND on_sale。"""
    q = db.query(Product).filter(
        Product.is_activate.is_(True),
        Product.publish_status == "on_sale",
    )
    if series_id:
        q = q.filter(Product.series_id.in_(series_id))
    if space_id:
        q = q.filter(Product.space_id.in_(space_id))
    if keyword:
        q = q.filter((Product.name.like(f"%{keyword}%")) | (Product.product_no.like(f"%{keyword}%")))
    q = q.order_by(Product.is_top.desc(), Product.sort.asc(), Product.id.desc())
    return _paged(q, page, size, lambda p: _product_out(db, p))


@router.get("/products/{product_id}", response_model=Envelope)
def public_product_detail(product_id: int, db: Session = Depends(get_db)):
    """产品详情（可见性校验）。"""
    obj = _get_visible_or_404(db, Product, product_id)
    if obj.publish_status != "on_sale":
        raise HTTPException(status_code=404, detail="内容不存在")
    return Envelope(code=0, message="ok", data=_product_out(db, obj))


# ================= 案例 =================
@router.get("/cases", response_model=Envelope)
def public_cases(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """案例列表（仅 is_activate）。"""
    q = db.query(Case).filter(Case.is_activate.is_(True))
    q = q.order_by(Case.sort.asc(), Case.id.desc())
    return _paged(q, page, size, _case_out)


@router.get("/cases/{case_id}", response_model=Envelope)
def public_case_detail(case_id: int, db: Session = Depends(get_db)):
    """案例详情。"""
    return Envelope(code=0, message="ok", data=_case_out(_get_visible_or_404(db, Case, case_id)))


# ================= 新闻 =================
@router.get("/news", response_model=Envelope)
def public_news(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    category_id: int | None = Query(None, description="分类筛选"),
    db: Session = Depends(get_db),
):
    """新闻列表：is_activate AND is_published AND 未过期。"""
    q = db.query(News).filter(
        News.is_activate.is_(True),
        News.is_published.is_(True),
        (News.expire_at.is_(None)) | (News.expire_at > _utcnow()),
    )
    if category_id:
        q = q.filter(News.category_id == category_id)
    q = q.order_by(News.is_top.desc(), News.published_at.desc().nullslast(), News.id.desc())
    return _paged(q, page, size, lambda n: _news_out(db, n))


@router.get("/news/{news_id}", response_model=Envelope)
def public_news_detail(news_id: int, db: Session = Depends(get_db)):
    """新闻详情（可见性校验）。"""
    obj = _get_visible_or_404(db, News, news_id)
    if not obj.is_published or _news_expired(obj):
        raise HTTPException(status_code=404, detail="内容不存在")
    return Envelope(code=0, message="ok", data=_news_out(db, obj))


# ================= 招聘职位 =================
@router.get("/jobs", response_model=Envelope)
def public_jobs(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    category_id: int | None = Query(None, description="招聘类别筛选"),
    db: Session = Depends(get_db),
):
    """职位列表：is_activate AND status='published'。"""
    q = db.query(Job).filter(
        Job.is_activate.is_(True),
        Job.status == "published",
    )
    if category_id:
        q = q.filter(Job.category_id == category_id)
    q = q.order_by(Job.id.desc())
    return _paged(q, page, size, lambda j: _job_out(db, j))


@router.get("/jobs/{job_id}", response_model=Envelope)
def public_job_detail(job_id: int, db: Session = Depends(get_db)):
    """职位详情（可见性校验）。"""
    obj = _get_visible_or_404(db, Job, job_id)
    if obj.status != "published":
        raise HTTPException(status_code=404, detail="内容不存在")
    return Envelope(code=0, message="ok", data=_job_out(db, obj))


# ================= 站点内容（关于/品牌/历程/联系） =================
def _site_value(db: Session, key: str):
    """按 key 取站点内容 value，不存在返回空对象。"""
    obj = db.query(SiteContent).filter(SiteContent.key == key).first()
    return (obj.value if obj and obj.value is not None else {})


@router.get("/about", response_model=Envelope)
def public_about(db: Session = Depends(get_db)):
    """关于我们（summary/image）。"""
    return Envelope(code=0, message="ok", data=_site_value(db, "about"))


@router.get("/brand", response_model=Envelope)
def public_brand(db: Session = Depends(get_db)):
    """品牌介绍（slogan/story）。"""
    return Envelope(code=0, message="ok", data=_site_value(db, "brand"))


@router.get("/history", response_model=Envelope)
def public_history(db: Session = Depends(get_db)):
    """发展历程（[{year,event}]）。"""
    return Envelope(code=0, message="ok", data=_site_value(db, "history"))


@router.get("/contact", response_model=Envelope)
def public_contact(db: Session = Depends(get_db)):
    """联系我们（address/hotline/email/map_embed）。"""
    return Envelope(code=0, message="ok", data=_site_value(db, "contact"))


# ================= 前台筛选主数据（系列/空间/分类，仅启用项） =================
@router.get("/product-series", response_model=Envelope)
def public_product_series(db: Session = Depends(get_db)):
    """风格系列（启用项，供前台筛选）。"""
    rows = db.query(ProductSeries).filter(ProductSeries.is_activate.is_(True)).order_by(
        ProductSeries.sort.asc(), ProductSeries.id.asc()).all()
    return Envelope(code=0, message="ok", data=[{"id": r.id, "name": r.name, "sort": r.sort} for r in rows])


@router.get("/spaces", response_model=Envelope)
def public_spaces(db: Session = Depends(get_db)):
    """空间维度（启用项，供前台筛选）。"""
    rows = db.query(Space).filter(Space.is_activate.is_(True)).order_by(Space.id.asc()).all()
    return Envelope(code=0, message="ok", data=[{"id": r.id, "name": r.name} for r in rows])


@router.get("/news-categories", response_model=Envelope)
def public_news_categories(db: Session = Depends(get_db)):
    """新闻类别（启用项，供前台 Tab）。"""
    rows = db.query(NewsCategory).filter(NewsCategory.is_activate.is_(True)).order_by(NewsCategory.id.asc()).all()
    return Envelope(code=0, message="ok", data=[{"id": r.id, "name": r.name} for r in rows])


@router.get("/job-categories", response_model=Envelope)
def public_job_categories(db: Session = Depends(get_db)):
    """招聘类别（启用项，供前台 Tab）。"""
    rows = db.query(JobCategory).filter(JobCategory.is_activate.is_(True)).order_by(JobCategory.id.asc()).all()
    return Envelope(code=0, message="ok", data=[{"id": r.id, "name": r.name} for r in rows])


# ================= 预约提交（M4） =================
@router.post("/appointments", response_model=Envelope)
def create_appointment(body: AppointmentIn, db: Session = Depends(get_db)):
    """前台提交预约：落库为待跟进工单（status=pending）。"""
    obj = Appointment(
        name=body.name, phone=body.phone, city=body.city, need_type=body.need_type,
        remark=body.remark, status=APPT_PENDING, submitted_at=_utcnow(), created_at="public",
    )
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return Envelope(code=0, message="ok", data={"id": obj.id, "status": obj.status})


# ================= 简历投递（M4，multipart 表单+附件） =================
@router.post("/resumes", response_model=Envelope)
def create_resume(
    job_id: int = Form(..., description="应聘职位 id"),
    name: str = Form(..., min_length=1, max_length=64, description="姓名"),
    phone: str = Form(..., pattern=r"^1[0-9]{10}$", description="手机号"),
    email: str | None = Form(None, max_length=128, description="邮箱"),
    source: str = Form("social", description="social/campus"),
    file: UploadFile | None = File(None, description="简历附件 pdf/doc/docx ≤10MB"),
    db: Session = Depends(get_db),
):
    """前台投递简历：校验职位可见与来源，附件白名单落盘 uploads/resumes/。"""
    job = db.get(Job, job_id)
    if job is None or not job.is_activate or job.status != "published":
        raise HTTPException(status_code=404, detail="职位不存在或已停止招聘")
    if source not in RESUME_SOURCES:
        raise HTTPException(status_code=400, detail="来源仅支持 social/campus")
    file_url = None
    if file and file.filename:
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in {".pdf", ".doc", ".docx"}:
            raise HTTPException(status_code=400, detail="简历附件仅支持 pdf/doc/docx")
        content = file.file.read()
        if len(content) > 10 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="简历附件不能超过 10MB")
        file_url = get_storage().save("resumes", file.filename, content)
    obj = Resume(
        job_id=job_id, name=name, phone=phone, email=email, file_url=file_url,
        source=source, status=RESUME_PENDING, delivered_at=_utcnow(), created_at="public",
    )
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return Envelope(code=0, message="ok", data={"id": obj.id, "status": obj.status})


# ================= 全局搜索（M4） =================
@router.get("/search", response_model=Envelope)
def public_search(
    q: str = Query(..., min_length=1, max_length=100, description="搜索关键词"),
    db: Session = Depends(get_db),
):
    """站内搜索：产品/案例/新闻 混合结果（遵守可见性规则，各取前 5）。"""
    like = f"%{q.strip()}%"
    # 产品：is_activate AND on_sale
    products = (
        db.query(Product)
        .filter(Product.is_activate.is_(True), Product.publish_status == "on_sale",
                (Product.name.like(like)) | (Product.product_no.like(like)))
        .order_by(Product.is_top.desc(), Product.sort.asc(), Product.id.desc())
        .limit(5).all()
    )
    # 案例：仅 is_activate
    cases = (
        db.query(Case)
        .filter(Case.is_activate.is_(True), Case.title.like(like))
        .order_by(Case.sort.asc(), Case.id.desc())
        .limit(5).all()
    )
    # 新闻：is_activate AND is_published AND 未过期
    news = (
        db.query(News)
        .filter(News.is_activate.is_(True), News.is_published.is_(True),
                (News.expire_at.is_(None)) | (News.expire_at > _utcnow()),
                News.title.like(like))
        .order_by(News.is_top.desc(), News.published_at.desc().nullslast(), News.id.desc())
        .limit(5).all()
    )
    return Envelope(code=0, message="ok", data={
        "products": [_product_out(db, p) for p in products],
        "cases": [_case_out(c) for c in cases],
        "news": [_news_out(db, n) for n in news],
    })
