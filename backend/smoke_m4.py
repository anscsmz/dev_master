"""M4 冒烟：预约提交 / 简历投递(文件) / 搜索 / 后台工单流转 / RBAC。

运行（backend 目录）：
    PYTHONPATH= .venv/Scripts/python.exe smoke_m4.py
"""
from __future__ import annotations

import uuid

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
PNO = f"TP-M4-{uuid.uuid4().hex[:6]}"
T = f"M4T-{uuid.uuid4().hex[:4]}"


def req(method: str, path: str, token: str | None = None, **kw):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    r = client.request(method, path, headers=headers, **kw)
    try:
        return r.status_code, r.json()
    except Exception:
        return r.status_code, {"raw": r.text[:200]}


def check(cond: bool, msg: str):
    if not cond:
        raise AssertionError(f"FAIL: {msg}")
    print(f"  OK - {msg}")


def main() -> None:
    sc, body = req("POST", "/api/admin/login", data={"username": "admin", "password": "123456"})
    check(sc == 200 and body["code"] == 0, "admin 登录")
    tok = body["data"]["access_token"]

    # 准备：on_sale 产品 + published 职位（供搜索/投递）
    sc, body = req("GET", "/api/admin/spaces", tok)
    space_id = body["data"][0]["id"]
    sc, body = req("GET", "/api/admin/product-series", tok)
    series_id = body["data"][0]["id"]
    sc, body = req("GET", "/api/admin/job-categories", tok)
    jcat = body["data"][0]["id"]

    sc, body = req("POST", "/api/admin/products", tok, json={
        "space_id": space_id, "series_id": series_id, "product_no": PNO,
        "name": f"{T}搜索测试品", "publish_status": "on_sale",
    })
    check(body["code"] == 0, "建 on_sale 产品")
    sc, body = req("POST", "/api/admin/jobs", tok, json={
        "category_id": jcat, "title": f"{T}搜索测试职位", "status": "published",
    })
    check(body["code"] == 0, "建 published 职位")
    job_id = body["data"]["id"]

    # ---------- 预约提交 ----------
    sc, body = req("POST", "/api/public/appointments", json={
        "name": "测试客户", "phone": "13800138000", "city": "上海", "need_type": "免费量房",
        "remark": "M4冒烟预约",
    })
    check(sc == 200 and body["code"] == 0 and body["data"]["status"] == "pending", "预约提交成功")
    appt_id = body["data"]["id"]
    sc, body = req("POST", "/api/public/appointments", json={
        "name": "测试客户", "phone": "13800138000", "city": "上海", "need_type": "非法类型",
    })
    check(sc == 422 and body["code"] == 2001, "非法 need_type → 422")
    sc, body = req("POST", "/api/public/appointments", json={
        "name": "测试客户", "phone": "123", "city": "上海", "need_type": "免费量房",
    })
    check(sc == 422, "非法手机号 → 422")

    # ---------- 简历投递（multipart + 附件）----------
    sc, body = req("POST", "/api/public/resumes",
                   data={"job_id": str(job_id), "name": "求职者", "phone": "13900139000",
                         "email": "cand@x.com", "source": "social"},
                   files={"file": ("resume.pdf", b"%PDF-1.4 fake resume", "application/pdf")})
    check(sc == 200 and body["code"] == 0 and body["data"]["status"] == "pending", "简历投递成功（pdf）")
    resume_id = body["data"]["id"]
    sc, body = req("POST", "/api/public/resumes",
                   data={"job_id": str(job_id), "name": "求职者B", "phone": "13900139001", "source": "campus"},
                   files={"file": ("notes.txt", b"hello", "text/plain")})
    check(sc == 400, "非白名单附件 → 400")
    sc, body = req("POST", "/api/public/resumes",
                   data={"job_id": str(job_id), "name": "求职者C", "phone": "13900139002", "source": "bad"})
    check(sc == 400, "非法 source → 400")

    # ---------- 搜索 ----------
    sc, body = req("GET", f"/api/public/search?q={T}搜索测试")
    d = body["data"]
    check(body["code"] == 0 and any(p["name"] == f"{T}搜索测试品" for p in d["products"]), "搜索命中产品")
    check("products" in d and "cases" in d and "news" in d, "搜索返回结构正确（products/cases/news）")

    # ---------- 后台工单流转 ----------
    sc, body = req("GET", "/api/admin/appointments?status=pending", tok)
    check(body["code"] == 0 and any(a["id"] == appt_id for a in body["data"]["items"]), "后台预约列表含新工单")
    sc, body = req("PUT", f"/api/admin/appointments/{appt_id}", tok,
                   json={"status": "contacted", "handle_note": "已电话联系"})
    check(body["code"] == 0 and body["data"]["status"] == "contacted" and body["data"]["handle_note"] == "已电话联系",
          "预约工单状态流转+备注")

    sc, body = req("GET", "/api/admin/resumes", tok)
    check(body["code"] == 0 and any(r["id"] == resume_id for r in body["data"]["items"]), "后台简历列表含新投递")
    sc, body = req("PUT", f"/api/admin/resumes/{resume_id}", tok, json={"status": "interview"})
    check(body["code"] == 0 and body["data"]["status"] == "interview" and body["data"]["job_title"],
          "简历状态流转为面试（含职位名）")

    # ---------- RBAC：内容编辑无工单权限 ----------
    sc, body = req("POST", "/api/admin/login", data={"username": "editor_m2", "password": "123456"})
    etok = body["data"]["access_token"]
    sc, body = req("GET", "/api/admin/appointments", etok)
    check(sc == 403 and body["code"] == 1003, "内容编辑访问工单 → 403/1003")

    print("\n=== M4 后端冒烟全部通过 ===")


if __name__ == "__main__":
    main()
