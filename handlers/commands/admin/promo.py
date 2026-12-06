"""Управление промокодами."""
import logging

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

import db
from utils.funcs import is_admin, parse_int

logger = logging.getLogger(__name__)
router = Router(name='promo')


@router.message(Command('newpromo'))
async def new_promo_handler(message: Message) -> None:
    if not is_admin(message.from_user.id):  # type: ignore
        return

    args = (message.text or '').split()[1:]
    if len(args) < 3:
        await message.reply(
            '❌ <code>/newpromo КОД ТИП КОЛВО [ЛИМИТ]</code>\n'
            'Типы: <code>vip</code>, <code>coins</code>\n'
            'Пример: <code>/newpromo XMAS vip 3 50</code>',
            parse_mode='HTML',
        )
        return

    code = args[0].upper()
    type_ = args[1].lower()
    amount = parse_int(args[2])
    limit = parse_int(args[3]) if len(args) > 3 else 0

    if type_ not in ('vip', 'coins'):
        await message.reply('❌ Тип должен быть <code>vip</code> или <code>coins</code>', parse_mode='HTML')
        return
    if amount is None or amount <= 0:
        await message.reply('❌ Кол-во должно быть числом > 0.')
        return
    if limit is not None and limit < 0:
        await message.reply('❌ Лимит не может быть отрицательным.')
        return

    data = await db.backup_database()
    promos: dict = data.setdefault('promos', {})

    if code in promos:
        existing = promos[code]
        await message.reply(
            f"⚠️ Промокод <b>{code}</b> уже существует!\n\n"
            f"├ Тип: {existing['type']}\n"
            f"├ Кол-во: {existing['amount']}\n"
            f"├ Использовано: {existing['uses']} / {existing['limit'] or '∞'}\n\n"
            f"Удалить: <code>/delpromo {code}</code>",
            parse_mode='HTML',
        )
        return

    promos[code] = {'type': type_, 'amount': amount, 'limit': limit or 0, 'uses': 0}
    await db.save_raw(data)

    logger.info('[ADMIN] %s создал промо %s (%s x%s, лимит %s)',
                message.from_user.id, code, type_, amount, limit)  # type: ignore

    await message.reply(
        f'✅ Промокод <b>{code}</b> создан\n'
        f'├ Тип: {type_} ({amount})\n'
        f'└ Лимит: {limit or "безлимит"}',
        parse_mode='HTML',
    )


@router.message(Command('delpromo'))
async def del_promo_handler(message: Message) -> None:
    if not is_admin(message.from_user.id):  # type: ignore
        return

    args = (message.text or '').split()[1:]
    if not args:
        await message.reply('❌ <code>/delpromo КОД</code>', parse_mode='HTML')
        return

    code = args[0].upper()
    data = await db.backup_database()
    promos: dict = data.get('promos', {})

    if code not in promos:
        await message.reply(f'❌ Промокод <b>{code}</b> не найден.', parse_mode='HTML')
        return

    del promos[code]
    await db.save_raw(data)
    await message.reply(f'✅ Промокод <b>{code}</b> удалён.', parse_mode='HTML')


@router.message(Command('promos'))
async def list_promos_handler(message: Message) -> None:
    if not is_admin(message.from_user.id):  # type: ignore
        return

    data = await db.backup_database()
    promos: dict = data.get('promos', {})
    if not promos:
        await message.reply('📋 Промокодов нет.')
        return

    lines = ['📋 <b>Промокоды</b>\n']
    for code, p in promos.items():
        limit_str = p['limit'] if p['limit'] else '∞'
        lines.append(f"├ <code>{code}</code> — {p['type']} {p['amount']} [{p['uses']}/{limit_str}]")
    await message.reply('\n'.join(lines), parse_mode='HTML')