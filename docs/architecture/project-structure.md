# 🏗️ RichGameiO - Архитектура проекта

## 📊 Обзор новой структуры

После реструктуризации проект RichGameiO имеет четкую модульную архитектуру, разделенную по функциональности и ответственности.

## 📁 Структура проекта

```
richgameio/
├── 🎮 apps/                      # Приложения
│   ├── web/                      # Веб-платформа (основная)
│   │   ├── backend/              # FastAPI backend
│   │   │   ├── api/routes/       # REST API endpoints
│   │   │   ├── websocket/        # WebSocket handlers
│   │   │   └── models/           # Pydantic models
│   │   ├── frontend/             # React + TypeScript
│   │   │   ├── src/components/   # UI компоненты
│   │   │   ├── src/store/        # State management
│   │   │   └── src/hooks/        # Custom hooks
│   │   ├── static/               # Статические файлы
│   │   └── main.py               # Web app entry point
│   └── telegram/                 # Telegram бот (legacy)
│       ├── bot/                  # Бот логика (из bot_system/)
│       └── legacy/               # Старые модули (из main_app/)
├── 🏗️ core/                      # Ядро системы
│   ├── models/                   # Общие модели данных
│   ├── services/                 # Бизнес-логика
│   │   ├── game_engine.py        # Игровой движок
│   │   ├── business_service.py   # Бизнес логика
│   │   ├── item_service.py       # Управление предметами
│   │   ├── event_service.py      # Мировые события
│   │   └── economy_service.py    # Экономические расчеты
│   ├── database/                 # Database clients
│   │   ├── postgresql.py         # PostgreSQL клиент
│   │   ├── mongodb.py            # MongoDB клиент
│   │   ├── redis.py              # Redis клиент
│   │   └── base.py               # Базовые классы
│   └── blockchain/               # TON интеграция
│       ├── ton_service.py        # TON сервис
│       ├── wallet_manager.py     # Управление кошельками
│       └── transaction_handler.py # Обработка транзакций
├── 🔧 infrastructure/            # Инфраструктура
│   ├── docker/                   # Docker конфигурации
│   │   ├── docker-compose.*.yml  # Разные окружения
│   │   ├── Dockerfile.*          # Docker образы
│   │   ├── nginx.*.conf          # Nginx конфигурации
│   │   ├── docker-start.sh       # Скрипт запуска
│   │   └── docker-stop.sh        # Скрипт остановки
│   ├── nginx/                    # Nginx конфигурации
│   ├── scripts/                  # Automation scripts
│   └── monitoring/               # Мониторинг и логи
├── 📚 docs/                      # Документация
│   ├── api/                      # API документация
│   ├── deployment/               # Развертывание
│   └── architecture/             # Архитектурные решения
├── 🧪 tests/                     # Тесты
│   ├── unit/                     # Unit тесты
│   ├── integration/              # Интеграционные тесты
│   └── e2e/                      # End-to-end тесты
├── 📦 packages/                  # Переиспользуемые пакеты
│   ├── game-engine/              # Игровая логика
│   ├── ton-connector/            # TON интеграция
│   └── ui-components/            # UI компоненты
├── 🔧 config/                    # Конфигурации
│   ├── environments/             # Окружения (.env файлы)
│   ├── database/                 # DB схемы и миграции
│   └── security/                 # Безопасность
├── 📦 legacy_archive/            # Архив устаревшего кода
│   ├── birga_app/               # Старые биржевые модули
│   ├── game_app/                # Старая игровая логика
│   ├── db_mongodb/              # Старый MongoDB клиент
│   ├── db_sql/                  # Старый SQL клиент
│   └── main_old.py              # Старая точка входа
├── main_restructured.py         # 🚀 Новая точка входа
└── pyproject.toml               # Конфигурация проекта
```

## 🎯 Принципы архитектуры

### 1. **Разделение по приложениям** (`apps/`)
- **Веб-платформа** - основное приложение для браузера
- **Telegram бот** - legacy поддержка для мобильных пользователей
- Каждое приложение имеет свою точку входа и конфигурацию

### 2. **Общее ядро** (`core/`)
- **Модели данных** - общие для всех приложений
- **Бизнес-логика** - переиспользуемые сервисы
- **Database слой** - унифицированный доступ к данным
- **Blockchain** - интеграция с TON

### 3. **Инфраструктура** (`infrastructure/`)
- **Docker** - контейнеризация и развертывание
- **Nginx** - reverse proxy и load balancing
- **Scripts** - автоматизация и утилиты
- **Monitoring** - логирование и метрики

### 4. **Конфигурация** (`config/`)
- **Окружения** - разные настройки для dev/staging/prod
- **База данных** - схемы и миграции
- **Безопасность** - ключи и сертификаты

## 🔄 Миграционные изменения

### ✅ **Что улучшилось:**

1. **Четкое разделение ответственности**
   - Веб и Telegram приложения изолированы
   - Общая логика вынесена в `core/`
   - Инфраструктура отделена от кода

2. **Устранение дублирования**
   - Один database слой вместо трех
   - Консолидированная игровая логика
   - Единая система конфигурации

3. **Масштабируемость**
   - Модульная архитектура
   - Переиспользуемые пакеты
   - Независимые приложения

4. **Простота развертывания**
   - Организованные Docker конфигурации
   - Скрипты автоматизации
   - Разные окружения

### 🗑️ **Что архивировано:**

- `birga_app/` → `legacy_archive/` (пустые файлы)
- `game_app/` → `core/services/` (мигрировано)
- `db_*` модули → `core/database/` (консолидировано)
- `main_app/` → `apps/telegram/legacy/` (legacy)
- Дублирующиеся конфигурации → единая система

## 🚀 Точки входа

### Новый универсальный entry point:
```bash
# Веб-платформа
python main_restructured.py web

# Telegram бот
python main_restructured.py telegram

# Docker управление
python main_restructured.py docker --env dev
```

### Прямые точки входа:
```bash
# Веб-платформа
uv run richgameio-web

# Telegram бот  
uv run richgameio-telegram

# Универсальный
uv run richgameio web
```

## 🔗 Зависимости между модулями

```
apps/web/backend → core/services → core/database
                → core/blockchain
                → core/models

apps/telegram/bot → core/services → core/database
                  → core/blockchain

infrastructure/docker → apps/*
                     → config/*

tests/* → apps/*
        → core/*
```

## 📊 Преимущества новой архитектуры

### 🏗️ **Архитектурные:**
- Четкое разделение concerns
- Модульная структура
- Переиспользуемые компоненты
- Изолированные приложения

### 🔧 **Разработческие:**
- Простота навигации
- Легкость тестирования
- Независимое развитие модулей
- Четкие API границы

### 🚀 **Операционные:**
- Простота развертывания
- Масштабируемость
- Мониторинг и отладка
- CI/CD готовность

---

**Новая архитектура обеспечивает надежную основу для дальнейшего развития RichGameiO!** 🎉

