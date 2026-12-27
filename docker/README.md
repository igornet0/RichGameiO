# 🐳 RichGameiO Docker Configuration

Эта папка содержит полную Docker конфигурацию для запуска всех сервисов RichGameiO (backend + frontend + базы данных).

## 📁 Структура папки

```
docker/
├── docker-compose.dev.yml      # Development окружение с hot reload
├── docker-compose.full.yml     # Полное окружение с Nginx
├── docker-compose.prod.yml     # Production окружение
├── Dockerfile.backend          # Backend Docker image (dev)
├── Dockerfile.backend.prod     # Backend Docker image (prod)
├── Dockerfile.frontend         # Frontend Docker image (dev)
├── Dockerfile.frontend.prod    # Frontend Docker image (prod)
├── nginx.conf                  # Nginx конфигурация (dev/full)
├── nginx.prod.conf             # Nginx конфигурация (production)
├── nginx.frontend.conf         # Nginx для frontend (prod)
├── docker-start.sh             # Скрипт запуска
├── docker-stop.sh              # Скрипт остановки
└── README.md                   # Эта документация
```

## 🚀 Быстрый запуск

### Простейший запуск (Development)
```bash
# Запуск development окружения
./docker/docker-start.sh

# Или напрямую
docker-compose -f docker/docker-compose.dev.yml up
```

### Полное окружение с Nginx
```bash
# Запуск с reverse proxy
./docker/docker-start.sh --env full

# В detached режиме
./docker/docker-start.sh --env full -d
```

### Production окружение
```bash
# Production запуск
./docker/docker-start.sh --env prod -d --build
```

## 🔧 Доступные окружения

### 1. Development (`dev`)
**Файл**: `docker-compose.dev.yml`

**Особенности**:
- Hot reload для backend и frontend
- Отладочные логи
- Volume mapping для live coding
- Порты напрямую доступны

**Сервисы**:
- **Frontend**: http://localhost:3000 (React dev server)
- **Backend**: http://localhost:8000 (FastAPI с reload)
- **PostgreSQL**: localhost:5432
- **MongoDB**: localhost:27017
- **Redis**: localhost:6379

### 2. Full (`full`)
**Файл**: `docker-compose.full.yml`

**Особенности**:
- Полное окружение с Nginx reverse proxy
- Load balancing готовность
- Health checks
- Rate limiting

**Сервисы**:
- **Nginx Proxy**: http://localhost:8080 (все через proxy)
- **Frontend**: http://localhost:3000 (прямой доступ)
- **Backend**: http://localhost:8000 (прямой доступ)
- **Базы данных**: как в dev

### 3. Production (`prod`)
**Файл**: `docker-compose.prod.yml`

**Особенности**:
- Optimized builds
- SSL/TLS поддержка
- Security headers
- Resource limits
- Gunicorn для backend
- Static файлы через Nginx

**Сервисы**:
- **HTTPS**: https://your-domain.com
- **HTTP**: http://your-domain.com (redirect to HTTPS)
- Внутренние сервисы недоступны напрямую

## 📋 Команды управления

### Запуск сервисов
```bash
# Development
./docker/docker-start.sh --env dev

# Full с Nginx
./docker/docker-start.sh --env full -d

# Production
./docker/docker-start.sh --env prod -d --build

# С принудительной пересборкой
./docker/docker-start.sh --build
```

### Остановка сервисов
```bash
# Остановить dev окружение
./docker/docker-stop.sh --env dev

# Остановить все окружения
./docker/docker-stop.sh --env all

# Остановить с удалением данных (ОСТОРОЖНО!)
./docker/docker-stop.sh --env dev --volumes
```

### Просмотр логов
```bash
# Все логи
docker-compose -f docker/docker-compose.dev.yml logs -f

# Конкретный сервис
docker-compose -f docker/docker-compose.dev.yml logs -f backend
docker-compose -f docker/docker-compose.dev.yml logs -f frontend
```

### Подключение к контейнерам
```bash
# Backend shell
docker-compose -f docker/docker-compose.dev.yml exec backend bash

# Frontend shell
docker-compose -f docker/docker-compose.dev.yml exec frontend sh

# Database shell
docker-compose -f docker/docker-compose.dev.yml exec postgres psql -U richgameio -d richgameio
docker-compose -f docker/docker-compose.dev.yml exec mongodb mongosh -u richgameio -p richgameio_password
```

## 🔧 Конфигурация

### Environment Variables
Создайте файл `.env` в корне проекта:

