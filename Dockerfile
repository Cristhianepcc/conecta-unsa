FROM node:24.22.0-bookworm-slim AS postman

WORKDIR /opt/postman
COPY scripts/postman/package*.json ./
RUN npm ci --omit=dev --no-audit --no-fund

FROM python:3.13.18-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV NEWMAN_CLI=/opt/postman/node_modules/newman/bin/newman.js

WORKDIR /app

COPY requirements.txt .

RUN apt-get update \
    && apt-get install -y --no-install-recommends chromium chromium-driver libatomic1 \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir -r requirements.txt gherkin-official==43.1.0

COPY --from=postman /usr/local/bin/node /usr/local/bin/node
COPY --from=postman /opt/postman/ /opt/postman/

COPY . .

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
