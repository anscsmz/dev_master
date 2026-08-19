"""M2 CMS 后端冒烟：TestClient 全链路验证（login → 六资源 CRUD → 站点内容 → RBAC 越权）。

运行（backend 目录）：
    PYTHONPATH= .venv/Scripts/python.exe smoke_m2.py
退出码 0 表示全部通过；任一断言失败即抛错。
"""
from __future__ import annotations

import uuid

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

# 产品编号唯一约束（软删不释放），用随机后缀保证脚本可重复运行
PNO = f"TP-M2-{uuid.uuid4().hex[:6]}"


def req(method: str, path: str, token: str | None = None, **kw):
    """发请求并返回 (status, body)。"""
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    r = client.request(method, path, headers=headers, **kw)
    try:
        body = r.json()
    except Exception:
        body = {"raw": r.text[:200]}
    return r.status_code, body


def check(cond: bool, msg: str):
    """断言并输出。"""
    if not cond:
        raise AssertionError(f"FAIL: {msg}")
    print(f"  OK - {msg}")


def main() -> None:
    # ---------- 1. 登录 admin ----------
    sc, body = req("POST", "/api/admin/login", data={"username": "admin", "password": "123456"})
    check(sc == 200 and body["code"] == 0, "admin 登录成功")
    token = body["data"]["access_token"]

    # ---------- 2. Banner CRUD ----------
    sc, body = req("POST", "/api/admin/banners", token,
                   json={"image": "https://demo/tp/b1.jpg", "title": "M2冒烟Banner", "sort": 1})
    check(body["code"] == 0, "创建 Banner")
    bid = body["data"]["id"]
    sc, body = req("GET", "/api/admin/banners?page=1&size=5", token)
    check(body["code"] == 0 and any(b["id"] == bid for b in body["data"]["items"]), "Banner 分页列表含新建")
    sc, body = req("PUT", f"/api/admin/banners/{bid}", token,
                   json={"image": "https://demo/tp/b1.jpg", "title": "M2冒烟Banner改", "sort": 2})
    check(body["code"] == 0 and body["data"]["title"] == "M2冒烟Banner改", "修改 Banner")
    sc, body = req("DELETE", f"/api/admin/banners/{bid}", token)
    check(body["code"] == 0, "软删除 Banner")
    sc, body = req("GET", f"/api/admin/banners/{bid}", token)
    check(body["code"] == 0 and body["data"]["is_activate"] is False, "删除后 is_activate=False")

    # ---------- 3. 产品 CRUD（含下拉与编号冲突）----------
    sc, body = req("GET", "/api/admin/spaces", token)
    space_id = body["data"][0]["id"]
    sc, body = req("GET", "/api/admin/product-series", token)
    series_id = body["data"][0]["id"]
    sc, body = req("POST", "/api/admin/products", token, json={
        "space_id": space_id, "series_id": series_id, "product_no": PNO,
        "name": "M2冒烟产品", "publish_status": "on_sale", "sort": 1,
    })
    check(body["code"] == 0 and body["data"]["space_name"], "创建产品（含关联名）")
    pid = body["data"]["id"]
    sc, body = req("GET", f"/api/admin/products/{pid}", token)
    check(body["code"] == 0 and body["data"]["series_name"], "产品详情含系列名")
    sc, body = req("PUT", f"/api/admin/products/{pid}", token, json={
        "space_id": space_id, "series_id": series_id, "product_no": PNO,
        "name": "M2冒烟产品改", "publish_status": "draft", "sort": 2,
    })
    check(body["code"] == 0 and body["data"]["publish_status"] == "draft", "修改产品状态")
    sc, body = req("POST", "/api/admin/products", token, json={
        "space_id": space_id, "series_id": series_id, "product_no": PNO,
        "name": "重复编号", "publish_status": "draft",
    })
    check(body["code"] == 409, "产品编号重复被拒(409)")
    sc, body = req("DELETE", f"/api/admin/products/{pid}", token)
    check(body["code"] == 0, "软删除产品")

    # ---------- 4. 案例 CRUD ----------
    sc, body = req("POST", "/api/admin/cases", token,
                   json={"title": "M2冒烟案例", "tags": ["现代"], "sort": 1})
    check(body["code"] == 0, "创建案例")
    cid = body["data"]["id"]
    sc, body = req("PUT", f"/api/admin/cases/{cid}", token,
                   json={"title": "M2冒烟案例改", "tags": ["轻奢"], "sort": 2})
    check(body["code"] == 0 and body["data"]["title"] == "M2冒烟案例改", "修改案例")
    sc, body = req("DELETE", f"/api/admin/cases/{cid}", token)
    check(body["code"] == 0, "软删除案例")

    # ---------- 5. 新闻 CRUD ----------
    sc, body = req("GET", "/api/admin/news-categories", token)
    ncat = body["data"][0]["id"]
    sc, body = req("POST", "/api/admin/news", token,
                   json={"category_id": ncat, "title": "M2冒烟新闻", "is_published": True})
    check(body["code"] == 0 and body["data"]["category_name"], "创建新闻（含分类名）")
    nid = body["data"]["id"]
    sc, body = req("PUT", f"/api/admin/news/{nid}", token,
                   json={"category_id": ncat, "title": "M2冒烟新闻改", "is_published": False})
    check(body["code"] == 0 and body["data"]["is_published"] is False, "修改新闻发布状态")
    sc, body = req("DELETE", f"/api/admin/news/{nid}", token)
    check(body["code"] == 0, "软删除新闻")

    # ---------- 6. 招聘职位 CRUD ----------
    sc, body = req("GET", "/api/admin/job-categories", token)
    jcat = body["data"][0]["id"]
    sc, body = req("GET", "/api/admin/departments", token)
    dep = body["data"][0]["id"]
    sc, body = req("POST", "/api/admin/jobs", token, json={
        "category_id": jcat, "title": "M2冒烟职位", "department_id": dep, "status": "published",
    })
    check(body["code"] == 0 and body["data"]["department_name"], "创建职位（含部门名）")
    jid = body["data"]["id"]
    sc, body = req("DELETE", f"/api/admin/jobs/{jid}", token)
    check(body["code"] == 0, "软删除职位")

    # ---------- 7. 站点内容 ----------
    sc, body = req("PUT", "/api/admin/site-contents/about", token,
                   json={"value": {"summary": "M2冒烟摘要", "image": ""}})
    check(body["code"] == 0 and body["data"]["key"] == "about", "更新 about 站点内容")
    sc, body = req("GET", "/api/admin/site-contents", token)
    check(body["code"] == 0 and len(body["data"]) >= 4, "站点内容全量列表 ≥4")

    # ---------- 8. RBAC 越权 ----------
    # editor_m2 账号若已存在（重跑/上次失败残留）则直接登录，否则注册
    sc, body = req("POST", "/api/admin/login", data={"username": "editor_m2", "password": "123456"})
    if body.get("code") != 0:
        sc, body = req("POST", "/api/admin/register",
                       json={"username": "editor_m2", "password": "123456", "name": "M2编辑"})
        check(body["code"] == 0, "注册内容编辑账号")
    etoken = body["data"]["access_token"]
    sc, body = req("POST", "/api/admin/jobs", etoken,
                   json={"category_id": jcat, "title": "越权职位"})
    check(sc == 403 and body["code"] == 1003, "内容编辑无 job:write → 403/1003")
    sc, body = req("POST", "/api/admin/products", etoken, json={
        "space_id": space_id, "series_id": series_id, "product_no": f"{PNO}-E",
        "name": "编辑建产品", "publish_status": "draft",
    })
    check(body["code"] == 0, "内容编辑有 product:write → 可建产品")

    print("\n=== M2 后端冒烟全部通过 ===")


if __name__ == "__main__":
    main()
