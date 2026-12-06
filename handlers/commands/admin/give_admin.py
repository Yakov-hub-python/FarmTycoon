import asyncio
import json
import logging
import time as _time
from pathlib import Path

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

import config
import db
from logic import format, vip
from utils.funcs import find_users, is_admin, parse_int

logger = logging.getLogger(__name__)
router = Router(name='give_admin')

# Лимиты на одну выдачу
LIMITS = {
    'coins': {'min': 1, 'max': 1_000_000_000},
    'vip':   {'min': 1, 'max': 365},
}

# Лимиты для /giveall (массовой)
GIVEALL_LIMITS = {
    'coins': {'min': 1, 'max': 100_000},
    'vip':   {'min': 1, 'max': 30},
}


async def _resolve_target(message: Message, target_query: str | None):
    """
    Определяет целевого игрока.
    Возвращает (user, error_text). Одно из двух всегда None.
    """
    # Режим reply
    if target_query is None:
        replied = message.reply_to_message
        if not replied or not replied.from_user:
            return None, (
                '❌ Укажи игрока: <code>/give_admin coins 5000 @user</code>\n'
                'Или ответь на его сообщение и напиши <code>/give_admin coins 5000</code>'
            )
        user = await db.get_user(replied.from_user.id)
        if not user:
            return None, '❌ Игрок из reply не найден в базе.'
        return user, None

    # Поиск по ID / username / нику
    all_users = await db.get_all_users()
    found = find_users(target_query, all_users)

    if not found:
        return None, f'❌ Игрок «{target_query}» не найден.'
    if len(found) > 1:
        lines = [f'⚠️ Найдено {len(found)} игроков, уточни ID:\n']
        for u in found[:5]:
            lines.append(f'├ {u.nickname} — <code>{u.id}</code>')
        lines.append(f'└ Используй: <code>/give_admin coins 5000 {found[0].id}</code>')
        return None, '\n'.join(lines)

    return found[0], None


@router.message(Command('give_admin'))
async def give_admin_handler(message: Message) -> None:
    if not is_admin(message.from_user.id):  # type: ignore
        return

    args = (message.text or '').split()[1:]

    if not args:
        await message.reply(
            '❌ <b>Использование:</b>\n\n'
            '<code>/give_admin coins 5000 @user</code> — монеты\n'
            '<code>/give_admin vip 3 @user</code> — VIP\n'
            '<code>/give_admin 5000 @user</code> — монеты (старый формат)\n'
            '<code>/give_admin coins 5000</code> — ответом на сообщение',
            parse_mode='HTML',
        )
        return

    # Определяем тип
    first = args[0].lower()
    if first in ('coins', 'coin'):
        type_ = 'coins'
        args = args[1:]
    elif first == 'vip':
        type_ = 'vip'
        args = args[1:]
    else:
        type_ = 'coins'

    if not args:
        await message.reply('❌ Не указана сумма.')
        return

    amount = parse_int(args[0])
    if amount is None:
        await message.reply(f'❌ Сумма должна быть числом. Получено: «{args[0]}»')
        return

    target_query = ' '.join(args[1:]).strip() or None

    # Проверка лимитов
    lim = LIMITS[type_]
    if type_ == 'coins':
        if abs(amount) < lim['min'] or abs(amount) > lim['max']:
            await message.reply(
                f"❌ Для монет допустимо от {format.format_number(lim['min'])} "
                f"до {format.format_short_number(lim['max'])}."
            )
            return
    else:
        if amount < lim['min'] or amount > lim['max']:
            await message.reply(f"❌ Для VIP допустимо от {lim['min']} до {lim['max']} дней.")
            return

    # Находим игрока
    target, error = await _resolve_target(message, target_query)
    if error:
        await message.reply(error, parse_mode='HTML')
        return
    assert target is not None

    # Выдача
    before = target.coin if type_ == 'coins' else target.vip_until

    if type_ == 'coins':
        target.coin += amount
        if target.coin < 0:
            target.coin = 0
    else:
        vip.add_vip_days(target, amount, f'admin_give by {message.from_user.id}')  # type: ignore

    await db.save_user(target)

    logger.info(
        '[ADMIN] %s выдал %s=%s игроку %s (%s)',
        message.from_user.id, type_, amount, target.id, target.nickname,  # type: ignore
    )

    # Ответ
    if type_ == 'coins':
        sign = '+' if amount >= 0 else ''
        detail = (
            f"💰 Монеты: <b>{sign}{format.format_number(amount)}</b>\n"
            f"├ Было: {format.format_short_number(before)}\n"
            f"└ Стало: <b>{format.format_short_number(target.coin)}</b>"
        )
    else:
        left = max(0, target.vip_until - int(_time.time()))
        detail = (
            f"👑 VIP: <b>+{amount} дн.</b>\n"
            f"└ Теперь: <b>{format.format_short_time(left)}</b>"
        )

    await message.reply(
        f"✅ <b>Выдано</b>\n\n"
        f"👤 Игрок: <b>{target.nickname}</b> (<code>{target.id}</code>)\n"
        f"{detail}",
        parse_mode='HTML',
    )


@router.message(Command('giveall'))
async def giveall_handler(message: Message) -> None:
    if not is_admin(message.from_user.id):  # type: ignore
        return

    args = (message.text or '').split()[1:]
    if len(args) < 2:
        await message.reply(
            '❌ Формат: <code>/giveall &lt;coins|vip&gt; &lt;amount&gt;</code>\n'
            'Пример: <code>/giveall vip 3</code>',
            parse_mode='HTML',
        )
        return

    type_ = args[0].lower()
    if type_ not in GIVEALL_LIMITS:
        await message.reply('❌ Тип должен быть <code>coins</code> или <code>vip</code>', parse_mode='HTML')
        return

    amount = parse_int(args[1])
    if amount is None or amount <= 0:
        await message.reply('❌ Сумма должна быть целым числом > 0.')
        return

    lim = GIVEALL_LIMITS[type_]
    if amount < lim['min'] or amount > lim['max']:
        await message.reply(
            f"❌ Для {type_} допустимо от {lim['min']} до {format.format_number(lim['max'])}."
        )
        return

    users = await db.get_all_users()
    if not users:
        await message.reply('❌ В базе нет игроков.')
        return

    # Бэкап перед массовой операцией
    bak = Path(config.DB_PATH).with_suffix('.json.before_giveall')
    try:
        await asyncio.to_thread(
            bak.write_text,
            json.dumps(await db.backup_database(), ensure_ascii=False, indent=2),
            'utf-8',
        )
        logger.info('[GIVEALL] Бэкап: %s', bak)
    except Exception as e:
        await message.reply(f'❌ Не удалось создать бэкап: {e}')
        return

    sent, failed = 0, 0
    for user in users:
        try:
            if type_ == 'vip':
                vip.add_vip_days(user, amount, 'admin_giveall')
            else:
                user.coin += amount
            await db.save_user(user)
            sent += 1
        except Exception as e:
            failed += 1
            logger.error('[GIVEALL] failed user=%s: %s', user.id, e)

    await message.reply(
        f"✅ <b>Готово</b>\n\n"
        f"Тип: {'👑 VIP' if type_ == 'vip' else '💰 Монеты'}\n"
        f"Сумма: <b>{amount}</b>\n"
        f"Получили: <b>{sent}</b>\n"
        f"Ошибок: <b>{failed}</b>\n"
        f"Бэкап: <code>{bak.name}</code>",
        parse_mode='HTML',
    )