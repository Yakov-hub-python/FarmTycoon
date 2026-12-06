from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from logic.promo import activate_promo
from db import get_user, backup_database, save_raw

router = Router(name='promo_command')

# ===== СОСТОЯНИЯ =====
class PromoStates(StatesGroup):
    waiting_for_promo = State()

ERRORS = {
    'not_found': '❌ Такого промокода не существует',
    'limit_reached': '❌ Лимит активаций этого кода исчерпан',
    'already_used': '❌ Вы уже использовали этот промокод',
}

async def _process_promo(message: Message, state: FSMContext, code: str) -> bool:
    """Общая функция активации (для FSM и для аргументов)."""
    code = code.strip().upper()
    if not code:
        await message.answer('Промокод не может быть пустым.')
        return False

    # Получаем актуальные данные игрока и «сырую» базу (dict)
    user = await get_user(message.from_user.id) #type: ignore
    db_data = await backup_database()

    # Вызываем логику (она мутирует user и db_data["promos"])
    res = activate_promo(user, db_data, code)

    if not res.get('ok'):
        error_code = str(res.get('error') or '')
        await message.answer(ERRORS.get(error_code, '❌ Ошибка активации. Попробуй ещё раз или /cancel.'))
        return False

    # Обновляем юзера в словаре базы (на случай если изменился баланс/VIP)
    db_data['users'][str(user.id)] = user.model_dump()

    # Сохраняем ВСЮ базу разом (и юзера, и промокоды) атомарно
    await save_raw(db_data)

    await state.clear()
    await message.answer(
        f'🎉 Промокод активирован!\nВы получили: <b>{res["reward_text"]}</b>',
        parse_mode='HTML',
    )
    return True

@router.message(Command('promo'))
async def promo_handler(message: Message, command: CommandObject, state: FSMContext) -> None:
    # Если код передан сразу: /promo UPDATE
    if command.args:
        await _process_promo(message, state, command.args)
    else:
        # Если аргументов нет — запускаем FSM
        await state.set_state(PromoStates.waiting_for_promo)
        await message.answer(
            '🎟 Введи промокод:\n\n'
            'Для отмены напиши /cancel'
        )

@router.message(PromoStates.waiting_for_promo, ~Command('cancel'))
async def process_promo(message: Message, state: FSMContext) -> None:
    if not message.text:
        await message.answer('Пожалуйста, отправь текстовый промокод.')
        return
    await _process_promo(message, state, message.text)