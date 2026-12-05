import asyncio
import json
import logging
from pathlib import Path
from datetime import datetime

from aiogram import Bot
from aiogram.exceptions import TelegramForbiddenError
from aiogram.types import FSInputFile

import config
import db
import logic.time as time_logic
import logic.reminder as reminder_logic
import utils.texts as texts
import utils.keyboards as kb

logger = logging.getLogger(__name__)

HOUR = 60 * 60
DAY = 24 * HOUR
FIRST_RUN_DELAY = 60
MAX_BACKUP_SIZE = 45 * 1024 * 1024
BACKUPS_TO_KEEP = 7

# ---------- БЭКАП ----------
async def backup_cron(bot: Bot):
    logger.info("📦 [BACKUP] Запуск ежедневного бэкапа")
    
    if not config.DB_PATH:
        logger.error("❌ [BACKUP] DB_PATH не задан в config")
        return
    if not config.ADMIN_ID or config.ADMIN_ID == '0':
        logger.error("❌ [BACKUP] ADMIN_ID не задан в config")
        return

    db_path = Path(config.DB_PATH)
    if not db_path.exists():
        logger.error(f"❌ [BACKUP] Не читается {config.DB_PATH}: файл не найден")
        return

    stats_size = db_path.stat().st_size

    # Защита от слишком большого файла
    if stats_size > MAX_BACKUP_SIZE:
        size_mb = stats_size / 1024 / 1024
        logger.error(f"❌ [BACKUP] Файл слишком большой: {size_mb:.1f} MB")
        try:
            await bot.send_message(
                config.ADMIN_ID,
                f"⚠️ Бэкап не отправлен: файл {size_mb:.1f} MB превышает лимит 45 MB"
            )
        except Exception:
            pass
        return

    # Читаем и проверяем JSON до отправки
    try:
        raw = db_path.read_text(encoding='utf-8')
        parsed = json.loads(raw)
    except Exception as e:
        logger.error(f"❌ [BACKUP] Ошибка чтения или битый JSON: {e}")
        return

    user_count = len(parsed.get("users", {}))
    now = datetime.now()
    stamp = now.strftime("%Y-%m-%dT%H-%M")
    filename = f"backup_{stamp}.json"

    # Копия на диск + ротация (страховка)
    try:
        backups_dir = db_path.parent / "backups"
        backups_dir.mkdir(parents=True, exist_ok=True)
        
        backup_file_path = backups_dir / filename
        backup_file_path.write_text(raw, encoding='utf-8')

        # Ротация (удаляем старые)
        files = sorted(
            [f for f in backups_dir.iterdir() if f.name.startswith("backup_") and f.suffix == ".json"]
        )
        while len(files) > BACKUPS_TO_KEEP:
            oldest = files.pop(0)
            oldest.unlink(missing_ok=True)
            
    except Exception as e:
        logger.warning(f"⚠️ [BACKUP] Не удалось сохранить на диск: {e}")

    # Отправка в ЛС админу
    try:
        document = FSInputFile(db_path, filename=filename)
        caption = (
            f"📦 <b>Автобэкап Farm Tycoon</b>\n\n"
            f"👥 Юзеров: {user_count}\n"
            f"📅 {now.strftime('%d.%m.%Y, %H:%M:%S')}\n"
            f"📁 {filename}\n"
            f"💾 {stats_size / 1024:.1f} KB"
        )
        
        await bot.send_document(
            chat_id=config.ADMIN_ID,
            document=document,
            caption=caption,
            parse_mode="HTML"
        )
        logger.info(f"✅ [BACKUP] Отправлен: {filename} ({user_count} юзеров)")
        
    except Exception as e:
        logger.error(f"❌ [BACKUP] Ошибка отправки: {e}")
        try:
            await bot.send_message(config.ADMIN_ID, f"❌ Бэкап не отправлен: {e}")
        except Exception:
            pass


# ---------- НАПОМИНАНИЯ ----------
async def reminder_tick(bot: Bot):
    now = time_logic.now()
    
    # Проверка на тихие часы
    if reminder_logic.is_quiet_hours(now):
        return 

    users = await db.get_all_users()

    for cached_user in users:
        # Заново достаем юзера из базы, чтобы взять актуальные данные
        user = await db.get_user(cached_user.id)
        if not user or not user.remind_enabled:
            continue

        ready_slots = reminder_logic.get_ready_slots(user)
        
        if len(ready_slots) == 0:
            if user.remind_count > 0 or user.remind_next_at != 0:
                reminder_logic.reset_batch(user) 
                await db.save_user(user)
            continue

        verdict = reminder_logic.can_remind(user, now)
        if not verdict.get("ok"):
            logger.debug(f"[REMIND] {user.id}: skip → {verdict.get('error')}")
            continue

        try:
            # В Python задержка делается через await asyncio.sleep
            await asyncio.sleep(0.05)
            
            await bot.send_message(
                chat_id=user.id,
                text=texts.remind_text(ready_slots),
                parse_mode="HTML",
                reply_markup=kb.remind_kb()
            )
            
        except TelegramForbiddenError:
            # Если бот заблокирован (403), отключаем напоминания
            logger.info(f"[REMIND] {user.id}: Бот заблокирован, отключаем напоминания.")
            user.remind_enabled = False
            await db.save_user(user)
            continue
        except Exception as e:
            logger.error(f"[REMIND] {user.id}: send error {e}")
            continue

        # Если сообщение успешно ушло
        reminder_logic.mark_sent(user, now)
        await db.save_user(user)


# ---------- ЗАПУСК ЗАДАЧ ----------
async def _delayed_backup(bot: Bot, delay: int):
    await asyncio.sleep(delay)
    await backup_cron(bot)

async def _delayed_reminder(bot: Bot, delay: int):
    await asyncio.sleep(delay)
    await reminder_tick(bot)

async def _loop_reminders(bot: Bot):
    while True:
        await asyncio.sleep(config.REMINDER["CHECK_INTERVAL_SEC"])
        try:
            await reminder_tick(bot)
        except Exception as e:
            logger.error(f"[REMIND] Ошибка в цикле: {e}")

async def _loop_backups(bot: Bot):
    while True:
        await asyncio.sleep(DAY / 3)
        try:
            await backup_cron(bot)
        except Exception as e:
            logger.error(f"[BACKUP] Ошибка в цикле: {e}")

def run_cron(bot: Bot):
    """
    Запускает фоновые задачи. 
    Вызывается в main.py через asyncio.create_task(run_cron(...))
    или напрямую (функция синхронная, но внутри создает таски).
    """
    # Запускаем первые задачи с задержкой (не блокируя основной поток)
    asyncio.create_task(_delayed_backup(bot, FIRST_RUN_DELAY))
    asyncio.create_task(_delayed_reminder(bot, 10))
    
    # Запускаем бесконечные циклы
    asyncio.create_task(_loop_backups(bot))
    asyncio.create_task(_loop_reminders(bot))