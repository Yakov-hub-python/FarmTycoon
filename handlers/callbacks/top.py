from aiogram.types import CallbackQuery
from aiogram import F, Router

from utils.texts import top_coins_text, top_harvest_text
from utils.keyboards import tops_kb
from utils.funcs import safe_edit
from db import get_all_users
from logic.top import get_top_coins, get_top_harvest

router = Router(name='top_callback')

@router.callback_query(F.data == 'top')
async def show_top_menu(callback: CallbackQuery):
    await callback.answer()
    await safe_edit(callback.message, '👇 <b>Выберите категорию</b> 👇', parse_mode='HTML', reply_markup=tops_kb())

@router.callback_query(F.data == 'top_coins')
async def show_top_coins(callback: CallbackQuery):
    await callback.answer()
    users = await get_all_users()
    top_users = get_top_coins(users)
    await safe_edit(callback.message, top_coins_text(top_users), parse_mode='HTML', reply_markup=tops_kb())

@router.callback_query(F.data == 'top_harvest')
async def show_top_harvest(callback: CallbackQuery):
    await callback.answer()
    users = await get_all_users()
    top_users = get_top_harvest(users)
    await safe_edit(callback.message, top_harvest_text(top_users), parse_mode='HTML', reply_markup=tops_kb())