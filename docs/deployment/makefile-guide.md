# 🛠️ RichGameiO Makefile Guide

Полное руководство по использованию Makefile для управления проектом RichGameiO.

## 🎯 Обзор

Makefile предоставляет удобные команды для управления всеми аспектами проекта RichGameiO - от разработки до продакшн развертывания на richgameio.online.

## 📋 Основные команды

### 🚀 Быстрый старт

```bash
# Показать все доступные команды
make help

# Проверить prerequisites
make check

# Быстрый старт разработки (всё в одной команде)
make start

# Информация о проекте
make info
```

## 🐳 Docker операции

### Управление контейнерами

```bash
# Сборка образов
make build                    # Development
make build ENV=full          # Full environment
make build ENV=prod          # Production

# Запуск контейнеров
make run                      # Development (по умолчанию)
make run ENV=dev             # Development explicit
make run ENV=full            # Full с Nginx
make run ENV=prod            # Production

# Остановка
make stop                     # Текущее окружение
make stop ENV=prod           # Production
make stop-all                # Все окружения

# Перезапуск
make restart ENV=dev         # Перезапуск development
make quick-restart SERVICE=backend  # Быстрый перезапуск сервиса
```

### Мониторинг и отладка

```bash
# Просмотр логов
make logs                     # Все логи
make logs ENV=prod           # Production логи
make tail SERVICE=backend    # Real-time логи сервиса

# Статус и health checks
make status                   # Статус контейнеров
make health                   # Health check всех сервисов
make stats                    # Статистика использования ресурсов

# Доступ к контейнерам
make shell SERVICE=backend    # Backend shell
make shell SERVICE=postgres  # Database shell
make db-shell                # PostgreSQL shell
make mongo-shell             # MongoDB shell
make redis-shell             # Redis shell
```

## 🔧 Разработка

### Настройка окружения

```bash
# Установка всех зависимостей
make install

# Полный workflow разработки
make dev-workflow            # Установка + тесты + запуск

# Быстрая настройка
make dev-quick              # Установка + сборка + запуск
```

### Тестирование и качество кода

```bash
# Тестирование
make test                    # Все тесты
make test-backend           # Только backend
make test-frontend          # Только frontend

# Качество кода
make lint                    # Проверка кода
make format                  # Форматирование
make security               # Security scan
```

### Отдельные сервисы

```bash
# Запуск отдельных компонентов
make frontend               # Только frontend dev server
make backend               # Только backend dev server

# Сборка компонентов
make build-frontend        # Сборка React приложения
make build-no-cache        # Сборка без кеша
```

## 🚀 Production

### Развертывание

```bash
# Быстрый production запуск
make prod

# Полное развертывание с SSL
sudo make deploy

# Настройка SSL сертификатов
sudo make ssl

# Production workflow
make prod-workflow          # Полный цикл: тесты + сборка + деплой
```

### Управление production

```bash
# Обновление production
make update ENV=prod

# Backup операции
make backup                 # Создание backup
make db-backup             # Backup только БД

# Мониторинг production
make health ENV=prod       # Health check
make perf                  # Performance monitoring
```

## 🗄️ База данных

### Доступ к базам данных

```bash
# PostgreSQL
make db-shell              # psql shell
make exec SERVICE=postgres CMD="pg_dump -U richgameio richgameio"

# MongoDB  
make mongo-shell           # mongosh shell
make exec SERVICE=mongodb CMD="mongodump --username richgameio"

# Redis
make redis-shell           # redis-cli shell
make exec SERVICE=redis CMD="redis-cli info"
```

### Операции с данными

```bash
# Backup баз данных
make db-backup

# Выполнение произвольных команд
make exec SERVICE=postgres CMD="psql -U richgameio -c 'SELECT COUNT(*) FROM users;'"
make exec SERVICE=backend CMD="python -c 'from core.services import GameEngine; print(GameEngine())'"
```

## 🧹 Очистка и обслуживание

### Очистка ресурсов

```bash
# Базовая очистка
make clean                  # Docker system prune

# Глубокая очистка
make clean-all             # Удаление всех Docker ресурсов

# Полный сброс (ОПАСНО!)
make reset                 # Сброс всего проекта
```

### Обслуживание

```bash
# Обновление проекта
make update                # Git pull + rebuild

# Проверка конфигурации
make config ENV=prod       # Показать Docker Compose config
make env ENV=prod          # Показать environment variables
```

## 🎮 Игровые операции

### Управление игрой

```bash
# Инициализация игровых данных
make init-game

# Создание мирового события
make create-event TYPE=cyberattack
make create-event TYPE=market_boom

# Статистика игры
make game-stats
```

## 🔍 Отладка и диагностика

### Диагностические команды

```bash
# Детальная информация о контейнере
make inspect SERVICE=backend

# Сетевая информация
make network

# Информация об окружении
make env ENV=dev

# Performance мониторинг
make perf
```

### Troubleshooting

```bash
# Если что-то не работает
make status                 # Проверить статус
make health                 # Health check
make logs SERVICE=backend   # Проверить логи

# Если нужно пересобрать
make build-no-cache ENV=dev

# Если нужно сбросить
make clean && make build && make run
```

## 🎯 Примеры использования

### Ежедневная разработка

```bash
# Утром - быстрый старт
make start

# Проверка кода перед коммитом
make format && make lint && make test

# Просмотр логов при отладке
make tail SERVICE=backend

# Остановка в конце дня
make stop
```

### Production deployment

```bash
# Первоначальное развертывание
sudo make deploy

# Обновление production
make update ENV=prod && make restart ENV=prod

# Создание backup перед обновлением
make backup

# Мониторинг после деплоя
make health ENV=prod && make logs ENV=prod
```

### Работа с базой данных

```bash
# Подключение к базе
make db-shell

# Backup перед изменениями
make db-backup

# Проверка данных
make exec SERVICE=postgres CMD="psql -U richgameio -c 'SELECT COUNT(*) FROM users;'"
```

## ⚡ Полезные алиасы

```bash
# Короткие команды
make up                     # = make run
make down                   # = make stop
make build-dev              # = make build ENV=dev
make run-prod               # = make run ENV=prod

# Workflow команды
make dev-all                # Полная настройка dev
make prod-all               # Полная настройка prod
```

## 🎊 Преимущества Makefile

### **🚀 Скорость:**
- Одна команда вместо нескольких
- Предустановленные workflows
- Автоматические проверки

### **🔧 Удобство:**
- Консистентные команды
- Цветной вывод
- Понятные сообщения об ошибках

### **🛡️ Безопасность:**
- Проверки перед опасными операциями
- Подтверждения для деструктивных команд
- Валидация параметров

---

**🎮 Теперь управление RichGameiO стало максимально простым и эффективным!** 🚀

