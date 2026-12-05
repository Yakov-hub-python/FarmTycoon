from aiogram.types import CallbackQuery
from aiogram import F, Router

from db import get_user
from utils.texts import friends_text
from utils.keyboards import friends_kb
from utils.funcs import safe_edit

router = Router(name='ref_callback')

@router.callback_query(F.data == 'friends')
async def show_friends_menu(callback: CallbackQuery):
    await callback.answer()
    user = await get_user(callback.from_user.id)
    await safe_edit(callback.message, friends_text(user), parse_mode='HTML', reply_markup=friends_kb(user))