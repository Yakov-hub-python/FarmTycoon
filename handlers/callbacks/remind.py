from aiogram.types import CallbackQuery
from aiogram import F, Router

from db import get_user, save_user
from utils.texts import remind_status_text
from utils.keyboards import remind_menu_kb
from utils.funcs import safe_edit

router = Router(name='remind_callback')

@router.callback_query(F.data == 'remind_off')
async def remind_off(callback: CallbackQuery):
    await callback.answer()
    user = await get_user(callback.from_user.id)
    user.remind_enabled = False
    await save_user(user)
    await safe_edit(callback.message, remind_status_text(user), parse_mode='HTML', reply_markup=remind_menu_kb(user))

@router.callback_query(F.data == 'remind_on')
async def remind_on(callback: CallbackQuery):
    await callback.answer()
    user = await get_user(callback.from_user.id)
    user.remind_enabled = True
    await save_user(user)
    await safe_edit(callback.message, remind_status_text(user), parse_mode='HTML', reply_markup=remind_menu_kb(user))