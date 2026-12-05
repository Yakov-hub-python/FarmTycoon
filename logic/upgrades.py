import logging

import config
from logic import time
from models import User

logger = logging.getLogger(__name__)


def get_upgrade_price(user: User, key: str) -> int | None:
    '''
    Считает стоимость следующего уровня улучшения лаборатории.

    Формула: basePrice × priceMultiplier^currentLevel, округление до целого.

    :param user: Данные игрока
    :param key: Ключ улучшения (genetics, selection, agronomy, land)
    :return int | None: Цена в монетах или None, если ключ неизвестен или достигнут максимум
    '''
    lab = config.LAB_UPGRADES
    if key not in lab:
        return None

    level = user.upgrades.get(key, 0)
    if level >= lab[key]['max_level']:
        return None

    return round(lab[key]['base_price'] * lab[key]['price_multiplier'] ** level)



def get_upgrade_cooldown_left(user: User, key: str) -> int:
    '''
    Сколько секунд осталось до конца кулдауна на покупку конкретного улучшения.

    :param user: Данные игрока (поле upgrade_cooldowns)
    :param key: Ключ улучшения
    :return int: Неотрицательное число секунд (0 — можно покупать)
    '''
    until = user.upgrade_cooldowns.get(key, 0)
    return max(0, until - time.now())


def can_buy_upgrade(user: User, key: str) -> dict[str, bool | str | int]:
    '''
    Комплексная проверка: можно ли купить улучшение прямо сейчас.

    Проверяет: существование ключа, максимальный уровень, кулдаун и достаточность монет.

    :param user: Данные игрока
    :param key: Ключ улучшения
    :return dict: ok: True с price или ошибка:
        invalid_key | max_level | cooldown (с left_sec) | not_enough_coins (с price)
    '''
    lab = config.LAB_UPGRADES
    if key not in lab:
        return {'ok': False, 'error': 'invalid_key'}

    cfg = lab[key]
    level = user.upgrades.get(key, 0)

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
    '''
    Покупает улучшение: списывает монеты, повышает уровень, ставит кулдаун.

    Для land дополнительно проверяет лимит слотов и добавляет новый пустой слот.
    ⚠️ Функция НЕ сохраняет пользователя — это должен делать вызывающий хендлер.

    :param user: Данные игрока (мутируется)
    :param key: Ключ улучшения
    :return dict: ok: True с price и new_level или ошибка из can_buy_upgrade
    '''
    res = can_buy_upgrade(user, key)
    if not res['ok']:
        return res

    cfg = config.LAB_UPGRADES[key]
    price = res['price']

    if key == 'land' and len(user.slots) >= config.SLOT_TOTAL_MAX:
        return {'ok': False, 'error': 'max_slots'}

    user.coin -= price #type: ignore
    user.upgrades[key] = user.upgrades.get(key, 0) + 1
    user.upgrade_cooldowns[key] = time.now() + cfg['cooldown_sec']

    if key == 'land':
        user.slots.append(None)

    logger.info(
        '[LAB] user=%s key=%s lvl=%s cost=%s slots=%s',
        user.id, key, user.upgrades[key], price, len(user.slots),
    )

    return {'ok': True, 'price': price, 'new_level': user.upgrades[key]}
