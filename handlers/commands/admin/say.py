import asyncio
import logging

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

import db
from utils.funcs import is_admin

logger = logging.getLogger(__name__)

PAUSE_BETWEEN_SENDS = 0.05  # 50 мс между сообщениями — как в JS

router = Router(name='say')


@router.message(Command('say'))
async def say_handler(message: Message) -> None:
    '''Команда /say <текст> — рассылка сообщения всем игрокам (Markdown).'''
    if not is_admin(message.from_user.id): #type: ignore
        return

    text = ' '.join((message.text or '').split()[1:])

    if not text:
        await message.reply('❌ Использование: <code>/say *Жирный текст* или _курсив_</code>', parse_mode='HTML')
        return

    users = await db.get_all_users()
    await message.reply(f'🚀 Начинаю рассылку для {len(users)} игроков...')

    success = 0
    failed = 0

    for user in users:
        try:
            await message.bot.send_message(int(user.id), text, parse_mode='MarkdownV2')  # type: ignore[union-attr]
            success += 1
        except Exception as e:
            if 'parse entities' in str(e).lower() or "can't parse entities" in str(e).lower():
                # Разметка не распарсилась — отправляем чистый текст без Markdown
                try:
                    await message.bot.send_message(int(user.id), f'📢 {text}')  # type: ignore[union-attr]
                    success += 1
                except Exception:
                    failed += 1
            else:
                failed += 1
        await asyncio.sleep(PAUSE_BETWEEN_SENDS)

    await message.reply(
        f'✅ <b>Рассылка завершена!</b>\n\n'
        f'📬 Доставлено: {success}\n'
        f'🚫 Ошибок: {failed}',
        parse_mode='HTML',
    )
