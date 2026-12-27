# 📦 Legacy Archive

Эта папка содержит устаревшие модули проекта RichGameiO, которые были заменены новой архитектурой.

## 📁 Архивированные модули:

### `birga_app/` 
- **Статус**: Устарел
- **Заменен на**: `core/services/exchange_service.py`
- **Причина архивации**: Практически пустые файлы, функциональность не реализована

### `game_app/`
- **Статус**: Мигрирован
- **Заменен на**: `core/services/`
- **Файлы**:
  - `business.py` → `core/services/business_service.py`
  - `items.py` → `core/services/item_service.py`
  - `game.py` → `core/services/game_engine.py`
  - `config.py` → `config/game/`

### `db_mongodb/`
- **Статус**: Консолидирован
- **Заменен на**: `core/database/mongodb.py`
- **Причина**: Дублирование функциональности с новым database слоем

### `db_sql/`
- **Статус**: Консолидирован  
- **Заменен на**: `core/database/postgresql.py`
- **Причина**: Ошибки в коде (неправильное имя класса, async/await), заменен на корректную реализацию

## 🔄 Миграционная карта:

```
Legacy → New Structure
├── birga_app/birga.py → УДАЛЕН (пустой файл)
├── birga_app/models.py → УДАЛЕН (закомментированный код)
├── game_app/business.py → core/services/business_service.py
├── game_app/items.py → core/services/item_service.py
├── game_app/game.py → core/services/game_engine.py
├── game_app/config.py → config/game/items.yaml + config/game/businesses.yaml
├── db_mongodb/client.py → core/database/mongodb.py
└── db_sql/clientSQL.py → core/database/postgresql.py
```

## ⚠️ Важные заметки:

1. **Не удаляйте эту папку** без предварительного тестирования новой системы
2. **Данные конфигурации** из `game_app/config.py` были перенесены в `core/services/`
3. **Legacy импорты** могут потребовать обновления в зависящих модулях
4. **Тесты** для legacy модулей находятся в `tests/legacy/`

## 🧪 Тестирование миграции:

```bash
# Проверить, что новые сервисы работают
python -c "from core.services import GameEngine, BusinessService, ItemService; print('✅ Services imported successfully')"

# Проверить database модули
python -c "from core.database import PostgreSQLClient, MongoDBClient; print('✅ Database clients imported successfully')"
```

## 📅 Дата архивации: {datetime.now().strftime('%Y-%m-%d')}

---

**Эти модули можно безопасно удалить после полного тестирования новой архитектуры.**

