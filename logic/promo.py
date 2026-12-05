import config  # noqa: F401 — не используется напрямую, как и time в JS-версии
from logic import vip
from models import User


def activate_promo(user: User, db, code: str) -> dict[str, bool | str]:
    '''
    Активирует промокод: проверяет существование, лимит и повторное использование.

    При успехе сразу начисляет награду ('vip' или 'coins'), добавляет код в
    user.used_promos и увеличивает счётчик использований промокода в db['promos'].

    :param user: Данные игрока (мутируется)
    :param db: Вся база данных (для проверки лимитов)
    :param code: Промокод (регистр не важен — приводится к верхнему)
    :return dict: Результат операции и текст награды
    '''
    code = code.upper()  # Приводим к верхнему регистру

    if 'promos' not in db or db['promos'] is None:
        db['promos'] = {}

    promo = db['promos'].get(code)
    if not promo:
        return {'ok': False, 'error': 'not_found'}

    # Проверяем лимит
    if promo['limit'] > 0 and promo['uses'] >= promo['limit']:
        return {'ok': False, 'error': 'limit_reached'}

    # Проверяем, не использовал ли уже
    if user.used_promos is None:
        user.used_promos = []
    if code in user.used_promos:
        return {'ok': False, 'error': 'already_used'}

    # Выдаём награду
    if promo['type'] == 'vip':
        vip.add_vip_days(user, promo['amount'], 'promo_' + code)
        reward_text = f"💎 VIP на {promo['amount']} дн."
    elif promo['type'] == 'coins':
        user.coin += promo['amount']
        reward_text = f"💰 {promo['amount']} монет"
    else:
        reward_text = ''

    # Записываем использование
    user.used_promos.append(code)
    promo['uses'] += 1

    return {'ok': True, 'reward_text': reward_text}
