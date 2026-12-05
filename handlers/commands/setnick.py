from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from db import get_user, save_user
from utils.texts import escape_html

router = Router(name='setnick_command')

# ===== СОСТОЯНИЯ =====
class SetNickStates(StatesGroup):
    waiting_for_nick = State()

async def _validate_and_save(message: Message, state: FSMContext, raw_nickname: str) -> bool:
    """Общая функция валидации и сохранения ника (для FSM и для аргументов)."""
    nickname = ' '.join(raw_nickname.split())

    if not nickname:
        await message.answer('Ник не может быть пустым. Попробуй ещё раз или напиши /cancel.')
        return False
    if not (2 <= len(nickname) <= 32):
        await message.answer('Ник должен быть от 2 до 32 символов. Попробуй ещё раз или напиши /cancel.')
        return False
    if len(nickname.split(' ')) > 3:
        await message.answer('Не больше 3 слов в нике. Попробуй ещё раз или напиши /cancel.')
        return False
    if nickname in ('unknown', 'uncknown', 'Игрок'):
        await message.answer('Этот ник зарезервирован. Попробуй другой.')
        return False

    user = await get_user(message.from_user.id) #type: ignore
    if not user:
        await message.answer('Пользователь не найден.')
        return False

    user.nickname = nickname
    await save_user(user)

    saved = await get_user(message.from_user.id) #type: ignore
    if not saved or saved.nickname != nickname:
        await message.answer('Ник не сохранился, попробуйте другой.')
        return False

    await state.clear()
    await message.answer(f'✅ Ник изменён: {escape_html(nickname)}', parse_mode='HTML')
    return True

@router.message(Command('setnick'))
async def set_nick(message: Message, command: CommandObject, state: FSMContext) -> None:
    if command.args:
        await _validate_and_save(message, state, command.args)
    else:
        # Если аргументов нет — запускаем FSM
        await state.set_state(SetNickStates.waiting_for_nick)
        await message.answer(
            '🏷 Введи свой новый ник (от 2 до 32 символов, до 3 слов):\n\n'
            'Для отмены напиши /cancel'
        )

@router.message(SetNickStates.waiting_for_nick, ~Command('cancel'))
async def process_set_nick(message: Message, state: FSMContext) -> None:
    if not message.text:
        await message.answer('Пожалуйста, отправь текст.')
        return
    await _validate_and_save(message, state, message.text)