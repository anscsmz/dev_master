"""M4 业务交互 Pydantic 模型：预约 / 简历 / 工单输出。

对齐「数据库设计文档」appointments / resumes 表字段。
- AppointmentIn：前台预约提交体（need_type 枚举校验）。
- AppointmentOut：后台工单响应（含状态/备注）。
- ResumeOut：后台简历响应（含职位名关联）。
"""
from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

# 需求类型枚举（与 enums.NEED_TYPES 一致）
NeedType = Literal["到店体验", "免费量房", "设计咨询", "全屋定制"]


class AppointmentIn(BaseModel):
    """前台预约提交体。"""

    name: str = Field(..., min_length=1, max_length=64, description="姓名")
    phone: str = Field(..., min_length=11, max_length=20, pattern=r"^1[0-9]{10}$", description="手机号")
    city: str = Field(..., min_length=1, max_length=64, description="所在城市")
    need_type: NeedType = Field(..., description="需求类型")
    remark: str | None = Field(None, max_length=500, description="留言")


class AppointmentOut(AppointmentIn):
    """后台预约工单响应。"""

    id: int
    status: str = Field(..., description="pending/contacted/done/invalid")
    submitted_at: datetime | None = Field(None, description="提交时间(UTC)")
    handle_note: str | None = Field(None, description="处理备注")
    is_activate: bool = True
    created_at: str | None = None
    created_date: datetime | None = None
    updated_at: str | None = None
    updated_date: datetime | None = None


class ResumeOut(BaseModel):
    """后台简历响应。"""

    id: int
    job_id: int
    job_title: str | None = Field(None, description="应聘职位名")
    name: str
    phone: str
    email: str | None = None
    file_url: str | None = Field(None, description="简历附件 URL")
    source: str | None = Field(None, description="social/campus")
    status: str = Field(..., description="pending/interview/hired/rejected")
    delivered_at: datetime | None = Field(None, description="投递时间(UTC)")
    is_activate: bool = True
    created_at: str | None = None
    created_date: datetime | None = None
    updated_at: str | None = None
    updated_date: datetime | None = None


class AppointmentUpdate(BaseModel):
    """后台预约工单状态流转。"""

    status: str | None = Field(None, description="pending/contacted/done/invalid")
    handle_note: str | None = Field(None, max_length=500, description="处理备注")


class ResumeUpdate(BaseModel):
    """后台简历状态流转。"""

    status: str | None = Field(None, description="pending/interview/hired/rejected")
