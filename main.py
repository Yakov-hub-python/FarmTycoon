import asyncio
import logging
import os
from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

from config import BOT_TOKEN, ADMIN_ID
from handlers.commands.commands import router as command_router
from handlers.callbacks.callbacks import router as callbacks_router
from utils.cron import run_cron

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

bot = Bot(token=str(BOT_TOKEN), default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()


async def root_handler(request: web.Request) -> web.Response:
    return web.Response(text="ok")

async def health_handler(request: web.Request) -> web.Response:
    return web.json_response({"status": "ok"})

async def start_web():
    """HTTP-сервер для healthcheck на Render."""
    app = web.Application()
    app.router.add_get('/', root_handler)
    app.router.add_get('/health', health_handler)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, '0.0.0.0', int(os.getenv("PORT", "8080"))).start()
    logger.info(f"✅ Web на порту {os.getenv('PORT', '8080')}")
    await asyncio.Event().wait()

async def main():
    dp.include_routers(command_router, callbacks_router)
    run_cron(bot)
    asyncio.create_task(start_web())

    try:
        await bot.send_message(chat_id=ADMIN_ID, text='✅ Бот запущен!')
    except Exception as e:
        logger.error(f"Не отправилось админу: {e}")

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Бот остановлен.")