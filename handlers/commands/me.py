from aiogram.filters import Command
from aiogram.types import Message
from aiogram import Router

from db import get_user
from utils.texts import me_text
from utils.keyboards import profile_kb

router = Router(name='me_commands')

@router.message(Command('me'))
async def show_profile(message: Message):
    user = await get_user(message.from_user.id) #type: ignore
    await message.answer(me_text(user), parse_mode='HTML', reply_markup=profile_kb())