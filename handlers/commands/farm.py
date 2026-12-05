from aiogram.types import Message
from aiogram.filters import Command
from aiogram import Router

from db import get_user, save_user
from utils.keyboards import farm_kb
from utils.texts import farm_text

router = Router(name='farm_command')

@router.message(Command('farm'))
async def show_farm(message: Message):
    user = await get_user(message.from_user.id) #type: ignore
    if(user.username == 'unknown'):
        user.username = message.from_user.username or 'unknown' #type: ignore
        await save_user(user)
    await message.answer(farm_text(user), parse_mode='HTML', reply_markup=farm_kb(user))
