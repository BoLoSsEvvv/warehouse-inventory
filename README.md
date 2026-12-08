# Учёт складских товаров (warehouse-inventory)

Финальный проект курса _Git → Linux → Docker → Docker Compose → Архитектура → Финальный проект_.

Микросервисная система учёта товаров на складе: кладовщик добавляет и удаляет
товары, меняет остатки (приход/расход), менеджер склада запрашивает отчёт по
товарам, остаток которых опустился ниже минимального порога.

## Минимальный пользовательский сценарий

1. Кладовщик добавляет товар (`POST /api/items`).
2. Кладовщик списывает часть товара (`PUT /api/items/{sku}`), остаток падает
   ниже минимального порога.
3. Менеджер запрашивает отчёт (`GET /api/reports/low-stock`) и видит товар в
   списке на закупку.

## Сервисы

| Сервис | Технологии | Ответственность |
|---|---|---|
| `gateway` | .NET 8, ASP.NET Core, YARP | API Gateway: единая точка входа (порт 8080), маршрутизация `/api/items/*` → inventory-service, `/api/reports/*` → reports-service |
| `inventory-service` | .NET 8, ASP.NET Core, EF Core, Npgsql | CRUD товаров и учёт остатков, единственный владелец базы данных |
| `reports-service` | .NET 8, ASP.NET Core | Отчёт по товарам с низким остатком; данные получает у inventory-service по HTTP |
| `db` | postgres:16 | PostgreSQL, данные на volume `db_data` |

### Взаимодействие сервисов

Все запросы клиента идут через `gateway` (YARP Reverse Proxy).
`reports-service` не ходит в базу напрямую — он делает `GET /api/items` к
`inventory-service` (адрес задаётся переменной окружения `INVENTORY_URL`) и
фильтрует товары, у которых `quantity < minQuantity`.
`inventory-service` работает с PostgreSQL через EF Core (строка подключения —
переменная окружения `ConnectionStrings__Default`).

```
клиент → gateway → inventory-service → PostgreSQL
                ↘ reports-service ↗ (HTTP GET /api/items)
```

## Структура репозитория

```
warehouse-inventory/
  docker-compose.yml
  README.md
  gateway/                # API Gateway (YARP)
    Dockerfile
    Gateway.csproj
    Program.cs
    appsettings.json      # маршруты и кластеры YARP
  inventory-service/      # CRUD товаров + PostgreSQL
    Dockerfile
    InventoryService.csproj
    Program.cs
    Item.cs
    InventoryDb.cs
  reports-service/        # отчёт low-stock
    Dockerfile
    ReportsService.csproj
    Program.cs
  docs/
    architecture.drawio   # редактируемый исходник схем C4 (3 страницы)
    architecture.pdf      # экспорт всех уровней C4
    c4-level1-context.png
    c4-level2-container.png
    c4-level3-component.png
  verification/           # текстовый вывод проверок
    01-compose-ps.txt
    02-crud-items.txt
    03-report-low-stock.txt
    04-persistence.txt
```

## Запуск

Требуется Docker Desktop / Docker Engine.

```bash
docker compose up --build -d
docker compose ps
```

Ожидаемый результат: 4 контейнера в статусе `Up` — `warehouse-gateway`,
`warehouse-inventory`, `warehouse-reports`, `warehouse-db` (healthy).
Наружу открыт только порт `8080` (gateway).

Остановка:

```bash
docker compose down        # данные в volume db_data сохраняются
docker compose down -v     # удалить и данные
```

## Проверка API (минимальный сценарий)

```bash
# 1. Проверка, что gateway жив
curl http://localhost:8080/health

# 2. Кладовщик добавляет товар
curl -X POST http://localhost:8080/api/items \
  -H 'Content-Type: application/json' \
  -d '{"sku":"C3","name":"Шурупы 4x40","category":"Крепёж","quantity":50,"minQuantity":100}'

# 3. Список товаров
curl http://localhost:8080/api/items

# 4. Отчёт по низким остаткам (gateway → reports-service → inventory-service)
curl http://localhost:8080/api/reports/low-stock

# 5. Списываем болты: остаток 120 → 10 (ниже порога 20)
curl -X PUT http://localhost:8080/api/items/A1 \
  -H 'Content-Type: application/json' \
  -d '{"sku":"A1","name":"Болты М6","category":"Крепёж","quantity":10,"minQuantity":20}'

# 6. Товар A1 появился в отчёте
curl http://localhost:8080/api/reports/low-stock
```

## Проверка сохранности данных

```bash
docker compose down
docker compose up -d
curl http://localhost:8080/api/items   # товары на месте — volume db_data
```

## Архитектура (C4)

Схемы в `docs/`: Context (`c4-level1-context.png`), Container
(`c4-level2-container.png`), Component (`c4-level3-component.png`).
Редактируемый исходник — `docs/architecture.drawio`, общий экспорт —
`docs/architecture.pdf`.

![C4 Level 2 — Container](docs/c4-level2-container.png)

## Проверка результата

Текстовый вывод всех проверок сохранён в папке `verification/`:

- `01-compose-ps.txt` — все сервисы и PostgreSQL в `docker compose ps`;
- `02-crud-items.txt` — добавление, список и получение товара через API Gateway;
- `03-report-low-stock.txt` — отчёт и взаимодействие reports-service ↔ inventory-service;
- `04-persistence.txt` — перезапуск `docker compose down` / `up` и сохранность данных в PostgreSQL.
