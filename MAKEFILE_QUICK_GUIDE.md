# ⚡ RichGameiO Makefile - Быстрое руководство

## 🎯 Основные команды для ежедневного использования

### 🚀 **Быстрый старт**

```bash
# Показать все доступные команды
make help

# Проверить что всё установлено
make check

# Быстрый старт разработки (одна команда для всего)
make start
```

### 🐳 **Docker операции**

```bash
# Development окружение
make run ENV=dev              # Запуск development
make build ENV=dev            # Сборка development образов
make stop ENV=dev             # Остановка development

# Full окружение (с Nginx)
make run ENV=full             # Запуск с Nginx proxy
make logs ENV=full            # Просмотр логов

# Production (richgameio.online)
make run ENV=prod             # Запуск production
make prod                     # Быстрый production деплой
sudo make deploy              # Полное развертывание с SSL
```

### 📊 **Мониторинг**

```bash
make status                   # Статус всех контейнеров
make health                   # Health check сервисов
make logs                     # Просмотр всех логов
make tail SERVICE=backend     # Real-time логи конкретного сервиса
make stats                    # Статистика использования ресурсов
```

### 🔧 **Разработка**

```bash
make install                  # Установка зависимостей
make test                     # Запуск всех тестов
make lint                     # Проверка кода
make format                   # Форматирование кода
make dev-workflow             # Полный workflow разработки
```

### 🗄️ **База данных**

```bash
make db-shell                 # PostgreSQL shell
make mongo-shell              # MongoDB shell
make redis-shell              # Redis shell
make db-backup                # Backup баз данных
```

### 🧹 **Очистка**

```bash
make clean                    # Очистка Docker ресурсов
make stop ENV=dev             # Остановка development
make emergency-stop           # Экстренная остановка всего
```

---

## 🎮 Примеры использования

### **Ежедневная разработка:**

```bash
# Утром - быстрый старт
make start

# Во время разработки
make tail SERVICE=backend     # Просмотр логов
make quick-restart SERVICE=backend  # Быстрый перезапуск

# Перед коммитом
make format && make lint && make test

# В конце дня
make stop
```

### **Production развертывание:**

```bash
# Первое развертывание
sudo make deploy

# Обновление
make update ENV=prod
make restart ENV=prod

# Мониторинг
make health ENV=prod
make backup
```

### **Отладка проблем:**

```bash
# Проверка статуса
make status
make health

# Просмотр логов
make logs ENV=dev
make tail SERVICE=backend

# Доступ к контейнерам
make shell SERVICE=backend
make db-shell
```

---

## 🌐 URL для richgameio.online

### **Production URLs:**
- **🎮 Игра**: https://richgameio.online
- **📝 WhiteList**: https://richgameio.online/whitelist
- **📖 API Docs**: https://richgameio.online/api/docs
- **❤️ Health**: https://richgameio.online/health

### **Development URLs:**
- **🎮 Frontend**: http://localhost:3000
- **🔧 Backend**: http://localhost:8000
- **📖 API Docs**: http://localhost:8000/api/docs

---

## 🎊 Готовые workflows

### **Для разработчиков:**
```bash
make dev-workflow    # Установка + тесты + запуск + health check
```

### **Для DevOps:**
```bash
make prod-workflow   # Тесты + сборка + backup + деплой + мониторинг
```

### **Для быстрого тестирования:**
```bash
make dev-quick       # Быстрая настройка development
make prod-all        # Быстрая настройка production
```

---

**🎮 Теперь управление RichGameiO стало максимально простым!**

**Одна команда `make start` запускает всю игру, а `sudo make deploy` разворачивает на richgameio.online!** 🚀💰

