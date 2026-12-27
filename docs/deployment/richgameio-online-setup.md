# 🌐 Настройка richgameio.online

Полное руководство по настройке продакшн домена `richgameio.online` для RichGameiO.

## 🎯 Обзор

Домен `richgameio.online` настроен как основной продакшн домен для игры RichGameiO с полной SSL защитой, CDN оптимизацией и мониторингом.

## 🏗️ Архитектура продакшена

```
Internet → Cloudflare CDN → richgameio.online Server
    ↓
Nginx (SSL Termination + Load Balancer)
    ↓
Docker Containers:
├── Backend API (FastAPI + Gunicorn)
├── PostgreSQL Database
├── MongoDB Analytics
├── Redis Cache
└── Monitoring Stack
```

## 🚀 Быстрое развертывание

### Автоматическая настройка
```bash
# На продакшн сервере (Ubuntu 20.04+)
sudo ./infrastructure/scripts/setup-domain.sh
```

### Ручная настройка

#### 1. Подготовка сервера
```bash
# Обновление системы
sudo apt update && sudo apt upgrade -y

# Установка зависимостей
sudo apt install nginx certbot python3-certbot-nginx docker.io docker-compose -y

# Добавление пользователя в группу docker
sudo usermod -aG docker $USER
```

#### 2. Клонирование проекта
```bash
sudo mkdir -p /opt/richgameio
sudo chown $USER:$USER /opt/richgameio
cd /opt/richgameio

git clone https://github.com/richgameio/richgameio.git .
```

#### 3. Настройка SSL
```bash
# Остановка nginx
sudo systemctl stop nginx

# Получение сертификата
sudo certbot certonly --standalone \
    --email admin@richgameio.online \
    --agree-tos \
    --no-eff-email \
    -d richgameio.online \
    -d www.richgameio.online
```

#### 4. Конфигурация Nginx
```bash
# Копирование конфигурации
sudo cp infrastructure/nginx/richgameio.online.conf /etc/nginx/sites-available/richgameio.online
sudo ln -sf /etc/nginx/sites-available/richgameio.online /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default

# Тест конфигурации
sudo nginx -t

# Запуск nginx
sudo systemctl start nginx
sudo systemctl enable nginx
```

#### 5. Сборка и запуск
```bash
# Сборка frontend
cd apps/web/frontend
npm ci --only=production
npm run build
cd ../../..

# Копирование в nginx
sudo mkdir -p /var/www/richgameio.online
sudo cp -r apps/web/frontend/dist/* /var/www/richgameio.online/
sudo chown -R www-data:www-data /var/www/richgameio.online

# Запуск продакшн контейнеров
docker-compose -f infrastructure/docker/docker-compose.prod.yml --env-file .env.production up -d --build
```

## 🔧 DNS Конфигурация

### Необходимые DNS записи:

```dns
# A записи (замените YOUR_SERVER_IP на IP вашего сервера)
richgameio.online.     300  IN  A      YOUR_SERVER_IP
www.richgameio.online. 300  IN  CNAME  richgameio.online.

# AAAA записи для IPv6 (опционально)
richgameio.online.     300  IN  AAAA   YOUR_SERVER_IPv6

# MX записи для email (опционально)
richgameio.online.     300  IN  MX  10 mail.richgameio.online.

# TXT записи для верификации
richgameio.online.     300  IN  TXT    "v=spf1 include:_spf.google.com ~all"
_dmarc.richgameio.online. 300 IN TXT   "v=DMARC1; p=quarantine; rua=mailto:dmarc@richgameio.online"
```

### Cloudflare настройки (рекомендуется):

1. **Добавьте домен в Cloudflare**
2. **Настройки безопасности:**
   - SSL/TLS: Full (strict)
   - Always Use HTTPS: On
   - HSTS: Enable
   - Security Level: Medium

3. **Performance настройки:**
   - Caching Level: Standard
   - Browser Cache TTL: 1 year
   - Auto Minify: CSS, HTML, JS

4. **Page Rules:**
   ```
   richgameio.online/api/*
   - Cache Level: Bypass
   - Security Level: High
   
   richgameio.online/static/*
   - Cache Level: Cache Everything
   - Edge Cache TTL: 1 month
   ```

## 🔒 Безопасность

