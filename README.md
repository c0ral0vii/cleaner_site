# Cleaner Site

Сайт химчистки, FastAPI backend и закрытый Telegram-бот администратора.

## Возможности

- хранение заявок и вложений в базе данных;
- отправка новых заявок администраторам в Telegram;
- передача фотографий вместе с телефоном и выбранным способом связи;
- редактирование цен, названий услуг, коэффициентов тканей и минимальной суммы заказа из бота;
- замена контентных изображений и всех пар «до/после» из бота;
- автоматическая генерация WebP 480/768/1200 px после загрузки изображения;
- проверка доступа к боту по Telegram user ID;
- журнал изменений администратора.

## Запуск в Docker Compose

Скопируйте пример переменных окружения и заполните Telegram-настройки:

```bash
cp .env.example .env
docker compose up --build
```

Compose запускает PostgreSQL 18, Redis, backend, Telegram-бота и отдельный
nginx-контейнер frontend. Backend применяет миграции Alembic перед запуском,
а состояния FSM бота сохраняются в Redis.

Сайт и API доступны по адресу `http://localhost:8000`, документация — по адресу
`http://localhost:8000/docs`.

## Локальный запуск без Docker

Требуется Python 3.14 и `uv`.

```bash
cp .env.example .env.dev
uv sync
```

Заполните `.env.dev`:

```env
DATABASE_URL=postgresql+asyncpg://cleaner:cleaner@localhost:5432/cleaner
REDIS_URL=redis://localhost:6379/0
BOT_TOKEN=токен_от_BotFather
ADMIN_IDS=telegram_id_администратора
INTERNAL_SERVICE_TOKEN=случайная_секретная_строка
PUBLIC_BASE_URL=http://localhost:8000
MEDIA_DIR=var/media
MAX_UPLOAD_MB=10
```

Запустите инфраструктуру и примените миграции:

```bash
docker compose up -d postgres redis
uv run alembic upgrade head
```

`ADMIN_IDS` поддерживает несколько ID через запятую. Username использовать нельзя: проверка выполняется по неизменяемому числовому Telegram ID.

В production укажите в `PUBLIC_BASE_URL` публичный HTTPS-адрес сайта. Он
используется кнопками «Viber» и «Позвонить» в уведомлениях Telegram; адрес
`localhost` доступен только для локальной разработки.

Запустите API и сайт:

```bash
uv run uvicorn src.backend.main:app --host 0.0.0.0 --port 8000 --reload
```

В отдельном процессе запустите бота:

```bash
uv run python -m src.bot.main
```

После запуска сайт доступен по адресу `http://localhost:8000`, документация API — `http://localhost:8000/docs`.

## Структура

- `frontend/` — сайт;
- `src/backend/` — HTTP API и раздача frontend;
- `src/bot/` — Telegram-бот, уведомления и админ-меню;
- `src/db/` — модели и подключение к PostgreSQL;
- `src/services/` — обработка изображений и конфигурации калькулятора;
- `var/media/orders/` — приватные вложения заявок;
- `var/media/site/` — публичные изображения сайта.

Схема PostgreSQL, начальная конфигурация калькулятора и изображения находятся в
initial-миграции. В Docker Compose `alembic upgrade head` выполняется перед
запуском backend.

## Проверка

```bash
uv run pytest -q
node --check frontend/scripts.js
```

Подробные HTTP-контракты описаны в [API_ENDPOINTS.md](API_ENDPOINTS.md).
