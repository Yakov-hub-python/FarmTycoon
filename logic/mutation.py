import config
from models import User
import random
from typing import Literal


def roll_mutation(user: User) -> Literal['common', 'silver', 'gold']:
    '''
    Рандомный выбор мутации по шансам

    :param user: Данные игрока
    :return: Выпавшая мутация
    '''

    genetics = user.upgrades.get('genetics', 0)
    gold_bonus = genetics * 0.005
    gold_chance = min(0.5, 0.03 + gold_bonus)

    chances = {
        'gold': gold_chance,
        'silver': config.MUTATIONS['silver']['chance'],
        'common': max(0, 1 - gold_chance - config.MUTATIONS['silver']['chance'])
    }

    roll = random.random()  # float в диапазоне [0.0, 1.0)
    total = 0

    for key in config.MUTATION_ROLL_ORDER:
        total += chances[key]
        if roll < total:
            return key

    return 'common'

def reward_for_mutation(crop_key: str, mutation: Literal['common', 'silver', 'gold'], weight: int | float, weather_sell: int | float) -> int:
    '''
    Награда за культуру с учётом мутации и погоды

    :param crop_key: Ключ культуры (например, 'wheat')
    :param mutation: Тип мутации ('common', 'silver', 'gold')
    :param weight: Вес в килограммах
    :param weather_sell: Множитель цены из погоды (например, 1.0, 1.4)
    :return int: Награда в монетах
    '''
    
    if crop_key not in config.CROPS: raise KeyError(f'Unknown crop: {crop_key}')
    if mutation not in config.MUTATIONS: raise KeyError(f'Unknown mutation: {mutation}')
    mult = config.MUTATIONS[mutation]['mult']
    crop = config.CROPS[crop_key]
    return round((crop['price_per_kg'] * weight) * mult * weather_sell)