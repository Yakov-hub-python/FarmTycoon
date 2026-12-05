import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

from config import BOT_TOKEN, ADMIN_ID
from handlers.commands.commands import router as command_router
from handlers.callbacks.callbacks import router as callbacks_router
from utils.cron import run_cron

# Настраиваем логирование (чтобы видеть ошибки в консоли Render)
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

bot = Bot(
    token=str(BOT_TOKEN),
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher()

async def main():
    logger.info('Подключение роутеров...')
    dp.include_routers(command_router, callbacks_router)
    
    logger.info('Включение Cron-задач...')
    run_cron(bot)
    
    try:
        await bot.send_message(chat_id=ADMIN_ID, text='✅ Бот запущен и готов к работе!')
    except Exception as e:
        logger.error(f"Не удалось отправить сообщение админу: {e}")
        
    logger.info('Запуск бота (Polling)!')
    await bot.delete_webhook(drop_pending_updates=True)
    
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Бот остановлен.")