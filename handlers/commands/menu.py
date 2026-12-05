from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from db import get_user
from utils.keyboards import main_menu_kb
from utils.texts import menu_text

router = Router(name='menu_command')

@router.message(Command('menu'))
async def menu_handler(message: Message) -> None:
    user = await get_user(message.from_user.id)  #type: ignore
    await message.answer(menu_text(user), parse_mode='HTML', reply_markup=main_menu_kb())