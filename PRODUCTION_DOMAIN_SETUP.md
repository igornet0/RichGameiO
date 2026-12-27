# 🌐 RichGameiO Production Setup - richgameio.online

## 🎉 Домен richgameio.online полностью настроен!

**RichGameiO** теперь готов к продакшн развертыванию на домене `richgameio.online` с полной SSL защитой, мониторингом и масштабируемой архитектурой.

---

## 🚀 Быстрое развертывание

### **Автоматическая настройка (Рекомендуется):**
```bash
# На продакшн сервере (Ubuntu 20.04+)
sudo ./infrastructure/scripts/setup-domain.sh
```

### **Ручное развертывание:**
```bash
# 1. Подготовка сервера
sudo apt update && sudo apt install nginx certbot docker.io docker-compose -y

# 2. Клонирование проекта
sudo mkdir -p /opt/richgameio && cd /opt/richgameio
git clone https://github.com/richgameio/richgameio.git .

# 3. SSL сертификат
sudo certbot certonly --standalone -d richgameio.online -d www.richgameio.online

# 4. Сборка и запуск
cd apps/web/frontend && npm ci && npm run build && cd ../../..
sudo cp -r apps/web/frontend/dist/* /var/www/richgameio.online/
docker-compose -f infrastructure/docker/docker-compose.prod.yml up -d --build
```

---

## 🌍 Live URLs

### **🎮 Основные страницы:**
- **Игра**: https://richgameio.online
- **WhiteList**: https://richgameio.online/whitelist
- **Условия**: https://richgameio.online/terms
- **Конфиденциальность**: https://richgameio.online/privacy

### **🔧 API Endpoints:**
- **Документация**: https://richgameio.online/api/docs
- **ReDoc**: https://richgameio.online/api/redoc
- **Health Check**: https://richgameio.online/api/health
- **TON Manifest**: https://richgameio.online/api/wallet/manifest

### **⚡ Real-time:**
- **WebSocket**: wss://richgameio.online/api/ws/ws/{user_id}

---

## 🔒 Безопасность и SSL

### **SSL Конфигурация:**
- ✅ **Let's Encrypt сертификат** для richgameio.online и www.richgameio.online
- ✅ **TLS 1.2/1.3** протоколы
- ✅ **HSTS** с preload
- ✅ **Автообновление** сертификатов

### **Security Headers:**
```http
Strict-Transport-Security: max-age=31536000; includeSubDomains; preload
X-Frame-Options: DENY
X-Content-Type-Options: nosniff
X-XSS-Protection: 1; mode=block
Content-Security-Policy: default-src 'self'; connect-src 'self' wss: https://bridge.tonapi.io
```

### **Rate Limiting:**
- **API**: 10 req/sec per IP
- **WhiteList**: 1 req/sec per IP
- **Login**: 5 req/min per IP
- **General**: 50 req/sec per IP

---

## 🏗️ Production Архитектура

```
🌐 Internet
    ↓
☁️ Cloudflare CDN (опционально)
    ↓
🔒 Nginx (SSL + Load Balancer)
    ↓
🐳 Docker Containers:
├── 🔧 Backend API (FastAPI + Gunicorn)
├── 🗄️ PostgreSQL Database
├── 📊 MongoDB Analytics
├── ⚡ Redis Cache
├── 📈 Prometheus Monitoring
└── 📋 Loki Logs
```

---

## 🛠️ Конфигурации для richgameio.online

### **Environment Variables:**
```bash
DOMAIN=richgameio.online
TON_NETWORK=mainnet
MANIFEST_URL=https://richgameio.online/api/wallet/manifest
ALLOWED_ORIGINS=["https://richgameio.online","https://www.richgameio.online"]
```

