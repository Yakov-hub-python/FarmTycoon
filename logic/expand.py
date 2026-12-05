import config
from models import User

SLOT_BASE_PRICE = config.SLOT_BASE_PRICE
SLOT_PRICE_MULT = config.SLOT_PRICE_MULT
SLOT_PRICE_FIRST = config.SLOT_PRICE_FIRST
SLOT_MAX_COUNT = config.SLOT_MAX_COUNT


# ===== РАСШИРЕНИЕ =====

def next_slot_number(user: User) -> int:
    '''
    Номер следующего слота (1-based).

    :param user: Данные игрока
    :return int: Номер слота
    '''
    return len(user.slots) + 1


def next_slot_price(user: User) -> int:
    '''
    Цена следующего слота.

    :param user: Данные игрока
    :return int: Цена в монетах
    '''
    number = next_slot_number(user)
    if number < SLOT_PRICE_FIRST:
        return SLOT_BASE_PRICE
    return round(SLOT_BASE_PRICE * SLOT_PRICE_MULT ** (number - SLOT_PRICE_FIRST))


def expand(user: User) -> dict[str, bool | str | int]:
    '''
    Покупка нового слота.

    :param user: Данные игрока (мутируется: coin, slots)
    :return dict: Результат операции
    '''
    price = next_slot_price(user)
    if len(user.slots) >= SLOT_MAX_COUNT:
        return {'ok': False, 'error': 'max_count_slots'}
    if user.coin < price:
        return {'ok': False, 'error': 'not_enough_coins', 'price': price}

    user.coin -= price
    user.slots.append(None)
    return {'ok': True, 'price': price, 'slot_number': len(user.slots)}
