from aiogram.types import CallbackQuery
from aiogram import F, Router

from db import get_user, save_user
from logic import plant, format, reminder, expand
from utils.texts import farm_text, harvest_text
from utils.keyboards import farm_kb, after_harvest_kb
from utils.funcs import safe_edit
from models import User
from .shop import show_shop

router = Router(name='farm_callback')

async def render_farm(callback: CallbackQuery, user: User):
    await safe_edit(callback.message, farm_text(user), reply_markup=farm_kb(user), parse_mode='HTML')

@router.callback_query(F.data == 'farm')
async def farm_callback(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    await callback.answer()
    await render_farm(callback, user)

@router.callback_query(F.data.startswith('slot:'))
async def slot_callback(callback: CallbackQuery):
    index = int(str(callback.data).split(':')[1])
    user = await get_user(callback.from_user.id)
    res = plant.harvest_slot(user, index)
    
    if not res['ok']:
        if res['error'] == 'not_ready':
            await callback.answer(f'⏳ Ещё ${format.format_time(res['left'])}') #type: ignore
        elif res['error'] == 'empty':
            await callback.answer('🌱 Слот пуст. Выбери семена в магазине!')
            await show_shop(callback)
            return
        else:
            await callback.answer('❌ Произошла ошибка')

        return await render_farm(callback, user)
    reminder.reset_batch(user)
    await save_user(user)
    await callback.answer()
    await safe_edit(callback.message, harvest_text([res.item], user.coin), reply_markup=after_harvest_kb(), parse_mode='HTML') #type: ignore

@router.callback_query(F.data == 'harvest_all')
async def harvest_all_callback(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    items = plant.harvest_all(user)
    
    reminder.reset_batch(user)
    await save_user(user)
    await callback.answer()
    await safe_edit(callback.message, harvest_text(items, user.coin), reply_markup=after_harvest_kb())

@router.callback_query(F.data == 'expand')
async def expand_callback(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    res = expand.expand(user)
    if res['ok']:
        await save_user(user)
        await callback.answer(f'🟫 Куплен слот №{res['slot_number']}!')
    else:
        if res['error'] == 'not_enough_coins':
            await callback.answer(f'💰 Не хватает монет. Нужно {format.format_number(res['price'])}', show_alert=True)
    await render_farm(callback, user)

@router.callback_query(F.data == 'expand_max')
async def expand_max_callback(callback: CallbackQuery):
    await callback.answer(
        '🏆 У тебя максимальное количество купленных грядок!\n'
        'Чтобы получить больше — прокачивай «Землю» в лаборатории.',
        show_alert=True,
    )