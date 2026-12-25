import asyncio

from aiogram.types import CallbackQuery
from aiogram import F, Router

from logic.daily import get_streak_state, claim
from logic.time import now
from logic.format import format_number
from db import get_user, save_user
from models import User
from utils.texts import daily_text
from utils.keyboards import daily_kb
from utils.funcs import safe_edit

router = Router(name='daily_callback')
_daily_claim_lock = asyncio.Lock()

async def _render_daily_menu(callback: CallbackQuery, user: User) -> None:
    state = get_streak_state(user, now())
    await safe_edit(callback.message, daily_text(user, state), reply_markup=daily_kb(state), parse_mode='HTML')

@router.callback_query(F.data == 'daily')
async def show_daily_menu(callback: CallbackQuery):
    await callback.answer()
    user = await get_user(callback.from_user.id)
    await _render_daily_menu(callback, user)

@router.callback_query(F.data == 'daily_claim')
async def show_daily_claiming(callback: CallbackQuery):
    async with _daily_claim_lock:
        user = await get_user(callback.from_user.id)
        result = claim(user, now())
        if result['reward'] > 0:
            user.coin += result['reward']
            await save_user(user)

    if result['reward'] > 0:
        reward = result['reward']
        await callback.answer(f'+{format_number(reward)} монет! 🔥 День {user.streak_days}')
    else:
        await callback.answer('✅ Бонус уже получен сегодня')

    await _render_daily_menu(callback, user)