import logging

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

import db
from logic import format, vip
from utils.funcs import is_admin

logger = logging.getLogger(__name__)

LIMITS = {
    'vip':  {'min': 1, 'max': 30,        'label': 'дн.'},
    'coin': {'min': 1, 'max': 1_000_000, 'label': 'монет'},
}

router = Router(name='give_admin')


def _parse_int(raw: str | None) -> int | None:
    '''Аналог parseInt: возвращает int или None, если это не число.'''
    if raw is None:
        return None
    try:
        return int(raw)
    except ValueError:
        return None


@router.message(Command('give_admin'))
async def give_coins_handler(message: Message) -> None:
    if not is_admin(message.from_user.id): #type: ignore
        return

    args = (message.text or '').split()[1:]
    target_id: int | None
    amount: int | None

    if message.reply_to_message and message.reply_to_message.from_user:
        target_id = message.reply_to_message.from_user.id
        amount = _parse_int(args[0] if args else None)
    elif len(args) >= 2:
        target_id = _parse_int(args[0])
        amount = _parse_int(args[1])
    else:
        await message.reply(
            '❌ Использование:\n'
            '1. Ответь на сообщение игрока и напиши <code>/give_admin 5000</code>\n'
            '2. Или напиши <code>/give_admin 123456789 5000</code>',
            parse_mode='HTML',
        )
        return

    if amount is None or amount == 0:
        await message.reply('❌ Сумма должна быть числом (и не нулём).')
        return
    if target_id is None:
        await message.reply('❌ ID игрока должен быть числом.')
        return

    user = await db.get_user(target_id)
    if not user:
        await message.reply(f'❌ Игрок <code>{target_id}</code> не найден в базе.', parse_mode='HTML')
        return

    user.coin += amount
    if user.coin < 0:
        user.coin = 0  # Отрицательный баланс запрещён

    await db.save_user(user)

    await message.reply(
        f'✅ Игроку <code>{target_id}</code> выдано <b>{amount}</b> монет.\n'
        f'Текущий баланс: {user.coin}',
        parse_mode='HTML',
    )


@router.message(Command('giveall'))
async def giveall_handler(message: Message) -> None:
    # Тихая проверка админа — не палим команду
    if not is_admin(message.from_user.id): #type: ignore
        return

    args = (message.text or '').split()[1:]
    type_ = args[0] if args else None
    amount_raw = args[1] if len(args) > 1 else None

    # ===== ВАЛИДАЦИЯ =====
    if not type_ or not amount_raw:
        await message.reply(
            '❌ Формат: <code>/giveall &lt;vip|coin&gt; &lt;amount&gt;</code>\n'
            'Пример: <code>/giveall vip 3</code>',
            parse_mode='HTML',
        )
        return

    if type_ not in ('vip', 'coin'):
        await message.reply('❌ Тип должен быть <code>vip</code> или <code>coin</code>', parse_mode='HTML')
        return

    amount = _parse_int(amount_raw)
    if amount is None or amount <= 0:
        await message.reply('❌ Amount должен быть целым числом > 0')
        return

    lim = LIMITS[type_]
    if amount < lim['min'] or amount > lim['max']:
        await message.reply(
            f"❌ Для <b>{type_}</b> допустимо от {lim['min']} до {format.format_number(lim['max'])} {lim['label']}",
            parse_mode='HTML',
        )
        return

    # ===== ВЫПОЛНЕНИЕ =====
    users = await db.get_all_users()
    if not users:
        await message.reply('❌ В базе нет игроков')
        return

    sent = 0
    skipped = 0
    errors: list[str] = []

    for user in users:
        try:
            if type_ == 'vip':
                vip.add_vip_days(user, amount, 'admin_giveall')
            else:
                user.coin = (user.coin or 0) + amount
            await db.save_user(user)
            sent += 1
            logger.info('[GIVEALL] user=%s type=%s amount=%s by=%s', user.id, type_, amount, message.from_user.id) #type: ignore
        except Exception as e:
            skipped += 1
            errors.append(f'{user.id}: {e}')
            logger.error('[GIVEALL] failed user=%s: %s', user.id, e)

    # ===== ОТЧЁТ =====
    type_label = '👑 VIP' if type_ == 'vip' else '💰 Монеты'
    amount_label = f'+{amount} дн.' if type_ == 'vip' else f'+{format.format_number(amount)} монет'

    report = (
        f'✅ <b>Готово</b>\n\n'
        f'Тип: {type_label}\n'
        f'Количество: <b>{amount_label}</b>\n'
        f'Получили: <b>{sent}</b>\n'
        f'Пропущено: <b>{skipped}</b>\n'
        f'Всего: <b>{len(users)}</b>'
    )
    if 0 < len(errors) <= 5:
        report += '\n\n⚠️ Ошибки:\n<code>' + '\n'.join(errors) + '</code>'

    await message.reply(report, parse_mode='HTML')
