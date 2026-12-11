import random

from logic.time import now, time_left
from config import CROPS
from logic.mutation import roll_mutation, reward_for_mutation
from logic.weather import get_current_event
from logic.vip import apply_vip_bonus
from logic.upgrades import get_seed_price, get_sell_bonus

from models import User, Slot


def plant(user: User, crop_key: str, index: int | None = None) -> dict:
    '''
    Сажает семя в указанный слот (или в первый свободный).
    '''
    if crop_key not in CROPS:
        return {'ok': False, 'error': 'unknown_crop'}

    if index is None:
        if None not in user.slots:
            return {'ok': False, 'error': 'no_free_slots'}
        target: int = user.slots.index(None)
    else:
        if index < 0 or index >= len(user.slots):
            return {'ok': False, 'error': 'bad_slot'}
        if user.slots[index] is not None:
            return {'ok': False, 'error': 'slot_occupied'}
        target = index

    seed_price = get_seed_price(user, crop_key)
    if user.coin < seed_price:
        return {'ok': False, 'error': 'not_enough_coins'}

    now_weather = get_current_event()

    user.coin -= seed_price
    user.slots[target] = Slot(
        crop=crop_key,
        planted_at=now(),
        weather_growth=float(now_weather['growth_mult']),
        weather_sell=float(now_weather['sell_mult']),
    )
    return {'ok': True, 'slot': target, 'crop': crop_key}


def roll_weight(crop_key: str) -> float:
    '''
    Роллит случайный вес урожая для указанной культуры.
    '''
    crop = CROPS[crop_key]
    return random.uniform(crop['min_weight_kg'], crop['max_weight_kg'])


def harvest_slot(user: User, index: int) -> dict:
    '''
    Собирает урожай из указанного слота.
    '''
    if index < 0 or index >= len(user.slots):
        return {'ok': False, 'error': 'bad_slot'}

    slot = user.slots[index]
    if slot is None:
        return {'ok': False, 'error': 'empty'}

    crop = CROPS.get(slot.crop)
    if not crop:
        return {'ok': False, 'error': 'unknown_crop'}

    left = time_left(slot, user)
    if left > 0:
        return {'ok': False, 'error': 'not_ready', 'left': left}

    weight = roll_weight(slot.crop) * (1 + user.upgrades.selection * 0.05)
    sell_mult = slot.weather_sell or 1.0

    mutation: str = 'common'
    if crop.get('from_case', False):
        reward = reward_for_mutation(slot.crop, 'common', weight, 1.0)
    else:
        mutation = roll_mutation(user)
        reward = reward_for_mutation(slot.crop, mutation, weight, sell_mult)

    reward = round(reward * (1 + get_sell_bonus(user)))

    reward = apply_vip_bonus(reward, user)
    
    if reward > user.stats.best_harvest:
        user.stats.best_harvest = reward
        user.stats.best_crop = slot.crop
        user.stats.best_weight = weight
        user.stats.best_mutation = mutation

    user.coin += reward
    user.slots[index] = None

    return {
        'ok': True,
        'item': {'crop': slot.crop, 'mutation': mutation, 'reward': reward, 'weight': weight}
    }


def harvest_all(user: User) -> list:
    '''
    Собирает урожай со всех готовых слотов.
    '''
    items = []
    for i in range(len(user.slots)):
        res = harvest_slot(user, i)
        if res['ok']:
            items.append(res['item'])
    return items