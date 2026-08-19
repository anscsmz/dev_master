"""M5 冒烟：RBAC 四角色边界复核 + 系统管理接口 + 数据校验。

运行（backend 目录）：
    PYTHONPATH= .venv/Scripts/python.exe smoke_m5.py
"""
from __future__ import annotations

import uuid

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
T = f"M5T-{uuid.uuid4().hex[:4]}"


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
    H = {"Authorization": f"Bearer {tok}"}

    # ---------- 系统管理：角色列表 ----------
    sc, body = req("GET", "/api/admin/roles", tok)
    check(body["code"] == 0 and len(body["data"]) >= 4, "角色列表 ≥4（超管/内容编辑/客服/招聘专员）")
    roles = {r["name"]: r["id"] for r in body["data"]}
    cs_role = roles["客服"]
    hr_role = roles["招聘专员"]

    # ---------- 创建客服/招聘专员账号（仅超管可建） ----------
    sc, body = req("POST", "/api/admin/admins", tok, json={
        "username": f"cs_{T}", "password": "123456", "name": "客服测试", "role_id": cs_role,
    })
    check(body["code"] == 0, "超管建客服账号")
    cs_tok = req("POST", "/api/admin/login", data={"username": f"cs_{T}", "password": "123456"})[1]["data"]["access_token"]
    sc, body = req("POST", "/api/admin/admins", tok, json={
        "username": f"hr_{T}", "password": "123456", "name": "招聘测试", "role_id": hr_role,
    })
    check(body["code"] == 0, "超管建招聘专员账号")
    hr_tok = req("POST", "/api/admin/login", data={"username": f"hr_{T}", "password": "123456"})[1]["data"]["access_token"]

    # ---------- RBAC 四角色边界 ----------
    # 内容编辑（editor_m2）：CMS 可写、工单/系统管理 403
    etok = req("POST", "/api/admin/login", data={"username": "editor_m2", "password": "123456"})[1]["data"]["access_token"]
    sc, body = req("GET", "/api/admin/appointments", etok)
    check(sc == 403 and body["code"] == 1003, "内容编辑 → 工单 403")
    sc, body = req("GET", "/api/admin/admins", etok)
    check(sc == 403 and body["code"] == 1003, "内容编辑 → 系统管理 403")

    # 客服：工单可读写、CMS 写 403、系统管理 403
    sc, body = req("GET", "/api/admin/appointments", cs_tok)
    check(body["code"] == 0, "客服 → 工单列表可读")
    sc, body = req("GET", "/api/admin/spaces", cs_tok)
    check(sc == 403, "客服 → 产品主数据 403")
    sc, body = req("GET", "/api/admin/admins", cs_tok)
    check(sc == 403, "客服 → 系统管理 403")

    # 招聘专员：简历可读写、CMS 403
    sc, body = req("GET", "/api/admin/resumes", hr_tok)
    check(body["code"] == 0, "招聘专员 → 简历列表可读")
    sc, body = req("GET", "/api/admin/products", hr_tok)
    check(sc == 403, "招聘专员 → 产品列表 403")

    # 超管全通
    sc, body = req("GET", "/api/admin/admins", tok)
    check(body["code"] == 0 and any(u["username"] == f"cs_{T}" for u in body["data"]), "超管 → 管理员列表含新建账号")
    sc, body = req("GET", "/api/admin/appointments", tok)
    check(body["code"] == 0, "超管 → 工单可读")

    # ---------- 系统管理操作 ----------
    # 更新角色权限点（客服去掉 appt:write 再验证）
    sc, body = req("PUT", f"/api/admin/roles/{cs_role}", tok, json={"permissions": ["appt:read"]})
    check(body["code"] == 0 and body["data"]["permissions"] == ["appt:read"], "更新角色权限点")
    sc, body = req("PUT", "/api/admin/appointments/1", cs_tok, json={"status": "done"})
    check(sc == 403, "移除 appt:write 后客服改工单 → 403")
    # 恢复客服权限
    req("PUT", f"/api/admin/roles/{cs_role}", tok, json={"permissions": ["appt:read", "appt:write"]})

    # 禁用账号
    cs_id = [u["id"] for u in req("GET", "/api/admin/admins", tok)[1]["data"] if u["username"] == f"cs_{T}"][0]
    sc, body = req("PUT", f"/api/admin/admins/{cs_id}", tok, json={"is_activate": False})
    check(body["code"] == 0 and body["data"]["is_activate"] is False, "禁用客服账号")
    sc, body = req("POST", "/api/admin/login", data={"username": f"cs_{T}", "password": "123456"})
    check(sc == 403, "禁用后登录 → 403")

    # ---------- 数据校验 ----------
    sc, body = req("POST", "/api/admin/banners", tok, json={"title": "缺图"})
    check(sc == 422 and body["code"] == 2001, "缺必填 image → 422")
    sc, body = req("POST", "/api/admin/admins", tok, json={"username": f"x_{T}", "password": "123", "role_id": cs_role})
    check(sc == 422, "密码 <6 位 → 422")
    sc, body = req("POST", "/api/public/appointments", json={"name": "x", "phone": "13800138000", "city": "沪", "need_type": "到店体验"})
    check(body["code"] == 0, "合法预约仍通过（数据校验回归）")

    print("\n=== M5 RBAC 复核冒烟全部通过 ===")


if __name__ == "__main__":
    main()
