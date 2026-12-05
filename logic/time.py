import time
from typing import Literal
from models import User
from config import CROPS


def now(fmt: Literal['ms', 'sec'] = 'sec') -> int:
    '''Получение реального времени в секундах или в миллисекундах
    
    :param format: Формат времени
    :return int: Настоящее время
    '''
    return int(time.time()) if fmt == 'sec' else int(time.time() * 1000)

def ready_at(slot: dict[str, str | int] | None, user: User) -> int | None:
    '''
    Вычисляет момент, когда урожай в слоте будет готов к сбору
    
    :param slot: Слот фермы
    :param user: Данные игрока
    :return int: время в секундах готовности или `None`, если слот пуст/культура неизвестна.
    '''
    
    if slot == None: return None
    crop = CROPS.get(str(slot['crop']))
    if not crop: return None
    
    grow_time = crop['grow_time']
    if user.straw_hat == True: grow_time *= 0.98
    
    agronomy =  user.upgrades.get('agronomy', 0) or 0
    agronomy_mult = max(0.2, 1 - agronomy * 0.05)
    
    return slot['planted_at'] + (grow_time * (slot['weather_growth'] or 1.0) * agronomy_mult)

def time_left(slot: dict[str, str | int] | None, user: User) -> int:
    '''
    Сколько секунд осталось до готовности урожая в слоте
    
    :param slot: Слот фермы
    :param user: Данные игрока
    :return int: число секунд (0, если уже готово или слот пуст)
    '''
    
    ready = ready_at(slot, user)
    if ready == None: return 0
    return max(0, ready - now())

def is_ready(slot: dict[str, str | int] | None, user: User) -> bool:
    '''
    Проверяет, готов ли урожай в слоте к сбору прямо сейчас.

    :param slot: Слот фермы
    :param user: Данные игрока
    :return bool: True, если слот не пуст, культура известна и время вышло
    '''
    
    if slot is None: return False
    if not CROPS.get(str(slot['crop'])): return False
    return time_left(slot, user) == 0