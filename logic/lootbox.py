import math
import random
import time

import config
from logic import vip
from logic import plant
from logic.daily import day_key
from logic.format import format_short_number
from logic.time import now
from models import User

CASE_PITY_THRESHOLD = getattr(config, 'CASE_PITY_THRESHOLD', 10)


def get_lootbox(lootbox_key: str) -> dict | None:
    return config.LOOTBOX.get(lootbox_key)


def roll_chance(drops: list[dict] | None) -> dict | None:
    if not drops:
        return None
    total = sum(d['chance'] for d in drops)
    roll = round(random.uniform(0, total), 2)
    for drop in drops:
        roll -= drop['chance']
        if roll < 0:
            return drop
    return drops[-1]


def roll_lootbox_drop(lootbox: dict | None) -> dict | None:
    if not lootbox:
        return None
    return roll_chance(lootbox['drops'])


def is_seed_tier(lootbox: dict) -> bool:
    return any(d.get('type') == 'seed' for d in lootbox['drops'])


def pick_pity_seed_drop(lootbox: dict) -> dict | None:
    seed_drops = [d for d in lootbox['drops'] if d.get('type') == 'seed']
    if not seed_drops:
        return None
    return max(seed_drops, key=lambda d: d['chance'])


def get_seed_fallback(crop: dict | None) -> int:
    if not crop:
        return 0
    max_weight = crop.get('max_weight_kg')
    price = crop.get('price_per_kg')
    if not (isinstance(max_weight, (int, float)) and isinstance(price, (int, float))):
        return 0
    return round(max_weight * price * config.SEED_FALLBACK_MULT)


def plural_days(days: int) -> str:
    mod10 = days % 10
    mod100 = days % 100
    if mod10 == 1 and mod100 != 11:
        return 'день'
    if 2 <= mod10 <= 4 and (mod100 < 10 or mod100 >= 20):
        return 'дня'
    return 'дней'


def open_lootbox(user: User, lootbox_key: str, now_sec: int = now()) -> dict:
    """Открывает кейс. НЕ сохраняет пользователя — это делает хендлер.

    Для lootbox_key == 'daily':
      - проверка «уже получен сегодня» по календарному дню (day_key, UTC+3);
      - цена не списывается;
      - после успеха user.last_free_case = now_sec.
    """
    lootbox = get_lootbox(lootbox_key)
    if not lootbox:
        return {'ok': False, 'error': 'invalid_lootbox'}

    is_daily = (lootbox_key == 'daily')

    if is_daily:
        now_sec = now_sec if now_sec is not None else int(time.time())
        if user.last_free_case > 0 and day_key(user.last_free_case) == day_key(now_sec):
            return {'ok': False, 'error': 'daily_already_claimed'}
        price = 0
    else:
        price = lootbox['price']
        if user.coin < price:
            return {'ok': False, 'error': 'not_enough_coins', 'price': price}

    # Pity работает только для обычных (не daily) seed-кейсов
    seed_tier = (not is_daily) and is_seed_tier(lootbox)
    pity_active = seed_tier and user.case_fail_count >= CASE_PITY_THRESHOLD
    drop = pick_pity_seed_drop(lootbox) if pity_active else roll_lootbox_drop(lootbox)

    if not drop:
        return {'ok': False, 'error': 'empty_drops'}

    user.coin -= price
    reward_text = ''
    seed_obtained = False

    if drop['type'] == 'coins':
        user.coin += drop['amount']
        reward_text = f"💰 {format_short_number(drop['amount'])} монет"

    elif drop['type'] == 'vip':
        vip.add_vip_days(user, drop['days'], 'lootbox_' + str(lootbox_key))
        reward_text = f"💎 VIP на {drop['days']} {plural_days(drop['days'])}"

    elif drop['type'] == 'seed':
        pool = drop.get('pool')
        if not isinstance(pool, list) or len(pool) == 0:
            user.coin += price
            return {'ok': False, 'error': 'empty_seed_pool'}

        crop_key = pool[math.floor(random.random() * len(pool))]
        crop = config.CROPS.get(crop_key)
        if not crop:
            user.coin += price
            return {'ok': False, 'error': 'unknown_crop'}

        plant_result = plant.plant(user, crop_key)
        if plant_result['ok']:
            reward_text = f"{crop['emoji']} Семя «{crop['name']}» посажено!\n📍 Смотри на ферме"
            seed_obtained = True
        elif plant_result['error'] == 'no_free_slots':
            fallback = get_seed_fallback(crop)
            user.coin += fallback
            reward_text = f'{crop["emoji"]}→💰 Нет грядок, выдано {format_short_number(fallback)} монет'
            seed_obtained = True
        else:
            user.coin += price
            return {'ok': False, 'error': plant_result['error']}

    if not reward_text:
        reward_text = '✅ Награда'

    # Pity bookkeeping — только для обычных seed-кейсов
    if seed_tier:
        if seed_obtained:
            user.case_fail_count = 0
        else:
            user.case_fail_count += 1

    if is_daily:
        user.last_free_case = now_sec

    if drop.get('jackpot') and 'lucky' not in user.owned_titles:
        user.owned_titles.append('lucky')
        reward_text += '\n\n🎰 Выпал джекпот! Вы получили титул «Счастливчик»'

    return {'ok': True, 'price': price, 'text': reward_text, 'drop': drop}