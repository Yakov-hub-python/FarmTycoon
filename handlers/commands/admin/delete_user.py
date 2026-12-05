import logging

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

import db
from logic import format, time as time_logic
from utils.funcs import is_admin

logger = logging.getLogger(__name__)

DEFAULT_NICKS = ['Игрок', 'unknown']

router = Router(name='delete_user')


@router.message(Command('delete_user'))
async def delete_user_handler(message: Message) -> None:
    if not is_admin(message.from_user.id): #type: ignore
        logger.info('[ADMIN] %s попытался использовать /delete_user без прав.', message.from_user.id) #type: ignore
        return

    # ===== ПАРСИНГ АРГУМЕНТОВ =====
    text = message.text or ''
    parts = text.strip().split()
    arg = parts[1] if len(parts) > 1 else ''
    confirm = 'confirm' in parts

    if not arg:
        await message.reply('👤 Использование: /delete_user <ID | @username | ник> [confirm]')
        return

    users = await db.get_all_users()
    if not users:
        await message.reply('📊 База данных пуста.')
        return

    # ===== ПОИСК =====
    if arg.isdigit():
        found = [u for u in users if str(u.id) == arg]
    else:
        q = arg.lstrip('@').lower()
        found = [
            u for u in users
            if (u.username or '').lower() == q
            or ((u.nickname or '').lower() == q and u.nickname not in DEFAULT_NICKS)
        ]

    # ===== РЕЗУЛЬТАТЫ ПОИСКА =====
    if not found:
        await message.reply(f'❌ Игрок «{arg}» не найден.')
        return

    if len(found) > 1:
        lines = ['⚠️ Найдено несколько игроков, уточните ID:\n']
        for u in found:
            lines.append(f'├ <b>{u.nickname}</b> — ID: <code>{u.id}</code>, баланс: <b>{format.format_short_number(u.coin)}</b>')
        lines.append('└ Чтобы уточнить: /delete_user <code>ID</code>')
        await message.reply('\n'.join(lines), parse_mode='HTML')
        return

    user = found[0]
    now = time_logic.now()

    # ===== КАРТОЧКА И ПОДТВЕРЖДЕНИЕ =====
    if not confirm:
        await message.reply(
            f'📋 <b>Карточка игрока</b>\n\n'
            f'├ Ник: <b>{user.nickname}</b>\n'
            f'├ Username: <b>{user.username}</b>\n'
            f'├ ID: <code>{user.id}</code>\n'
            f'├ Баланс: <b>{format.format_short_number(user.coin)}</b>\n'
            f'├ Слотов: <b>{len(user.slots)}</b>\n'
            f'└ VIP: <b>{format.format_short_time(max(0, user.vip_until - now))}</b>\n\n'
            f'⚠️ Удаление необратимо. Для подтверждения:\n'
            f'<code>/delete_user {user.id} confirm</code>',
            parse_mode='HTML',
        )
        return

    deleted = await db.delete_user(user.id)
    if not deleted:
        await message.reply('❌ Игрок уже не существует (возможно, удалён только что).')
        return

    await message.reply(
        f'✅ Игрок <b>{user.nickname}</b> (ID: <code>{user.id}</code>) удалён навсегда.',
        parse_mode='HTML',
    )