### SSL/TLS конфигурация
- **Сертификат**: Let's Encrypt (автообновление)
- **Протоколы**: TLS 1.2, TLS 1.3
- **HSTS**: Включен с preload
- **OCSP Stapling**: Включен

### Security Headers
```nginx
Strict-Transport-Security: max-age=31536000; includeSubDomains; preload
X-Frame-Options: DENY
X-Content-Type-Options: nosniff
X-XSS-Protection: 1; mode=block
Referrer-Policy: strict-origin-when-cross-origin
Content-Security-Policy: default-src 'self'; ...
```

### Rate Limiting
- **API**: 10 req/sec per IP
- **WhiteList**: 1 req/sec per IP  
- **Login**: 5 req/min per IP
- **General**: 50 req/sec per IP

## 📊 Мониторинг

### Включенные сервисы:
- **Prometheus** - метрики
- **Loki** - агрегация логов
- **Health Checks** - проверка состояния
- **Nginx Access Logs** - анализ трафика

### Мониторинг endpoints:
- `https://richgameio.online/health` - общий статус
- `https://richgameio.online/api/health` - API статус
- `http://localhost:9090` - Prometheus (внутренний)
- `http://localhost:3100` - Loki (внутренний)

## 🔧 Управление

### Основные команды:
```bash
# Просмотр логов
docker-compose -f infrastructure/docker/docker-compose.prod.yml logs -f

# Перезапуск сервисов
docker-compose -f infrastructure/docker/docker-compose.prod.yml restart

# Обновление деплоя
sudo ./infrastructure/scripts/deploy-production.sh

# Проверка SSL
sudo certbot certificates

# Статус Nginx
sudo systemctl status nginx
```

### Backup и восстановление:
```bash
# Создание backup
./infrastructure/scripts/backup.sh

# Восстановление из backup
./infrastructure/scripts/restore.sh backup-20240101-120000
```

## 🌍 URL структура

### Основные страницы:
- `https://richgameio.online/` - Главная страница игры
- `https://richgameio.online/whitelist` - Регистрация в WhiteList
- `https://richgameio.online/terms` - Условия использования
- `https://richgameio.online/privacy` - Политика конфиденциальности

### API endpoints:
- `https://richgameio.online/api/docs` - Swagger документация
- `https://richgameio.online/api/redoc` - ReDoc документация
- `https://richgameio.online/api/health` - Health check
- `https://richgameio.online/api/wallet/manifest` - TON Connect manifest

### WebSocket:
- `wss://richgameio.online/api/ws/ws/{user_id}` - Real-time соединение

## 🚨 Troubleshooting

### Частые проблемы:

#### 1. SSL сертификат не работает
```bash
# Проверка статуса
sudo certbot certificates

# Обновление сертификата
sudo certbot renew --nginx

# Проверка Nginx конфигурации
sudo nginx -t
sudo systemctl reload nginx
```

#### 2. API недоступен
```bash
# Проверка контейнеров
docker-compose -f infrastructure/docker/docker-compose.prod.yml ps

# Проверка логов backend
docker-compose -f infrastructure/docker/docker-compose.prod.yml logs backend

# Перезапуск backend
docker-compose -f infrastructure/docker/docker-compose.prod.yml restart backend
```

#### 3. Frontend не загружается
```bash
# Проверка файлов
ls -la /var/www/richgameio.online/

# Пересборка frontend
cd apps/web/frontend
npm run build
sudo cp -r dist/* /var/www/richgameio.online/
```

#### 4. Медленная работа
```bash
# Проверка ресурсов
docker stats

# Проверка Nginx логов
sudo tail -f /var/log/nginx/access.log

# Проверка метрик
curl http://localhost:9090/metrics
```

## 📞 Поддержка

### Контакты для продакшена:
- **Техподдержка**: support@richgameio.online
- **Критические проблемы**: urgent@richgameio.online
- **Мониторинг**: monitoring@richgameio.online

### Экстренные процедуры:
1. **Полная остановка**: `docker-compose down && sudo systemctl stop nginx`
2. **Откат к backup**: `./infrastructure/scripts/restore.sh <backup-name>`
3. **Переключение на maintenance**: `cp maintenance.html /var/www/richgameio.online/index.html`

---

**🎊 richgameio.online готов к приему первых виртуальных миллионеров!** 🚀💰

