from aiogram import Router, F
from aiogram.types import CallbackQuery

from utils import texts, keyboards
from utils.funcs import safe_edit

router = Router(name='help_callback')


@router.callback_query(F.data == 'help')
async def help_callback(callback: CallbackQuery) -> None:
    await callback.answer()
    await safe_edit(
        callback.message,
        texts.HELP,
        parse_mode='HTML',
        reply_markup=keyboards.back_kb(),
    )
