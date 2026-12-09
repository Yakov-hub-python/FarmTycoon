import logging

import config
from logic import time
from models import User

logger = logging.getLogger(__name__)

def get_seed_discount(user: User) -> float:
    """Доля скидки на семена. 0.0..0.24 (8 уровней × 3%)."""
    level = user.upgrades.wholesale
    return min(0.99, level * config.LAB_UPGRADES['wholesale']['effect_per_level'])


def get_sell_bonus(user: User) -> float:
    level = user.upgrades.trade_agent
    return level * config.LAB_UPGRADES['trade_agent']['effect_per_level']


def get_curse_resist(user: User) -> float:
    """Доля сопротивления проклятой мутации. 0.0..1.0 (6 уровней × 15% → cap 1.0)."""
    level = user.upgrades.antidote
    return min(1.0, level * config.LAB_UPGRADES['antidote']['effect_per_level'])


def get_silver_boost(user: User) -> float:
    level = user.upgrades.agronomist_expert
    return level * config.LAB_UPGRADES['agronomist_expert']['effect_per_level']

def get_seed_price(user: User, crop_key: str) -> int:
    """Финальная цена семени с учётом скидки Оптовой закупки."""
    base = config.CROPS[crop_key]['seed']
    return round(base * (1 - get_seed_discount(user)))

def get_upgrade_price(user: User, key: str) -> int | None:
    '''Считает стоимость следующего уровня улучшения лаборатории.'''
    lab = config.LAB_UPGRADES
    if key not in lab:
        return None

    level = getattr(user.upgrades, key, 0)
    if level >= lab[key]['max_level']:
        return None

    return round(lab[key]['base_price'] * lab[key]['price_multiplier'] ** level)


def get_upgrade_cooldown_left(user: User, key: str) -> int:
    '''Сколько секунд осталось до конца кулдауна на покупку улучшения.'''
    until = getattr(user.upgrade_cooldowns, key, 0)
    return max(0, until - time.now())


def can_buy_upgrade(user: User, key: str) -> dict[str, bool | str | int]:
    '''Комплексная проверка: можно ли купить улучшение прямо сейчас.'''
    lab = config.LAB_UPGRADES
    if key not in lab:
        return {'ok': False, 'error': 'invalid_key'}

    cfg = lab[key]
    level = getattr(user.upgrades, key, 0)

    if level >= cfg['max_level']:
        return {'ok': False, 'error': 'max_level'}

    left_sec = get_upgrade_cooldown_left(user, key)
    if left_sec > 0:
        return {'ok': False, 'error': 'cooldown', 'left_sec': left_sec}

    price = get_upgrade_price(user, key)
    if price is None:
        return {'ok': False, 'error': 'invalid_key'}
    if user.coin < price:
        return {'ok': False, 'error': 'not_enough_coins', 'price': price}

    return {'ok': True, 'price': price}


def buy_upgrade(user: User, key: str) -> dict[str, bool | str | int]:
    '''Покупает улучшение. НЕ сохраняет пользователя — это делает хендлер.'''
    res = can_buy_upgrade(user, key)
    if not res['ok']:
        return res

    cfg = config.LAB_UPGRADES[key]
    price = res['price']

    if key == 'land' and len(user.slots) >= config.SLOT_TOTAL_MAX:
        return {'ok': False, 'error': 'max_slots'}

    user.coin -= price  # type: ignore
    new_level = getattr(user.upgrades, key, 0) + 1
    setattr(user.upgrades, key, new_level)
    setattr(user.upgrade_cooldowns, key, time.now() + cfg['cooldown_sec'])

    if key == 'land':
        user.slots.append(None)

    logger.info(
        '[LAB] user=%s key=%s lvl=%s cost=%s slots=%s',
        user.id, key, new_level, price, len(user.slots),
    )

    return {'ok': True, 'price': price, 'new_level': new_level}