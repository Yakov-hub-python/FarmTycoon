import asyncio

from aiogram.types import CallbackQuery
from aiogram import F, Router

from config import DAY
from db import get_user, save_user
from logic.lootbox import open_lootbox
from logic.format import format_short_number, format_short_time
from logic.time import now
from models import User
from utils.texts import lootbox_text
from utils.keyboards import lootbox_kb
from utils.funcs import safe_edit

router = Router(name='lootbox_callback')
_daily_case_lock = asyncio.Lock()

async def _render_lootbox_menu(callback: CallbackQuery, user: User) -> None:
    await safe_edit(callback.message, lootbox_text(user), parse_mode='HTML', reply_markup=lootbox_kb(user))

async def _open_and_save(user_id: int, lootbox_key: str) -> tuple[User, dict]:
    user = await get_user(user_id)
    result = open_lootbox(user, lootbox_key)
    if result['ok']:
        await save_user(user)
    return user, result

@router.callback_query(F.data == 'lootbox')
async def show_lootbox_menu(callback: CallbackQuery):
    await callback.answer()
    user = await get_user(callback.from_user.id)
    await _render_lootbox_menu(callback, user)

@router.callback_query(F.data.startswith('lootbox_open:'))
async def show_lootbox_opening(callback: CallbackQuery):
    lootbox_key = str(callback.data).split(':')[1]
    if lootbox_key == 'daily':
        async with _daily_case_lock:
            user, result = await _open_and_save(callback.from_user.id, lootbox_key)
    else:
        user, result = await _open_and_save(callback.from_user.id, lootbox_key)

    if not result['ok']:
        if result['error'] == 'not_enough_coins':
            return await callback.answer(f'❌ Недостаточно монет. Нужно {format_short_number(result['price'])} монет', show_alert=True)
        elif result['error'] == 'daily_already_claimed':
            remaining = max(0, user.last_free_case + DAY - now())
            return await callback.answer(
                f'⏳ Бесплатный кейс будет доступен через {format_short_time(remaining, max_units=1)}',
                show_alert=True
            )
        elif result['error'] == 'invalid_lootbox':
            return await callback.answer(f'❌ Неверный кейс', show_alert=True)
        elif result['error'] == 'empty_drops':
            return await callback.answer(f'❌ Ошибка в конфиге', show_alert=True)
        elif result['error'] == 'empty_seed_pool':
            return await callback.answer(f'❌ Ошибка в конфиге', show_alert=True)
        print('Unknown lootbox error:', result['error'])
        return await callback.answer('❌ Неизвестная ошибка', show_alert=True)

    await callback.answer(f'{result['text']}', show_alert=True)
    await _render_lootbox_menu(callback, user)

@router.callback_query(F.data == 'lootbox:daily_claimed_noop')
async def show_daily_case_cooldown(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    remaining = max(0, user.last_free_case + DAY - now())
    if remaining > 0:
        return await callback.answer(
            f'⏳ Бесплатный кейс будет доступен через {format_short_time(remaining, max_units=1)}',
            show_alert=True
        )

    await callback.answer()
    await _render_lootbox_menu(callback, user)