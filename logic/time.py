import time
from typing import Literal
from models import User, Slot
from config import CROPS


def now(fmt: Literal['ms', 'sec'] = 'sec') -> int:
    '''Получение реального времени в секундах или в миллисекундах
    
    :param fmt: Формат времени
    :return int: Настоящее время
    '''
    return int(time.time()) if fmt == 'sec' else int(time.time() * 1000)


def ready_at(slot: Slot | None, user: User) -> int | None:
    '''
    Вычисляет момент, когда урожай в слоте будет готов к сбору.
    
    :param slot: Слот фермы
    :param user: Данные игрока
    :return int: Время в секундах готовности или None
    '''
    if slot is None:
        return None
    crop = CROPS.get(slot.crop)
    if not crop:
        return None

    grow_time = crop['grow_time']
    if getattr(user, 'straw_hat', False):
        grow_time *= 0.98

    agronomy = user.upgrades.agronomy
    agronomy_mult = max(0.2, 1 - agronomy * 0.05)
    
    agronomist_lvl = getattr(user.upgrades, 'agronomist_expert', 0)
    agronomist_mult = max(0.2, 1 - agronomist_lvl * 0.04)

    final_grow_time = max(1.0, grow_time * (slot.weather_growth or 1.0) * agronomy_mult * agronomist_mult)
    
    return int(slot.planted_at + final_grow_time)


def time_left(slot: Slot | None, user: User) -> int:
    '''
    Сколько секунд осталось до готовности урожая в слоте.
    
    :param slot: Слот фермы
    :param user: Данные игрока
    :return int: Число секунд (0, если готово или пусто)
    '''
    ready = ready_at(slot, user)
    if ready is None:
        return 0
    return max(0, ready - now())


def is_ready(slot: Slot | None, user: User) -> bool:
    '''
    Проверяет, готов ли урожай в слоте к сбору прямо сейчас.
    
    :param slot: Слот фермы
    :param user: Данные игрока
    :return bool: True, если слот не пуст и время вышло
    '''
    if slot is None:
        return False
    if slot.crop not in CROPS:
        return False
    return time_left(slot, user) == 0