from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from utils.keyboards import back_kb

router = Router(name='cancel_command')

@router.message(Command('cancel'))
async def cancel_handler(message: Message, state: FSMContext) -> None:
    """Сбрасывает любое активное FSM-состояние игрока."""
    current_state = await state.get_state()
    
    # Если игрок не был ни в каком состоянии — нечего отменять
    if current_state is None:
        await message.answer(
            '🤔 Нечего отменять — ты и так в меню.',
            reply_markup=back_kb()
        )
        return
    
    # Сбрасываем состояние
    await state.clear()
    await message.answer(
        '❌ Действие отменено.\n\nВозвращайся в меню:',
        reply_markup=back_kb()
    )