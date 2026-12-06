from aiogram.types import CallbackQuery
from aiogram import F, Router

from logic.daily import get_streak_state, claim
from logic.time import now
from logic.format import format_number
from db import get_user, save_user
from utils.texts import daily_text
from utils.keyboards import daily_kb
from utils.funcs import safe_edit

router = Router(name='daily_callback')

@router.callback_query(F.data == 'daily')
async def show_daily_menu(callback: CallbackQuery):
    await callback.answer()
    user = await get_user(callback.from_user.id)
    state = get_streak_state(user, now())
    await safe_edit(callback.message, daily_text(user, state), reply_markup=daily_kb(state), parse_mode='HTML')

@router.callback_query(F.data == 'daily_claim')
async def show_daily_claiming(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    result = claim(user, now())
    if result['reward'] > 0:
        reward = result['reward']
        user.coin += result['reward']
        await save_user(user)
        await callback.answer(f'+{format_number(reward)} монет! 🔥 День {user.streak_days}')
    
    await show_daily_menu(callback)