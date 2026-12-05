import logging

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

import db
from utils.funcs import is_admin

logger = logging.getLogger(__name__)

router = Router(name='promo')


def _parse_int(raw: str | None) -> int | None:
    try:
        return int(raw) if raw is not None else None
    except ValueError:
        return None


@router.message(Command('newpromo'))
async def new_promo_handler(message: Message) -> None:
    '''Команда /newpromo КОД ТИП КОЛВО [ЛИМИТ] — создаёт промокод в базе.'''
    if not is_admin(message.from_user.id): #type: ignore
        return

    # Формат: /newpromo <код> <тип> <кол-во> <лимит>
    # Пример: /newpromo XMAS vip 3 50
    args = (message.text or '').split()[1:]

    if len(args) < 3:
        await message.reply(
            '❌ Использование: <code>/newpromo КОД ТИП КОЛВО [ЛИМИТ]</code>\nТипы: vip, coins',
            parse_mode='HTML',
        )
        return

    code = args[0].upper()
    type_ = args[1].lower()
    amount = _parse_int(args[2])
    limit = _parse_int(args[3]) if len(args) > 3 else 0  # 0 = безлимит

    if type_ not in ('vip', 'coins'):
        await message.reply('❌ Тип должен быть vip или coins')
        return
    if amount is None or amount <= 0:
        await message.reply('❌ Количество должно быть числом > 0')
        return

    try:
        data = await db._read_db()

        promos: dict = data.setdefault('promos', {})
        promos[code] = {'type': type_, 'amount': amount, 'limit': limit, 'uses': 0}

        await db.save_raw(data)

        await message.reply(
            f'✅ Промокод <b>{code}</b> создан!\n'
            f'Тип: {type_} ({amount})\n'
            f'Лимит: {"безлимит" if limit == 0 else limit}',
            parse_mode='HTML',
        )
        logger.info('[ADMIN] %s создал промокод %s (%s x%s, лимит %s)',
                    message.from_user.id, code, type_, amount, limit) #type: ignore
    except Exception as e:
        logger.exception('Ошибка создания промокода: %s', e)
        await message.reply('❌ Ошибка создания промокода')
