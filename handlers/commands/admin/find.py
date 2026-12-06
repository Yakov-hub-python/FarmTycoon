import logging

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

import db
from logic import format, time as time_logic, vip
from models import User
from utils.funcs import find_users, is_admin
from utils.texts import display_name

logger = logging.getLogger(__name__)
router = Router(name='find')


def _user_card(user: User) -> str:
    """Карточка игрока для админа."""
    now = time_logic.now()
    vip_text = (
        f"👑 VIP ещё {format.format_short_time(user.vip_until - now)}"
        if vip.is_vip_active(user) else "❌ VIP не активен"
    )
    busy = sum(1 for s in user.slots if s is not None)
    reg_days = (now - user.created_at) // 86400 if user.created_at else 0

    return (
        f"📋 <b>Карточка игрока</b>\n\n"
        f"🏷 Ник: <b>{display_name(user)}</b>\n"
        f"👤 Username: @{user.username}\n"
        f"🆔 ID: <code>{user.id}</code>\n"
        f"📅 На ферме: {reg_days} дн.\n\n"
        f"💰 Баланс: <b>{format.format_short_number(user.coin)}</b>\n"
        f"🌱 Слотов: <b>{busy}/{len(user.slots)}</b>\n"
        f"{vip_text}\n\n"
        f"🧬 Генетика: {user.upgrades.genetics}/8\n"
        f"🌾 Селекция: {user.upgrades.selection}/8\n"
        f"⏱ Агрономия: {user.upgrades.agronomy}/4\n"
        f"🟫 Земля: {user.upgrades.land}/4\n\n"
        f"🤝 Рефералов: <b>{user.referral_count}</b>\n"
        f"🏆 Рекорд: {format.format_short_number(user.stats.best_harvest)}"
    )


@router.message(Command('find'))
async def find_handler(message: Message) -> None:
    if not is_admin(message.from_user.id):  # type: ignore
        return

    args = (message.text or '').split()[1:]
    if not args:
        await message.reply(
            '❌ Использование: <code>/find &lt;ID | @username | ник&gt;</code>\n'
            'Пример: <code>/find 5685152704</code>',
            parse_mode='HTML',
        )
        return

    query = ' '.join(args)
    users = await db.get_all_users()
    found = find_users(query, users)

    if not found:
        await message.reply(f'❌ Игрок «{query}» не найден.')
        return

    if len(found) > 1:
        lines = [f'⚠️ Найдено {len(found)} игроков, уточните ID:\n']
        for u in found[:10]:
            lines.append(
                f"├ <b>{u.nickname}</b> — <code>{u.id}</code>, "
                f"баланс: {format.format_short_number(u.coin)}"
            )
        if len(found) > 10:
            lines.append(f"└ ... и ещё {len(found) - 10}")
        await message.reply('\n'.join(lines), parse_mode='HTML')
        return

    await message.reply(_user_card(found[0]), parse_mode='HTML')