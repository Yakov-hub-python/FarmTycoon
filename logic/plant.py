import random

from logic.time import now, time_left
from config import CROPS
from logic.mutation import roll_mutation, reward_for_mutation
from logic.weather import get_current_event
from logic.vip import apply_vip_bonus

from models import User

def plant(user: User, crop_key: str, index: int | None = None) -> dict[str, bool | int | str]:
    '''
    Сажает семя в указанный слот (или в первый свободный).
    Списывает деньги за семя и фиксирует текущую погоду.

    :param user: Данные игрока (мутируется)
    :param crop_key: Ключ культуры из CROPS
    :param index: Индекс слота. Если None, ищет первый свободный
    :return dict: Результат операции (успех или текст ошибки)
    '''
    
    if crop_key not in CROPS: return { 'ok': False, 'error': 'unknown_crop' }
    if index is None:
        if None not in user.slots: return { 'ok': False, 'error': 'no_free_slots' }
        target: int = user.slots.index(None)
    else:
        if index < 0 or index >= len(user.slots): return { 'ok': False, 'error': 'bad_slot'}
        if user.slots[index] is not None: return { 'ok': False, 'error': 'slot_occupied' }
    
    seed_price = CROPS[crop_key]['seed']
    if user.coin < seed_price:
        return { 'ok': False, 'error': 'not_enough_coins'}
    
    now_weather = get_current_event()
    
    user.coin -= seed_price
    user.slots[target] = {
        'crop': crop_key,
        'planted_at': now(),
        'weather_growth': now_weather['growth_mult'],
        'weather_sell': now_weather['sell_mult']
    }
    return { 'ok': True, 'slot': target, 'crop': crop_key}

def roll_weight(crop_key: str):
    '''
    Роллит случайный вес урожая для указанной культуры в пределах min/max.

    :param crop_key: Ключ культуры
    :return int: Вес в кг
    '''

    crop = CROPS[crop_key]
    return random.randint(int(crop['min_weight_kg']), int(crop['max_weight_kg']))

def harvest_slot(user: User, index: int) -> dict[str, bool | str | int | dict]:
    '''
    Собирает урожай из указанного слота.
    Рассчитывает вес, мутацию, погоду, VIP-бонус и рыночный ажиотаж.
    Особые растения (from_case) не получают мутации и погоду.

    :param user: Данные игрока (мутируется)
    :param index: Индекс слота
    :return dict: Результат операции и предмет (если успешно)
    '''
    
    if index < 0 or index >= len(user.slots): return { 'ok': False, 'error': 'bad_slot' }
    slot = user.slots[index]
    if slot is None: return { 'ok': False, 'error': 'empty'}
    crop = CROPS.get(slot['crop']) #type: ignore
    if not crop:
        return { 'ok': False, 'error': 'unknown_crop' }

    
    left = time_left(slot, user)
    if left > 0: return { 'ok': False, 'error': 'not_ready', 'left': left}
    
    weight = roll_weight(slot['crop']) * (1 + user.upgrades.get('selection', 0) * 0.05) #type: ignore

    
    sell_mult = slot['weather_sell'] or 1.0
    
    if crop.get('from_case', False):
        reward = reward_for_mutation(slot['crop'], 'common', weight, 1.0) #type: ignore
    else:
        mutation = roll_mutation(user)
        reward = reward_for_mutation(slot['crop'], mutation, weight, sell_mult) #type: ignore
    
    reward = apply_vip_bonus(reward, user)
    
    if reward > (user.stats['best_harvest'] or 0): #type: ignore
        user.stats['best_harvest'] = reward
        user.stats['best_crop'] = slot['crop']
        user.stats['best_weight'] = weight
        user.stats['best_mutation'] = mutation
    
    user.coin += reward
    user.slots[index] = None
    
    return {
        'ok': True,
        'item': {'crop': slot['crop'], 'mutation': mutation, 'reward': reward, 'weight': weight}
    }

def harvest_all(user: User):
    '''
    Собирает урожай со всех готовых слотов.

    :param user: Данные игрока (мутируется)
    :return list: Массив собранных предметов
    '''
    
    items = []
    for i in range(len(user.slots)):
        res = harvest_slot(user, i)
        if res['ok']: items.append(res['item'])
    return items