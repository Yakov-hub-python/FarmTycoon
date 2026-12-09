from aiogram.types import CallbackQuery
from aiogram import F, Router

from db import get_user, save_user
from logic.lootbox import open_lootbox
from logic.format import format_short_number
from utils.texts import lootbox_text
from utils.keyboards import lootbox_kb
from utils.funcs import safe_edit

router = Router(name='lootbox_callback')

@router.callback_query(F.data == 'lootbox')
async def show_lootbox_menu(callback: CallbackQuery):
    await callback.answer()
    user = await get_user(callback.from_user.id)
    await safe_edit(callback.message, lootbox_text(user), parse_mode='HTML', reply_markup=lootbox_kb(user))

@router.callback_query(F.data.startswith('lootbox_open:'))
async def show_lootbox_opening(callback: CallbackQuery):
    lootbox_key = str(callback.data).split(':')[1]
    user = await get_user(callback.from_user.id)
    result = open_lootbox(user, lootbox_key)
    if not result['ok']:
        if result['error'] == 'not_enough_coins':
            return await callback.answer(f'❌ Недостаточно монет. Нужно {format_short_number(result['price'])} монет', show_alert=True)
        elif result['error'] == 'invalid_lootbox':
            return await callback.answer(f'❌ Неверный кейс', show_alert=True)
        elif result['error'] == 'empty_drops':
            return await callback.answer(f'❌ Ошибка в конфиге', show_alert=True)
        elif result['error'] == 'empty_seed_pool':
            return await callback.answer(f'❌ Ошибка в конфиге', show_alert=True)
        print('Unknown lootbox error:', result['error'])
        return await callback.answer('❌ Неизвестная ошибка', show_alert=True)
    await save_user(user)
    await callback.answer(f'{result['text']}', show_alert=True)
    await show_lootbox_menu(callback)