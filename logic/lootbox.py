import math
import random

import config
from logic import vip
from logic import plant
from logic.format import format_short_number
from models import User


def get_lootbox(lootbox_key: str) -> dict | None:
    '''
    Возвращает конфиг кейса по ключу.

    :param lootbox_key: Ключ кейса
    :return dict | None: Конфиг кейса или None
    '''
    return config.LOOTBOX.get(lootbox_key)


def roll_chance(drops: list[dict] | None) -> dict | None:
    '''
    Взвешенный ролл дропа по шансам.

    :param drops: Список дропов с полем 'chance'
    :return dict | None: Выпавший дроп или None, если список пуст/невалиден
    '''
    if not drops:
        return None

    total = sum(d['chance'] for d in drops)
    roll = round(random.uniform(0, total), 2)  # аналог randomFloat(0, total, 2)

    for drop in drops:
        roll -= drop['chance']
        if roll < 0:
            return drop

    # Страховка от погрешности плавающей точки
    return drops[-1]


def roll_lootbox_drop(lootbox: dict | None) -> dict | None:
    '''
    Ролл дропа из кейса.

    :param lootbox: Объект кейса из config (НЕ ключ!)
    :return dict | None: Выпавший дроп или None
    '''
    if not lootbox:
        return None
    return roll_chance(lootbox['drops'])


def get_seed_fallback(crop: dict | None) -> int:
    '''
    Считает компенсацию за семя при отсутствии свободных слотов.
    SEED_FALLBACK_MULT от максимальной стоимости растения (max_weight_kg × price_per_kg).

    :param crop: Объект растения из config.CROPS
    :return int: Сумма в монетах (0, если данных не хватает)
    '''
    if not crop:
        return 0
    max_weight = crop.get('max_weight_kg')
    price = crop.get('price_per_kg')
    if not (isinstance(max_weight, (int, float)) and isinstance(price, (int, float))):
        return 0
    return round(max_weight * price * config.SEED_FALLBACK_MULT)


def plural_days(days: int) -> str:
    '''
    Правильная форма слова «день» в русском.

    :param days: Количество дней
    :return str: 'день' | 'дня' | 'дней'
    '''
    mod10 = days % 10
    mod100 = days % 100
    if mod10 == 1 and mod100 != 11:
        return 'день'
    if 2 <= mod10 <= 4 and (mod100 < 10 or mod100 >= 20):
        return 'дня'
    return 'дней'


def open_lootbox(user: User, lootbox_key: str) -> dict:
    '''
    Открывает кейс: списывает монеты, роллит дроп, выдаёт награду.
    НЕ сохраняет пользователя — сохранение в хендлере.

    :param user: Данные игрока (мутируется)
    :param lootbox_key: Ключ кейса
    :return dict: Результат операции
    '''
    lootbox = get_lootbox(lootbox_key)
    if not lootbox:
        return {'ok': False, 'error': 'invalid_lootbox'}

    if user.coin < lootbox['price']:
        return {'ok': False, 'error': 'not_enough_coins', 'price': lootbox['price']}

    drop = roll_lootbox_drop(lootbox)
    if not drop:
        return {'ok': False, 'error': 'empty_drops'}

    # Списываем монеты за кейс
    user.coin -= lootbox['price']

    reward_text = ''

    # ===== МОНЕТЫ =====
    if drop['type'] == 'coins':
        user.coin += drop['amount']
        reward_text = f"💰 {format_short_number(drop['amount'])} монет"

    # ===== VIP =====
    elif drop['type'] == 'vip':
        vip.add_vip_days(user, drop['days'], 'lootbox_' + str(lootbox_key))
        reward_text = f"💎 VIP на {drop['days']} {plural_days(drop['days'])}"

    # ===== СЕМЯ =====
    elif drop['type'] == 'seed':
        pool = drop.get('pool')
        if not isinstance(pool, list) or len(pool) == 0:
            user.coin += lootbox['price']
            return {'ok': False, 'error': 'empty_seed_pool'}

        crop_key = pool[math.floor(random.random() * len(pool))]
        crop = config.CROPS.get(crop_key)
        if not crop:
            user.coin += lootbox['price']
            return {'ok': False, 'error': 'unknown_crop'}

        plant_result = plant.plant(user, crop_key)
        if plant_result['ok']:
            reward_text = f"{crop['emoji']} Семя «{crop['name']}» посажено!\n📍 Смотри на ферме"
        elif plant_result['error'] == 'no_free_slots':
            fallback = get_seed_fallback(crop)
            user.coin += fallback
            reward_text = f'{crop["emoji"]}→💰 Нет грядок, выдано {format_short_number(fallback)} монет'
        else:
            user.coin += lootbox['price']
            return {'ok': False, 'error': plant_result['error']}
    if not reward_text:
        reward_text = '✅ Награда'

    if drop.get('jackpot'):
        user.owned_titles.append('lucky')
        reward_text += '🎰 Выпал джекпот! Вы получили титул «Счастливчик»'

    
    return {'ok': True, 'price': lootbox['price'], 'text': reward_text, 'drop': drop}