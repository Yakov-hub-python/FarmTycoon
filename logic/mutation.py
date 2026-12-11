import config
from models import User
import random
from typing import Literal
from .upgrades import get_silver_boost, get_curse_resist

def roll_mutation(user: User) -> str:
    """
    Ролл мутации с учётом лаборатории:
        - genetics  → +gold
        - expert    → +silver
        - antidote  → −cursed (или обнуление)
    cosmic не бустится лабораторией (только базовым шансом из конфига).
    Сумма шансов нормализуется через 'common' как остаток.
    """
    genetics = user.upgrades.genetics
    gold_chance = min(0.5, 0.03 + genetics * 0.005)

    # Защита: если в конфиге проценты (например, 11.7), переводим в доли (0.117)
    silver_base = config.MUTATIONS['silver']['chance']
    if silver_base > 1.0: silver_base /= 100.0
    silver_chance = silver_base + get_silver_boost(user)

    cursed_base = config.MUTATIONS.get('cursed', {}).get('chance', 0.0)
    if cursed_base > 1.0: cursed_base /= 100.0
    cursed_chance = max(0.0, cursed_base * (1 - get_curse_resist(user))) # max(0.0) защищает от минуса

    cosmic_chance = config.MUTATIONS.get('cosmic', {}).get('chance', 0.0)
    if cosmic_chance > 1.0: cosmic_chance /= 100.0

    # Обычная мутация — это всё, что осталось
    common_chance = max(0.0, 1.0 - gold_chance - silver_chance - cursed_chance - cosmic_chance)

    chances = {
        'cosmic': cosmic_chance,
        'gold':   gold_chance,
        'silver': silver_chance,
        'cursed': cursed_chance,
        'common': common_chance,
    }

    roll = random.random()
    total = 0.0
    for key in config.MUTATION_ROLL_ORDER:
        total += chances.get(key, 0.0)
        if roll < total:
            return key
    return 'common'

def reward_for_mutation(crop_key: str, mutation: str, weight: int | float, weather_sell: int | float) -> int:
    '''
    Награда за культуру с учётом мутации и погоды.

    :param crop_key: Ключ культуры
    :param mutation: Тип мутации
    :param weight: Вес в кг
    :param weather_sell: Множитель цены из погоды
    :return int: Награда в монетах
    '''
    if crop_key not in config.CROPS:
        raise KeyError(f'Unknown crop: {crop_key}')
    if mutation not in config.MUTATIONS:
        raise KeyError(f'Unknown mutation: {mutation}')

    mult = config.MUTATIONS[mutation]['mult']
    crop = config.CROPS[crop_key]
    return round((crop['price_per_kg'] * weight) * mult * weather_sell)