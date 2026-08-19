"""M3 公开接口冒烟：可见性规则验证 + 筛选 + 详情 404。

运行（backend 目录）：
    PYTHONPATH= .venv/Scripts/python.exe smoke_m3_public.py
退出码 0 表示全部通过。
"""
from __future__ import annotations

import uuid

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

PNO = f"TP-M3-{uuid.uuid4().hex[:6]}"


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
    # ---------- 准备：登录 admin，构造可见/不可见数据 ----------
    sc, body = req("POST", "/api/admin/login", data={"username": "admin", "password": "123456"})
    check(sc == 200 and body["code"] == 0, "admin 登录")
    tok = body["data"]["access_token"]
    T = f"M3T-{uuid.uuid4().hex[:4]}"

    sc, body = req("GET", "/api/admin/spaces", tok)
    space_id = body["data"][0]["id"]
    sc, body = req("GET", "/api/admin/product-series", tok)
    series_id = body["data"][0]["id"]
    sc, body = req("GET", "/api/admin/news-categories", tok)
    ncat = body["data"][0]["id"]
    sc, body = req("GET", "/api/admin/job-categories", tok)
    jcat = body["data"][0]["id"]

    # 产品：P1 on_sale 可见；P2 draft 不可见；P3 on_sale 但禁用
    ids = {}
    for tag, extra in [("P1", {"publish_status": "on_sale"}), ("P2", {"publish_status": "draft"}),
                       ("P3", {"publish_status": "on_sale", "is_activate": False})]:
        sc, body = req("POST", "/api/admin/products", tok, json={
            "space_id": space_id, "series_id": series_id, "product_no": f"{PNO}-{tag}",
            "name": f"{T}-产品{tag}", **extra,
        })
        check(body["code"] == 0, f"建产品 {tag}")
        ids[tag] = body["data"]["id"]

    # Banner：B1 启用、B2 禁用
    sc, body = req("POST", "/api/admin/banners", tok, json={"image": "https://x/b.jpg", "title": f"{T}-B1", "sort": 1})
    b1 = body["data"]["id"]
    sc, body = req("POST", "/api/admin/banners", tok, json={"image": "https://x/b.jpg", "title": f"{T}-B2", "sort": 2, "is_activate": False})
    b2 = body["data"]["id"]

    # 案例：C1 启用、C2 禁用
    sc, body = req("POST", "/api/admin/cases", tok, json={"title": f"{T}-C1", "sort": 1})
    c1 = body["data"]["id"]
    sc, body = req("POST", "/api/admin/cases", tok, json={"title": f"{T}-C2", "sort": 2, "is_activate": False})
    c2 = body["data"]["id"]

    # 新闻：N1 发布未过期（可见）；N2 发布已过期（不可见）；N3 未发布（不可见）
    past = "2020-01-01T00:00:00Z"
    sc, body = req("POST", "/api/admin/news", tok, json={"category_id": ncat, "title": f"{T}-N1", "is_published": True})
    n1 = body["data"]["id"]
    sc, body = req("POST", "/api/admin/news", tok, json={"category_id": ncat, "title": f"{T}-N2", "is_published": True, "expire_at": past})
    n2 = body["data"]["id"]
    sc, body = req("POST", "/api/admin/news", tok, json={"category_id": ncat, "title": f"{T}-N3", "is_published": False})
    n3 = body["data"]["id"]

    # 职位：J1 发布（可见）；J2 草稿（不可见）
    sc, body = req("POST", "/api/admin/jobs", tok, json={"category_id": jcat, "title": f"{T}-J1", "status": "published"})
    j1 = body["data"]["id"]
    sc, body = req("POST", "/api/admin/jobs", tok, json={"category_id": jcat, "title": f"{T}-J2", "status": "draft"})
    j2 = body["data"]["id"]

    # ---------- 公开接口可见性 ----------
    def item_ids(data):
        return [x["id"] for x in data]

    sc, body = req("GET", "/api/public/banners")
    check(body["code"] == 0 and b1 in item_ids(body["data"]) and b2 not in item_ids(body["data"]), "banners 仅含启用")

    sc, body = req("GET", "/api/public/products?size=50")
    pids = item_ids(body["data"]["items"])
    check(body["code"] == 0 and ids["P1"] in pids and ids["P2"] not in pids and ids["P3"] not in pids, "products 仅含 on_sale+启用")

    sc, body = req("GET", f"/api/public/products/{ids['P2']}")
    check(sc == 404 and body["code"] == 1004, "draft 产品详情 404")
    sc, body = req("GET", f"/api/public/products/{ids['P1']}")
    check(body["code"] == 0 and body["data"]["name"].startswith(T), "on_sale 产品详情可读")

    sc, body = req("GET", "/api/public/cases?size=50")
    cids = item_ids(body["data"]["items"])
    check(body["code"] == 0 and c1 in cids and c2 not in cids, "cases 仅含启用")

    sc, body = req("GET", "/api/public/news?size=50")
    nids = item_ids(body["data"]["items"])
    check(body["code"] == 0 and n1 in nids and n2 not in nids and n3 not in nids, "news 仅含发布+未过期")
    sc, body = req("GET", f"/api/public/news/{n2}")
    check(sc == 404 and body["code"] == 1004, "过期新闻详情 404")

    sc, body = req("GET", "/api/public/jobs?size=50")
    jids = item_ids(body["data"]["items"])
    check(body["code"] == 0 and j1 in jids and j2 not in jids, "jobs 仅含 published")

    # ---------- 筛选 ----------
    sc, body = req("GET", f"/api/public/products?space_id={space_id}&size=50")
    check(all(x["space_id"] == space_id for x in body["data"]["items"]), "products 空间筛选")
    sc, body = req("GET", f"/api/public/news?category_id={ncat}&size=50")
    check(all(x["category_id"] == ncat for x in body["data"]["items"]), "news 分类筛选")

    # ---------- 站点内容 ----------
    sc, body = req("GET", "/api/public/about")
    check(body["code"] == 0 and isinstance(body["data"], dict), "about 返回 dict")
    sc, body = req("GET", "/api/public/history")
    check(body["code"] == 0, "history 返回")
    sc, body = req("GET", "/api/public/contact")
    check(body["code"] == 0 and isinstance(body["data"], dict), "contact 返回 dict")

    print("\n=== M3 公开接口冒烟全部通过 ===")


if __name__ == "__main__":
    main()