### **TON Connect Manifest:**
```json
{
  "url": "https://richgameio.online",
  "name": "RichGameiO",
  "iconUrl": "https://richgameio.online/static/icon-192.png",
  "termsOfUseUrl": "https://richgameio.online/terms",
  "privacyPolicyUrl": "https://richgameio.online/privacy"
}
```

### **DNS Records:**
```dns
richgameio.online.     A      YOUR_SERVER_IP
www.richgameio.online. CNAME  richgameio.online.
```

---

## 📊 Мониторинг и Analytics

### **Включенные сервисы:**
- ✅ **Prometheus** - метрики и алерты
- ✅ **Loki** - централизованные логи
- ✅ **Health Checks** - автоматическая проверка состояния
- ✅ **SSL Monitoring** - мониторинг сертификатов
- ✅ **Performance Tracking** - отслеживание производительности

### **Мониторинг URLs:**
- **Метрики**: http://server-ip:9090 (Prometheus)
- **Логи**: http://server-ip:3100 (Loki)
- **Health**: https://richgameio.online/health

---

## 🔧 Управление продакшеном

### **Развертывание:**
```bash
# Полное развертывание
sudo ./infrastructure/scripts/deploy-production.sh

# Только обновление кода
git pull && docker-compose -f infrastructure/docker/docker-compose.prod.yml up -d --build
```

### **Мониторинг:**
```bash
# Просмотр логов
docker-compose -f infrastructure/docker/docker-compose.prod.yml logs -f

# Статус сервисов
docker-compose -f infrastructure/docker/docker-compose.prod.yml ps

# Проверка SSL
sudo certbot certificates
```

### **Backup:**
```bash
# Создание backup
./infrastructure/scripts/backup.sh

# Список backup'ов
ls -la /opt/richgameio-backups/
```

---

## 🎯 Production Features

### **🔐 Безопасность:**
- HTTPS принудительное перенаправление
- Security headers и CSP
- Rate limiting по IP
- JWT аутентификация
- Secure cookies

### **⚡ Производительность:**
- Nginx reverse proxy
- Gzip компрессия
- Static файлы кеширование
- Database connection pooling
- Redis кеширование

### **📊 Мониторинг:**
- Health checks для всех сервисов
- Prometheus метрики
- Centralized logging
- Error tracking
- Performance monitoring

### **🔄 DevOps:**
- Docker контейнеризация
- Автоматические backup'ы
- SSL автообновление
- Log rotation
- Zero-downtime deployments

---

## 📞 Production Support

### **Контакты:**
- **Admin**: admin@richgameio.online
- **Support**: support@richgameio.online
- **Security**: security@richgameio.online

### **Экстренные процедуры:**
```bash
# Полная остановка
docker-compose -f infrastructure/docker/docker-compose.prod.yml down
sudo systemctl stop nginx

# Maintenance режим
echo "Maintenance" | sudo tee /var/www/richgameio.online/index.html

# Восстановление из backup
./infrastructure/scripts/restore.sh backup-name
```

---

## 🎊 Готово к запуску!

**🌐 richgameio.online полностью настроен и готов принимать первых виртуальных миллионеров!**

### **✅ Что настроено:**
- ✅ Домен richgameio.online с SSL
- ✅ Production Docker окружение
- ✅ Nginx с оптимизациями
- ✅ Мониторинг и логирование
- ✅ Автоматические backup'ы
- ✅ TON Connect интеграция
- ✅ WhiteList система
- ✅ Security headers и защита

### **🚀 Команды для запуска:**
```bash
# Автоматическая настройка
sudo ./infrastructure/scripts/setup-domain.sh

# Или ручной запуск
docker-compose -f infrastructure/docker/docker-compose.prod.yml up -d --build
```

### **🌐 Результат:**
Полнофункциональная игра "Виртуальный Миллионер" доступна по адресу **https://richgameio.online** с современной архитектурой, безопасностью и мониторингом.

---

**🎮💰 Добро пожаловать в империю виртуальных миллионеров на richgameio.online! 🚀✨**

