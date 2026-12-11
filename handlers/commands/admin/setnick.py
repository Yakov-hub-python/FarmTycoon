from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message
from db import get_user, save_user
from utils.texts import escape_html
from utils.funcs import is_admin

router = Router(name='setnick')

@router.message(Command('setnick'))
async def cmd_setnick(message: Message, command: CommandObject):
    if not is_admin(message.from_user.id): #type: ignore
        return

    if not command.args:
        await message.answer("Формат: <code>/setnick ID НовыйНик</code>", parse_mode='HTML')
        return

    args = command.args.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("❌ Ошибка. Формат: <code>/setnick ID НовыйНик</code>", parse_mode='HTML')
        return

    try:
        target_id = int(args[0])
        new_nick = args[1].strip()
        
        if not new_nick:
            await message.answer("❌ Ник не может быть пустым.")
            return

        new_nick = new_nick[:16]
        
        user = await get_user(target_id)
        if not user:
            await message.answer(f"❌ Игрок с ID <code>{target_id}</code> не найден.", parse_mode='HTML')
            return
        
        old_nick = user.nickname
        user.nickname = new_nick
        await save_user(user)
        
        await message.answer(
            f"✅ Изменено: <s>{escape_html(old_nick)}</s> → <b>{escape_html(new_nick)}</b>\n"
            f"👤 ID: <code>{target_id}</code>", 
            parse_mode='HTML'
        )
    except ValueError:
        await message.answer("❌ ID должен быть числом.")