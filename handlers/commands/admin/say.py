import asyncio
import logging

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.exceptions import TelegramBadRequest

import db
from utils.funcs import is_admin
from utils.texts import escape_html

logger = logging.getLogger(__name__)
router = Router(name='say')

PAUSE = 0.05


@router.message(Command('say'))
async def say_handler(message: Message) -> None:
    if not is_admin(message.from_user.id):  # type: ignore
        return

    text = ' '.join((message.text or '').split()[1:]).strip()
    if not text:
        await message.reply('❌ Использование: <code>/say Текст сообщения</code>', parse_mode='HTML')
        return

    users = await db.get_all_users()
    await message.reply(f'🚀 Рассылка для {len(users)} игроков...')
    
    use_raw = True
    success, failed = 0, 0
    safe = escape_html(text)
    for user in users:
        try:
            await message.bot.send_message(int(user.id), text if use_raw else safe, parse_mode='HTML')  # type: ignore
            success += 1
        except TelegramBadRequest as e:
            if use_raw and 'can\'t parse entities' in str(e).lower():
                use_raw = False
                try:
                    await message.bot.send_message(int(user.id), safe, parse_mode='HTML')  # type: ignore
                    success += 1
                except Exception as e2:
                    failed += 1
                    logger.warning('[SAY] fallback failed to %s: %s', user.id, e2)
            else:
                failed += 1
                logger.warning('[SAY] failed to %s: %s', user.id, e)
        except Exception as e:
            failed += 1
            logger.warning('[SAY] failed to %s: %s', user.id, e)
        await asyncio.sleep(PAUSE)

    await message.reply(
        f'✅ <b>Рассылка завершена</b>\n\n'
        f'📬 Доставлено: {success}\n'
        f'🚫 Ошибок: {failed}',
        parse_mode='HTML',
    )
