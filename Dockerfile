# ============ TP全屋家居网站 单容器构建（实施方案 §9） ============
# 多阶段：前端构建 → 产物拷入后端 static → Python 运行 uvicorn（同域托管 SPA + API）

# ---------- 阶段 1：前台 SPA 构建 ----------
FROM node:22-alpine AS fe-show
WORKDIR /app
COPY frontend-show/package.json ./
RUN npm install --no-package-lock --legacy-peer-deps --no-audit --no-fund
COPY frontend-show/ ./
RUN npm run build

# ---------- 阶段 1b：后台 SPA 构建 ----------
FROM node:22-alpine AS fe-admin
WORKDIR /app
COPY frontend-admin/package.json ./
RUN npm install --no-package-lock --legacy-peer-deps --no-audit --no-fund
COPY frontend-admin/ ./
RUN npm run build

# ---------- 阶段 2：后端运行时 ----------
FROM python:3.13-slim AS runtime
ENV PYTHONUNBUFFERED=1
WORKDIR /app
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/app ./app
COPY backend/seed.py ./
# 前端产物拷入静态托管目录（main.py SPA fallback 指向 app/static/{show,admin}）
COPY --from=fe-show /app/dist ./app/static/show
COPY --from=fe-admin /app/dist ./app/static/admin
EXPOSE 8000
# 启动：先建表+种子（幂等），再起 uvicorn
CMD ["sh", "-c", "python seed.py && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
