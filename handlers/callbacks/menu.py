from aiogram import Router, F
from aiogram.types import CallbackQuery

import db
from utils import texts, keyboards
from utils.funcs import safe_edit

router = Router(name='menu_callback')


@router.callback_query(F.data == 'menu')
async def menu_callback(callback: CallbackQuery) -> None:
    user = await db.get_user(callback.from_user.id)
    await callback.answer()
    await safe_edit(
        callback.message,
        texts.menu_text(user),
        parse_mode='HTML',
        reply_markup=keyboards.main_menu_kb(),
    )
