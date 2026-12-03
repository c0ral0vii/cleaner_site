from __future__ import annotations

import asyncio
import logging
from contextlib import suppress

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.redis import RedisStorage
from aiogram.types import BotCommand

from src.backend.dao import UnitOfWork
from src.bot.middlewares.admin_check_middlewares import AdminCheckMiddleware
from src.bot.notifier import RETRYABLE_STATUSES, notify_order_to_admins
from src.bot.routers.admin_handler import router
from src.config import settings


async def notification_worker() -> None:
    while True:
        async with UnitOfWork() as unit_of_work:
            order_ids = await unit_of_work.orders.list_notification_ids(
                RETRYABLE_STATUSES, max_attempts=5, limit=20
            )
        for order_id in order_ids:
            await notify_order_to_admins(order_id)
        await asyncio.sleep(10)


async def main() -> None:
    if not settings.bot_token:
        raise RuntimeError("BOT_TOKEN не задан")
    if not settings.admin_ids:
        raise RuntimeError("ADMIN_IDS не заданы")

    logging.basicConfig(level=logging.INFO)
    bot = Bot(settings.bot_token)
    storage = RedisStorage.from_url(settings.redis_url)
    dispatcher = Dispatcher(storage=storage)
    admin_middleware = AdminCheckMiddleware(settings.admin_ids)
    dispatcher.message.outer_middleware(admin_middleware)
    dispatcher.callback_query.outer_middleware(admin_middleware)
    dispatcher.include_router(router)
    await bot.set_my_commands(
        [
            BotCommand(command="menu", description="Открыть панель управления"),
            BotCommand(command="settings", description="Настройки сайта"),
            BotCommand(command="help", description="Как работать с ботом"),
            BotCommand(command="cancel", description="Отменить текущий ввод"),
        ]
    )

    worker = asyncio.create_task(notification_worker())
    try:
        await dispatcher.start_polling(bot)
    finally:
        worker.cancel()
        with suppress(asyncio.CancelledError):
            await worker
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
