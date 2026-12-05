import logging

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

import db
from utils.funcs import is_admin

logger = logging.getLogger(__name__)

router = Router(name='reset')


@router.message(Command('reset_stats'))
async def reset_stats_handler(message: Message) -> None:
    '''Команда /reset_stats — сбрасывает рекорды урожая у всех игроков.'''
    if not is_admin(message.from_user.id): #type: ignore
        return

    try:
        data = await db._read_db()
        count = 0

        for user in data.get('users', {}).values():
            user['stats'] = {
                'best_harvest': 0,
                'best_crop': None,
                'best_mutation': None,
                'best_weight': 0,
            }
            count += 1

        await db.save_raw(data)

        await message.reply(
            f'✅ Успешно! Рекорды сброшены у <b>{count}</b> игроков.',
            parse_mode='HTML',
        )
        logger.info('[ADMIN] %s сбросил статистику у %s юзеров.', message.from_user.id, count) #type: ignore

    except Exception as e:
        logger.error('❌ Ошибка сброса stats: %s', e)
        await message.reply('❌ Ошибка при сбросе базы. Проверь логи.')
