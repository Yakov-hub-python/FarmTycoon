from aiogram.types import Message
from aiogram.filters import Command
from aiogram import Router

from utils.texts import HELP
from utils.keyboards import back_kb

router = Router(name='help_command')

@router.message(Command('help'))
async def show_help(message: Message):
    await message.answer(HELP, parse_mode='HTML', reply_markup=back_kb())