```bash
# Environment settings
DEBUG=true
SECRET_KEY=your-secret-key-change-in-production
HOST=0.0.0.0
PORT=8000

# Database passwords
POSTGRES_PASSWORD=richgameio_password
MONGODB_PASSWORD=richgameio_password
REDIS_PASSWORD=richgameio_password

# TON Blockchain
TON_NETWORK=testnet
MANIFEST_URL=http://localhost:8000/api/wallet/manifest

# CORS Origins
ALLOWED_ORIGINS=["http://localhost:3000","http://localhost:8080"]
```

### Production Variables
Для продакшена добавьте:

```bash
# Production settings
DEBUG=false
SECRET_KEY=$(openssl rand -base64 32)
TON_NETWORK=mainnet
MANIFEST_URL=https://your-domain.com/api/wallet/manifest
ALLOWED_ORIGINS=["https://your-domain.com"]

# SSL Certificate paths
SSL_CERT_PATH=/etc/letsencrypt/live/your-domain.com/fullchain.pem
SSL_KEY_PATH=/etc/letsencrypt/live/your-domain.com/privkey.pem
```

## 🗄️ Управление данными

### Backup
```bash
# PostgreSQL backup
docker-compose -f docker/docker-compose.dev.yml exec postgres pg_dump -U richgameio richgameio > backup.sql

# MongoDB backup
docker-compose -f docker/docker-compose.dev.yml exec mongodb mongodump --username richgameio --password richgameio_password --out /backup

# Volume backup
docker run --rm -v richgameio_postgres_dev_data:/data -v $(pwd):/backup alpine tar czf /backup/postgres_backup.tar.gz -C /data .
```

### Restore
```bash
# PostgreSQL restore
cat backup.sql | docker-compose -f docker/docker-compose.dev.yml exec -T postgres psql -U richgameio richgameio

# MongoDB restore
docker-compose -f docker/docker-compose.dev.yml exec mongodb mongorestore --username richgameio --password richgameio_password /backup
```

## 🔍 Troubleshooting

### Частые проблемы

#### 1. Порты заняты
```bash
# Проверить занятые порты
lsof -i :3000
lsof -i :8000
lsof -i :5432

# Остановить конфликтующие процессы
./docker/docker-stop.sh --env all
```

#### 2. Проблемы с volumes
```bash
# Очистить все volumes (УДАЛИТ ВСЕ ДАННЫЕ!)
docker-compose -f docker/docker-compose.dev.yml down -v

# Пересоздать volumes
docker volume prune
```

#### 3. Проблемы с сетью
```bash
# Пересоздать сети
docker network prune
docker-compose -f docker/docker-compose.dev.yml up --force-recreate
```

#### 4. Проблемы с образами
```bash
# Пересобрать образы
./docker/docker-start.sh --build

# Удалить старые образы
docker image prune -a
```

### Логи и диагностика
```bash
# Health check всех сервисов
docker-compose -f docker/docker-compose.dev.yml ps

# Детальная информация о контейнере
docker inspect richgameio_backend_dev

# Использование ресурсов
docker stats

# Сетевая информация
docker network ls
docker network inspect richgameio_dev_network
```

## 🚀 Production Deployment

### Подготовка сервера
```bash
# Установка Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Установка Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Клонирование проекта
git clone https://github.com/richgameio/richgameio.git
cd richgameio
```

### SSL сертификаты
```bash
# Установка Certbot
sudo apt install certbot

# Получение сертификата
sudo certbot certonly --standalone -d your-domain.com

# Автообновление
echo "0 12 * * * /usr/bin/certbot renew --quiet" | sudo crontab -
```

### Production запуск
```bash
# Настройка environment
cp .env.example .env.prod
# Отредактируйте .env.prod

# Запуск production
./docker/docker-start.sh --env prod -d --build
```

## 📊 Мониторинг

### Health Checks
```bash
# Проверка статуса всех сервисов
curl http://localhost:8080/health

# Проверка API
curl http://localhost:8000/api/health

# Проверка frontend
curl http://localhost:3000
```

### Метрики
```bash
# Использование ресурсов
docker stats --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}"

# Логи с временными метками
docker-compose -f docker/docker-compose.dev.yml logs -f -t
```

---

## 🎯 Готовые команды

### Для разработки:
```bash
# Быстрый старт
./docker/docker-start.sh

# С пересборкой
./docker/docker-start.sh --build

# В фоне
./docker/docker-start.sh -d
```

### Для тестирования:
```bash
# Полное окружение
./docker/docker-start.sh --env full -d

# Проверка всех сервисов
curl http://localhost:8080/health
```

### Для продакшена:
```bash
# Production запуск
./docker/docker-start.sh --env prod -d --build

# Мониторинг
docker-compose -f docker/docker-compose.prod.yml logs -f
```

**🎉 Ваша игра готова к запуску в любом окружении!** 🚀

