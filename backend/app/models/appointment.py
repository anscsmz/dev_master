"""预约工单表（业务交互类）：访客在前台提交的预约。

注：submitted_at 原为 created_at，为避免与审计列 created_at(创建人) 冲突而重命名。
status：pending/contacted/done/invalid。CHECK：need_type、status。
索引：status、submitted_at。
处理/标记关系（appointments—admin_users）为业务概念，表中不设外键。
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import Integer, CheckConstraint, DateTime, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import AuditMixin
from app.models.enums import APPT_PENDING, APPT_STATUSES, NEED_TYPES


class Appointment(AuditMixin):
    """预约工单实体。"""

    __tablename__ = "appointments"

    # 主键
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # 姓名
    name: Mapped[str] = mapped_column(String(64), nullable=False, comment="姓名")
    # 手机（前端校验 1[0-9]{10}）
    phone: Mapped[str] = mapped_column(String(20), nullable=False, comment="手机")
    # 所在城市
    city: Mapped[str] = mapped_column(String(64), nullable=False, comment="所在城市")
    # 需求类型
    need_type: Mapped[str] = mapped_column(String(32), nullable=False, comment="需求类型")
    # 留言
    remark: Mapped[str | None] = mapped_column(Text, comment="留言")
    # 工单状态
    status: Mapped[str] = mapped_column(String(16), default=APPT_PENDING, nullable=False, comment="待跟进/已联系/已完成/已失效")
    # 提交时间（UTC）
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), comment="提交时间(UTC)")
    # 处理备注
    handle_note: Mapped[str | None] = mapped_column(Text, comment="处理备注")

    # 约束 + 索引
    __table_args__ = (
        CheckConstraint(f"need_type IN {NEED_TYPES}", name="ck_appointments_need_type"),
        CheckConstraint(f"status IN {APPT_STATUSES}", name="ck_appointments_status"),
        Index("ix_appointments_status", "status"),
        Index("ix_appointments_submitted_at", "submitted_at"),
    )
