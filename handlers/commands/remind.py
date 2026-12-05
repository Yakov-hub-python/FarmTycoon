from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from db import get_user, save_user
from utils.texts import remind_status_text

router = Router(name='remind_command')

@router.message(Command('remind'))
async def remind_command(message: Message) -> None:
    args = (message.text or '').strip().split()
    user = await get_user(message.from_user.id)  #type: ignore

    if len(args) < 2:
        await message.answer(remind_status_text(user))
        return

    if args[1] == 'off':
        user.remind_enabled = False
        await save_user(user)
        await message.answer(remind_status_text(user))
        return

    if args[1] == 'on':
        user.remind_enabled = True
        await save_user(user)
        await message.answer(remind_status_text(user))
        return

    await message.answer(remind_status_text(user))