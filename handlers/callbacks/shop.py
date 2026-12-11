from aiogram import Router, F
from aiogram.types import CallbackQuery

from logic import format, plant, upgrades
from db import get_user, save_user
from utils.funcs import safe_edit
from utils.texts import shop_text
from utils.keyboards import shop_kb
from config import CROPS

router = Router(name='shop_callback')

async def show_shop(callback: CallbackQuery, count: int = 1):
    user = await get_user(callback.from_user.id)
    return await safe_edit(callback.message, shop_text(user), parse_mode='HTML', reply_markup=shop_kb(user, count))

@router.callback_query(F.data == 'shop')
async def shop_callback(callback: CallbackQuery):
    return await show_shop(callback)

@router.callback_query(F.data.startswith('update_count_'))
async def update_shop_callback(callback: CallbackQuery):
    await callback.answer()
    count = int(str(callback.data).split('_')[2])
    return await show_shop(callback, count)

@router.callback_query(F.data.startswith('plant:'))
async def buy_to_shop(callback: CallbackQuery):
    args = str(callback.data).split(':')
    crop_key: str = args[1]
    count: int = int(args[2])
    user = await get_user(callback.from_user.id)
    
    # ИСПОЛЬЗУЕМ ФУНКЦИЮ С УЧЕТОМ СКИДКИ
    total_cost: int = upgrades.get_seed_price(user, crop_key) * count 
    
    if user.coin < total_cost:
        return await callback.answer(f'💰 Не хватает монет! Нужно {format.format_number(total_cost)}', show_alert=True)
    
    free_slots = user.slots.count(None)
    if free_slots < count:
        return await callback.answer(f'🌱 Не хватает слотов! Свободно: {free_slots}', show_alert=True)
    
    for _ in range(count):
        plant.plant(user, crop_key)
        
    await save_user(user)
    await callback.answer(f'✅ Посажено {count} шт. {CROPS[crop_key]["name"]}')
    await show_shop(callback, count)