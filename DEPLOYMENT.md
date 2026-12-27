# 🚀 RichGameiO - Deployment Guide

Полное руководство по развертыванию RichGameiO в различных окружениях.

## 📋 Содержание

1. [Быстрый старт разработки](#быстрый-старт-разработки)
2. [Производственное развертывание](#производственное-развертывание)
3. [Docker развертывание](#docker-развертывание)
4. [Облачное развертывание](#облачное-развертывание)
5. [Мониторинг и логи](#мониторинг-и-логи)

## 🏃‍♂️ Быстрый старт разработки

### Требования
- Python 3.11+
- Node.js 18+
- UV (для Python)
- Docker & Docker Compose
- Git

### Автоматический запуск

```bash
# Клонируем репозиторий
git clone https://github.com/richgameio/richgameio.git
cd richgameio

# Запускаем все сервисы одной командой
./scripts/dev-start.sh
```

### Ручной запуск

```bash
# 1. Установка зависимостей
uv sync
cd frontend && npm install && cd ..

# 2. Запуск баз данных
docker-compose up -d postgres mongodb redis

# 3. Настройка переменных окружения
cp .env.example .env
# Отредактируйте .env под ваши нужды

# 4. Запуск backend
uv run uvicorn backend.main:app --reload --port 8000

# 5. Запуск frontend (в новом терминале)
cd frontend && npm run dev
```

### Доступные сервисы

| Сервис | URL | Описание |
|--------|-----|----------|
| Frontend | http://localhost:3000 | React приложение |
| Backend API | http://127.0.0.1:8000 | FastAPI сервер |
| API Docs | http://127.0.0.1:8000/api/docs | Swagger UI |
| ReDoc | http://127.0.0.1:8000/api/redoc | ReDoc документация |
| PostgreSQL | localhost:5432 | Основная БД |
| MongoDB | localhost:27017 | Аналитика |
| Redis | localhost:6379 | Кеш и сессии |

## 🏭 Производственное развертывание

### Требования для продакшена
- Linux сервер (Ubuntu 20.04+ рекомендуется)
- 4GB+ RAM
- 2+ CPU cores  
- 50GB+ SSD storage
- Docker & Docker Compose
- Nginx (для reverse proxy)
- SSL сертификат (Let's Encrypt)

### Шаг 1: Подготовка сервера

```bash
# Обновление системы
sudo apt update && sudo apt upgrade -y

# Установка Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Установка Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Установка Nginx
sudo apt install nginx -y

# Установка Certbot для SSL
sudo apt install certbot python3-certbot-nginx -y
```

### Шаг 2: Настройка окружения

```bash
# Клонирование проекта
git clone https://github.com/richgameio/richgameio.git
cd richgameio

# Создание production .env
cat > .env << EOF
# Production settings
DEBUG=false
SECRET_KEY=$(openssl rand -base64 32)
HOST=0.0.0.0
PORT=8000

# Database URLs
DATABASE_URL=postgresql://richgameio:$(openssl rand -base64 16)@postgres:5432/richgameio
MONGODB_URL=mongodb://richgameio:$(openssl rand -base64 16)@mongodb:27017
REDIS_URL=redis://:$(openssl rand -base64 16)@redis:6379

# Domain settings
DOMAIN=yourdomain.com
MANIFEST_URL=https://yourdomain.com/api/wallet/manifest

# CORS
ALLOWED_ORIGINS=["https://yourdomain.com","https://www.yourdomain.com"]
EOF
```

### Шаг 3: Сборка и запуск

```bash
# Сборка frontend
cd frontend
npm install
npm run build
cd ..

# Запуск всех сервисов
docker-compose -f docker-compose.prod.yml up -d
```

### Шаг 4: Настройка Nginx

```nginx
# /etc/nginx/sites-available/richgameio
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    # Security headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains";

    # Frontend
    location / {
        root /var/www/richgameio;
        try_files $uri $uri/ /index.html;
        
        # Cache static assets
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
        }
    }

    # Backend API
    location /api/ {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket support
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }

    # WebSocket endpoint
    location /api/ws/ {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Шаг 5: SSL сертификат

```bash
# Получение SSL сертификата
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Автоматическое обновление
sudo crontab -e
# Добавить: 0 12 * * * /usr/bin/certbot renew --quiet
```

## 🐳 Docker развертывание

### Production Docker Compose

```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: richgameio
      POSTGRES_USER: richgameio
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: always
    deploy:
      resources:
        limits:
          memory: 512M
        reservations:
          memory: 256M

  mongodb:
    image: mongo:7-jammy
    environment:
      MONGO_INITDB_ROOT_USERNAME: richgameio
      MONGO_INITDB_ROOT_PASSWORD: ${MONGODB_PASSWORD}
    volumes:
      - mongodb_data:/data/db
    restart: always
    deploy:
      resources:
        limits:
          memory: 512M
        reservations:
          memory: 256M

  redis:
    image: redis:7-alpine
    command: redis-server --appendonly yes --requirepass ${REDIS_PASSWORD}
    volumes:
      - redis_data:/data
    restart: always
    deploy:
      resources:
        limits:
          memory: 128M
        reservations:
          memory: 64M

  backend:
    build:
      context: .
      dockerfile: Dockerfile.backend
    environment:
      - DEBUG=false
      - DATABASE_URL=${DATABASE_URL}
      - MONGODB_URL=${MONGODB_URL}
      - REDIS_URL=${REDIS_URL}
      - SECRET_KEY=${SECRET_KEY}
    depends_on:
      - postgres
      - mongodb
      - redis
    restart: always
    deploy:
      replicas: 2
      resources:
        limits:
          memory: 512M
        reservations:
          memory: 256M

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.prod.conf:/etc/nginx/nginx.conf
      - ./static:/usr/share/nginx/html
      - /etc/letsencrypt:/etc/letsencrypt
    depends_on:
      - backend
    restart: always

volumes:
  postgres_data:
  mongodb_data:
  redis_data:
```

## ☁️ Облачное развертывание

### AWS Deployment

#### EC2 Instance
```bash
# Тип инстанса: t3.medium или больше
# AMI: Ubuntu Server 20.04 LTS
# Security Groups: HTTP (80), HTTPS (443), SSH (22)

# После создания инстанса
ssh -i your-key.pem ubuntu@your-instance-ip

# Следуйте инструкциям из раздела "Производственное развертывание"
```

#### RDS для базы данных
```bash
# Создайте RDS PostgreSQL instance
# Обновите DATABASE_URL в .env:
DATABASE_URL=postgresql://username:password@your-rds-endpoint:5432/richgameio
```

### DigitalOcean Deployment

```bash
# Создайте Droplet (4GB RAM, 2 vCPUs)
# Добавьте домен в DNS
# Следуйте основным инструкциям развертывания
```

### Railway Deployment

```bash
# 1. Установите Railway CLI
npm install -g @railway/cli

# 2. Войдите в аккаунт
railway login

# 3. Создайте новый проект
railway init

# 4. Добавьте переменные окружения
railway variables set SECRET_KEY=your-secret-key

# 5. Деплой
railway up
```

## 📊 Мониторинг и логи

### Настройка логирования

```python
# backend/core/logging.py
import logging
import sys
from logging.handlers import RotatingFileHandler

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s %(name)s %(levelname)s %(message)s',
        handlers=[
            RotatingFileHandler('logs/app.log', maxBytes=10485760, backupCount=5),
            logging.StreamHandler(sys.stdout)
        ]
    )
```

### Мониторинг с Prometheus

```yaml
# docker-compose.monitoring.yml
version: '3.8'

services:
  prometheus:
    image: prom/prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml

  grafana:
    image: grafana/grafana
    ports:
      - "3001:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes:
      - grafana_data:/var/lib/grafana

volumes:
  grafana_data:
```

### Health Checks

```bash
# Проверка состояния сервисов
curl http://localhost:8000/api/health
curl http://localhost:3000

# Мониторинг логов
docker-compose logs -f backend
docker-compose logs -f postgres

# Мониторинг ресурсов
docker stats
```

## 🔧 Полезные команды

### Backup и восстановление

```bash
# Backup PostgreSQL
docker-compose exec postgres pg_dump -U richgameio richgameio > backup.sql

# Restore PostgreSQL
docker-compose exec -T postgres psql -U richgameio richgameio < backup.sql

# Backup MongoDB
docker-compose exec mongodb mongodump --username richgameio --password password --out /backup

# Backup volumes
docker run --rm -v richgameio_postgres_data:/data -v $(pwd):/backup alpine tar czf /backup/postgres_backup.tar.gz -C /data .
```

### Обновление приложения

```bash
# 1. Остановка сервисов
docker-compose down

# 2. Обновление кода
git pull origin main

# 3. Сборка новых образов
docker-compose build

# 4. Запуск обновленных сервисов
docker-compose up -d

# 5. Проверка состояния
docker-compose ps
```

### Отладка

```bash
# Подключение к контейнеру
docker-compose exec backend bash
docker-compose exec postgres psql -U richgameio

# Просмотр логов
docker-compose logs -f --tail=100 backend

# Мониторинг производительности
docker-compose exec backend top
```

## 🚨 Troubleshooting

### Частые проблемы

1. **Порты заняты**
   ```bash
   sudo lsof -i :8000
   sudo kill -9 <PID>
   ```

2. **Проблемы с Docker**
   ```bash
   docker system prune -a
   docker-compose down -v
   docker-compose up --build
   ```

3. **Ошибки базы данных**
   ```bash
   docker-compose exec postgres psql -U richgameio -c "SELECT version();"
   docker-compose logs postgres
   ```

4. **Проблемы с SSL**
   ```bash
   sudo certbot certificates
   sudo nginx -t
   sudo systemctl restart nginx
   ```

## 📞 Поддержка

- 📧 Email: support@richgameio.com
- 💬 Discord: https://discord.gg/richgameio
- 📚 Документация: https://docs.richgameio.com
- 🐛 Issues: https://github.com/richgameio/richgameio/issues

---

**Удачного развертывания! 🚀**

