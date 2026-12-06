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
MAX_FILE_UPLOAD_MB=100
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

## Production: мойдиван.бел + Traefik

Production запускается отдельным Compose-файлом: база данных и Redis не
публикуют порты на сервере, а внешние запросы принимает только Traefik на
портах `80` и `443`. Traefik автоматически получает и обновляет сертификат
Let's Encrypt.

Перед запуском:

1. Направьте `A`-записи `мойдиван.бел` и `www.мойдиван.бел` на публичный IP
   сервера. Если добавляете `AAAA`, IPv6 также должен вести на этот сервер.
2. Откройте входящие TCP-порты `80` и `443`.
3. Создайте production-файл окружения и замените все значения-заглушки:

```bash
cp production.env.example .env.production
```

Проверьте итоговую конфигурацию и запустите сервисы:

```bash
docker compose --env-file .env.production -f compose.prod.yaml config
docker compose --env-file .env.production -f compose.prod.yaml up -d --build
```

Проверка после запуска:

```bash
curl -I http://xn--80adfqdrmc.xn--90ais
curl -I https://www.xn--80adfqdrmc.xn--90ais
curl -I https://xn--80adfqdrmc.xn--90ais/api/v1/health
docker compose --env-file .env.production -f compose.prod.yaml ps
```

HTTP постоянно перенаправляется на HTTPS. Оба варианта `www` постоянно
перенаправляются на канонический адрес `https://мойдиван.бел` с сохранением
пути и query string. Постоянный redirect в Traefik имеет код `301`; код `403`
означал бы запрет доступа и не смог бы перенаправить посетителя.

Сертификаты и данные сервисов находятся в именованных Docker volumes. Для
обновления контейнеров повторите команду `up -d --build`; volumes при этом
сохраняются.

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
