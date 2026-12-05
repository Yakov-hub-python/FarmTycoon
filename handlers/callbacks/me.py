from aiogram import Router, F
from aiogram.types import CallbackQuery

import db
from utils import texts, keyboards
from utils.funcs import safe_edit

router = Router(name='me_callback')


@router.callback_query(F.data == 'profile')
async def me_callback(callback: CallbackQuery) -> None:
    user = await db.get_user(callback.from_user.id)
    await callback.answer()
    await safe_edit(
        callback.message,
        texts.me_text(user),
        parse_mode='HTML',
        reply_markup=keyboards.profile_kb(),
    )
