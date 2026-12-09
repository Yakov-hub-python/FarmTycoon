from aiogram import F, Router
from aiogram.types import CallbackQuery

from db import get_user, save_user
from logic import upgrades
from logic import format
from utils.funcs import safe_edit
from utils.keyboards import lab_kb, lab_main_kb
from utils.texts import lab_main_menu_text, lab_business_text, lab_farm_text

router = Router(name='lab_callback')

FARM_KEYS = {'genetics', 'selection', 'agronomy', 'land'}


# 1. Главное меню лаборатории
@router.callback_query(F.data == 'lab')
async def show_lab(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    await callback.answer()
    await safe_edit(
        callback.message,
        lab_main_menu_text(user),
        reply_markup=lab_main_kb(),
        parse_mode='HTML'
    )


# 2. Переключение вкладок
@router.callback_query(F.data.startswith('lab_tab:'))
async def switch_lab_tab(callback: CallbackQuery):
    await callback.answer()
    tab = callback.data.removeprefix('lab_tab:')   # 'farm' | 'business'
    user = await get_user(callback.from_user.id)

    text = lab_business_text(user) if tab == 'business' else lab_farm_text(user)
    await safe_edit(
        callback.message,
        text,
        reply_markup=lab_kb(user, tab=tab),
        parse_mode='HTML'
    )


# 3. Покупка улучшения
@router.callback_query(F.data.startswith('lab_buy_'))
async def buy_lab_upgrade(callback: CallbackQuery):
    key = callback.data.removeprefix('lab_buy_')   # ← фикс: не split('_')[2]
    user = await get_user(callback.from_user.id)

    res = upgrades.buy_upgrade(user, key)
    if res['ok']:
        await save_user(user)
        await callback.answer('✅ Куплено!')
    else:
        error_map = {
            'cooldown': f'⏱ Через {format.format_short_time(int(res.get("left_sec", 0)))}',
            'not_enough_coins': '💰 Не хватает монет',
            'max_level': '✅ Максимум',
            'invalid_key': '❌ Ошибка',
        }
        msg = error_map.get(str(res['error']), '❌ Ошибка')
        await callback.answer(msg, show_alert=True)

    tab = 'farm' if key in FARM_KEYS else 'business'
    text = lab_business_text(user) if tab == 'business' else lab_farm_text(user)
    await safe_edit(
        callback.message,
        text,
        reply_markup=lab_kb(user, tab=tab),
        parse_mode='HTML'
    )


# 4. Алерты: кулдаун и нехватка монет
@router.callback_query(F.data.startswith('lab_cd_') | F.data.startswith('lab_poor_'))
async def lab_alert(callback: CallbackQuery):
    data = callback.data
    if data.startswith('lab_cd_'):
        action = 'cd'
        key = data.removeprefix('lab_cd_')          # ← фикс
    else:
        action = 'poor'
        key = data.removeprefix('lab_poor_')        # ← фикс

    user = await get_user(callback.from_user.id)

    if action == 'cd':
        left = upgrades.get_upgrade_cooldown_left(user, key)
        await callback.answer(f'⏱ Через {format.format_time(left)}', show_alert=True)
    else:
        price = upgrades.get_upgrade_price(user, key) or 0
        need = max(0, price - user.coin)
        await callback.answer(f'💰 Не хватает {format.format_number(need)} монет', show_alert=True)


@router.callback_query(F.data == 'lab:noop')
async def lab_noop(callback: CallbackQuery):
    await callback.answer('Вы уже на этой вкладке 😉')