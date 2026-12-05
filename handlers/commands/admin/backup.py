import asyncio
import json
import logging
from datetime import datetime, timezone, timedelta
from pathlib import Path

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message, FSInputFile

import config
from utils.funcs import is_admin

logger = logging.getLogger(__name__)

TZ = timezone(timedelta(hours=3))  # UTC+3 — как во всём проекте

router = Router(name='backup')


@router.message(Command('backup'))
async def backup_handler(message: Message) -> None:
    '''Команда /backup — отправляет database.json админу.'''
    if not is_admin(message.from_user.id): #type: ignore
        await message.reply('⛔ Доступ запрещён')
        return

    logger.info('📦 [BACKUP] Запрос от %s', message.from_user.id) #type: ignore

    db_path = Path(config.DB_PATH)
    try:
        raw = await asyncio.to_thread(db_path.read_text, encoding='utf-8')
    except OSError as e:
        logger.error('❌ [BACKUP] Не читается %s: %s', db_path, e)
        await message.reply('❌ Файл базы не найден или недоступен')
        return

    # Проверяем, что это валидный JSON (чтобы не отправить мусор)
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as e:
        logger.error('❌ [BACKUP] Битый JSON: %s', e)
        await message.reply('❌ Файл базы повреждён, отправить нельзя')
        return

    user_count = len(parsed.get('users', {}))
    now = datetime.now(TZ)
    stamp = now.strftime('%Y-%m-%dT%H-%M')
    filename = f'backup_{stamp}.json'

    try:
        await message.answer_document(
            FSInputFile(db_path, filename=filename),
            caption=(
                f'📦 <b>Бэкап Farm Tycoon</b>\n\n'
                f'👥 Юзеров: {user_count}\n'
                f'📅 {now.strftime("%d.%m.%Y %H:%M")}\n'
                f'📁 {filename}'
            ),
            parse_mode='HTML',
        )
        logger.info('✅ [BACKUP] Отправлен: %s (%s юзеров)', filename, user_count)
    except Exception as e:
        logger.error('❌ [BACKUP] Ошибка отправки: %s', e)
        await message.reply(f'❌ Не удалось отправить файл: {e}')
