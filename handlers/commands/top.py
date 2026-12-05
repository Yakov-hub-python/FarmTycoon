from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from utils.keyboards import tops_kb

router = Router(name='top_command')

@router.message(Command('top'))
async def top_handler(message: Message) -> None:
    await message.answer('👇 Выберите категорию 👇', parse_mode='HTML', reply_markup=tops_kb())