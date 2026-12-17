FROM node:22-alpine AS frontend-build
WORKDIR /src
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM python:3.12-slim AS panel-api
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/backend \
    APP_ENV=production \
    DATA_DIR=/data \
    STATIC_DIR=/app/static \
    AUTO_CREATE_SCHEMA=false
WORKDIR /app
COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt \
    && groupadd --system panel \
    && useradd --system --gid panel --home-dir /nonexistent --shell /usr/sbin/nologin panel
COPY backend ./backend
COPY backend/entrypoint.sh /usr/local/bin/panel-entrypoint
COPY alembic.ini ./alembic.ini
COPY --from=frontend-build /src/dist ./static
RUN chmod 0555 /usr/local/bin/panel-entrypoint && mkdir -p /data && chown panel:panel /data
USER panel:panel
EXPOSE 8000
CMD ["/usr/local/bin/panel-entrypoint"]
