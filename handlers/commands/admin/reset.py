"""Команда /reset_stats — сброс рекордов урожая."""
import asyncio
import json
import logging
from pathlib import Path

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

import config
import db
from utils.funcs import is_admin

logger = logging.getLogger(__name__)
router = Router(name='reset')


@router.message(Command('reset_stats'))
async def reset_stats_handler(message: Message) -> None:
    if not is_admin(message.from_user.id):  # type: ignore
        return

    data = await db.backup_database()
    users = data.get('users', {})
    if not users:
        await message.reply('📊 База пуста.')
        return

    # Бэкап перед сбросом
    bak = Path(config.DB_PATH).with_suffix('.json.before_reset')
    try:
        await asyncio.to_thread(
            bak.write_text,
            json.dumps(data, ensure_ascii=False, indent=2),
            'utf-8',
        )
    except Exception as e:
        await message.reply(f'❌ Не удалось создать бэкап: {e}')
        return

    for u in users.values():
        u['stats'] = {
            'best_harvest': 0, 'best_crop': None,
            'best_mutation': None, 'best_weight': 0,
        }

    await db.save_raw(data)
    logger.info('[ADMIN] %s сбросил stats у %s юзеров', message.from_user.id, len(users))  # type: ignore

    await message.reply(
        f'✅ Рекорды сброшены у <b>{len(users)}</b> игроков.\n'
        f'📀 Бэкап: <code>{bak.name}</code>',
        parse_mode='HTML',
    )