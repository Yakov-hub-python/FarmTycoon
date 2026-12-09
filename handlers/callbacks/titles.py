from aiogram import Router, F
from aiogram.types import CallbackQuery

import config
import db
from utils import texts, keyboards
from utils.funcs import safe_edit

router = Router(name='titles_callback')

@router.callback_query(F.data == 'titles_menu')
async def show_titles(callback: CallbackQuery) -> None:
    user = await db.get_user(callback.from_user.id)
    await callback.answer()
    await safe_edit(
        callback.message,
        texts.titles_text(user),
        parse_mode='HTML',
        reply_markup=keyboards.titles_kb(user),
    )


@router.callback_query(F.data.startswith('equip_title:'))
async def equip_title(callback: CallbackQuery) -> None:
    title_id = str(callback.data).split(':', 1)[1]
    user = await db.get_user(callback.from_user.id)

    if title_id == 'none':
        user.active_title = None
    elif title_id in user.owned_titles and title_id in config.TITLES:
        user.active_title = title_id
    else:
        await callback.answer('❌ У вас нет этого титула', show_alert=True)
        return

    await db.save_user(user)
    await callback.answer('✅ Титул обновлен!')
    await show_titles(callback)