from aiogram import F, Router
from aiogram.types import CallbackQuery
from typing import Literal

from db import get_user, save_user
from logic import upgrades
from logic import format
from utils.funcs import safe_edit
from utils.keyboards import upgrade_kb
from utils.texts import upgrade_text

router = Router(name='lab_callback')

@router.callback_query(F.data == 'lab')
async def show_lab(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    return await safe_edit(callback.message, upgrade_text(user), reply_markup=upgrade_kb(user), parse_mode='HTML')

@router.callback_query(F.data.startswith('lab_'))
async def lab_upgrade(callback: CallbackQuery):
    args = str(callback.data).split('_')
    action: Literal['buy', 'cd', 'poor'] = args[1] #type: ignore
    key: str = args[2]
    user = await get_user(callback.from_user.id)
    if action == 'buy':
        res = upgrades.buy_upgrade(user, key)
        if res['ok']:
            await save_user(user)
            await callback.answer('✅ Куплено!')
            await safe_edit(callback.message, upgrade_text(user), reply_markup=upgrade_kb, parse_mode='HTML')
        else:
            map = {
                'cooldown': f'⏱ Через {format.format_short_time(int(res["left_sec"]))}',  # type: ignore,
                'not_enough_coins': '💰 Не хватает монет',
                'max_level': '✅ Максимум',
                'invalid_key': '❌ Ошибка',
            }
            await callback.answer(map[str(res['error'])] or '❌ Ошибка')
            await safe_edit(callback.message, upgrade_text(user), reply_markup=upgrade_kb, parse_mode='HTML')
        return
    if action == 'cd':
        left = upgrades.get_upgrade_cooldown_left(user, key)
        await callback.answer(f'⏱ Через ${format.format_time(left)}')
        return
    
    if action == 'poor':
        price = upgrades.get_upgrade_price(user, key) or 0
        need = max(0, price - user.coin)
        await callback.answer(f'💰 Не хватает {format.format_number(need)} монет')
        return

@router.callback_query(F.data == 'lab:refresh')
async def update_lab(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    await callback.answer()
    await safe_edit(callback.message, upgrade_text(user), reply_markup=upgrade_kb, parse_mode='HTML')

@router.callback_query(F.data == 'lab:noop')
async def max_lab_upgrade(callback: CallbackQuery):
    await callback.answer('Максимальный уровень')