"""M4 后台工单路由：预约工单 / 简历管理（需鉴权 + RBAC）。

路径前缀：/api/admin
- appointments：appt:read / appt:write（客服角色）
- resumes     ：resume:read / resume:write（招聘专员角色）
列表展示全部（含处理中/完成/失效），Out 带关联名（resumes.job_title）。
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.deps.auth import require_perm
from app.models.admin_user import AdminUser
from app.models.appointment import Appointment
from app.models.enums import APPT_STATUSES, RESUME_STATUSES
from app.models.job import Job
from app.models.resume import Resume
from app.routers.cms import _get_or_404, _paged
from app.schemas.common import Envelope
from app.schemas.m4 import AppointmentOut, AppointmentUpdate, ResumeOut, ResumeUpdate

router = APIRouter(prefix="/api/admin", tags=["工单"])


def _appt_out(a: Appointment) -> AppointmentOut:
    return AppointmentOut(
        id=a.id, name=a.name, phone=a.phone, city=a.city, need_type=a.need_type,
        remark=a.remark, status=a.status, submitted_at=a.submitted_at, handle_note=a.handle_note,
        is_activate=a.is_activate, created_at=a.created_at, created_date=a.created_date,
        updated_at=a.updated_at, updated_date=a.updated_date,
    )


def _resume_out(db: Session, r: Resume) -> ResumeOut:
    job = db.get(Job, r.job_id) if r.job_id else None
    return ResumeOut(
        id=r.id, job_id=r.job_id, job_title=job.title if job else None,
        name=r.name, phone=r.phone, email=r.email, file_url=r.file_url,
        source=r.source, status=r.status, delivered_at=r.delivered_at,
        is_activate=r.is_activate, created_at=r.created_at, created_date=r.created_date,
        updated_at=r.updated_at, updated_date=r.updated_date,
    )


# ================= 预约工单 =================
@router.get("/appointments", response_model=Envelope)
def list_appointments(
    page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100),
    status: str | None = Query(None, description="状态筛选 pending/contacted/done/invalid"),
    _user: AdminUser = Depends(require_perm("appt:read")),
    db: Session = Depends(get_db),
):
    """预约工单分页列表（按提交时间倒序）。"""
    q = db.query(Appointment)
    if status:
        q = q.filter(Appointment.status == status)
    q = q.order_by(Appointment.submitted_at.desc().nullslast(), Appointment.id.desc())
    return _paged(q, page, size, _appt_out)


@router.put("/appointments/{appointment_id}", response_model=Envelope)
def update_appointment(
    appointment_id: int, body: AppointmentUpdate,
    user: AdminUser = Depends(require_perm("appt:write")),
    db: Session = Depends(get_db),
):
    """预约工单状态流转 + 处理备注。"""
    obj = _get_or_404(db, Appointment, appointment_id)
    if body.status is not None:
        if body.status not in APPT_STATUSES:
            raise HTTPException(status_code=400, detail="非法的工单状态")
        obj.status = body.status
    if body.handle_note is not None:
        obj.handle_note = body.handle_note
    obj.updated_at = user.username
    db.commit()
    db.refresh(obj)
    return Envelope(code=0, message="ok", data=_appt_out(obj))


# ================= 简历管理 =================
@router.get("/resumes", response_model=Envelope)
def list_resumes(
    page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100),
    source: str | None = Query(None, description="来源筛选 social/campus"),
    status: str | None = Query(None, description="状态筛选"),
    _user: AdminUser = Depends(require_perm("resume:read")),
    db: Session = Depends(get_db),
):
    """简历分页列表（按投递时间倒序）。"""
    q = db.query(Resume)
    if source:
        q = q.filter(Resume.source == source)
    if status:
        q = q.filter(Resume.status == status)
    q = q.order_by(Resume.delivered_at.desc().nullslast(), Resume.id.desc())
    return _paged(q, page, size, lambda r: _resume_out(db, r))


@router.put("/resumes/{resume_id}", response_model=Envelope)
def update_resume(
    resume_id: int, body: ResumeUpdate,
    user: AdminUser = Depends(require_perm("resume:write")),
    db: Session = Depends(get_db),
):
    """简历状态流转（通过→interview/hired，淘汰→rejected）。"""
    obj = _get_or_404(db, Resume, resume_id)
    if body.status is not None:
        if body.status not in RESUME_STATUSES:
            raise HTTPException(status_code=400, detail="非法的简历状态")
        obj.status = body.status
    obj.updated_at = user.username
    db.commit()
    db.refresh(obj)
    return Envelope(code=0, message="ok", data=_resume_out(db, obj))
