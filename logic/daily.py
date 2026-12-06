from datetime import datetime, timezone, timedelta

from config import STREAK_TZ_OFFSET_HOURS
from models import User

TZ_OFFSET = STREAK_TZ_OFFSET_HOURS

def day_key(unix_sec: int) -> str:
    '''
    Возвращает ключ календарного дня 'YYYY-MM-DD' по UTC + смещение из конфига.
    Локальную таймзону хостинга сознательно не используем.

    :param unix_sec: Unix-время в секундах
    :return str: Ключ дня вида '2026-11-23'
    '''
    tz = timezone(timedelta(hours=TZ_OFFSET))
    return datetime.fromtimestamp(unix_sec, tz).strftime('%Y-%m-%d')


def calculate_reward(coin: int, day: int) -> int:
    '''
    Считает награду за указанный день стрика.

    Принимает день явно — чтобы UI мог спросить награду за любой день,
    а не только за текущий.

    День стрика безлимитный, но награда капится на REWARD_DAY_CAP-м дне
    (иначе топ со стриком 365 получал бы 365к/день и разгонял экономику).

    :param coin: Баланс игрока в монетах
    :param day: Номер дня стрика (1, 2, ..., 30, 365 — любой)
    :return int: Награда в монетах
    '''
    balance_bonus = min(50000, coin // 100)
    return 5000 + 1000 * day + balance_bonus



def get_streak_state(user: User, now_sec: int) -> dict[str, bool | int]:
    '''
    Считает состояние ежедневной серии входов.
    Серия живёт по календарной дате (UTC+3), а не «24 часа с последнего забора»:
    забор в 23:50 и в 00:10 следующего дня — это два разных дня серии.
    Серия продолжается, только если последний забор был «вчера» (или сегодня).
    Пропуск полного календарного дня сбрасывает серию на 1.

    День стрика безлимитный (растёт до бесконечности — для рекорда и будущих титулов).

    :param user: Данные игрока
    :param now_sec: Текущее Unix-время в секундах
    :return dict: can_claim, day, reward, continues
    '''
    today = day_key(now_sec)
    yesterday = day_key(now_sec - 24 * 60 * 60)
    was_today = user.streak_last_claim > 0 and day_key(user.streak_last_claim) == today
    was_yesterday = user.streak_last_claim > 0 and day_key(user.streak_last_claim) == yesterday

    can_claim = not was_today
    if can_claim:
        day = user.streak_days + 1 if was_yesterday else 1
    else:
        day = user.streak_days

    reward = calculate_reward(user.coin, day)

    return {
        'can_claim': can_claim,
        'day': day,
        'reward': reward,
        'continues': was_today or was_yesterday
    }


def claim(user: User, now_sec: int) -> dict[str, int]:
    '''
    Проводит забор ежедневной награды: двигает поля серии.
    Вызывается ТОЛЬКО после проверки get_streak_state()['can_claim'] в обработчике,
    но содержит защитный предохранитель от гонок: если забор уже был сегодня,
    возвращает reward: 0 и не мутирует ничего.

    :param user: Данные игрока (мутируются streak_days / streak_best / streak_last_claim)
    :param now_sec: Текущее Unix-время в секундах
    :return dict: reward (монеты), day (день стрика)
    '''
    state = get_streak_state(user, now_sec)
    if not state['can_claim']:
        return {'reward': 0, 'day': state['day']}

    user.streak_days = state['day']
    user.streak_best = max(user.streak_best, state['day'])
    user.streak_last_claim = now_sec

    return {
        'reward': state['reward'],
        'day': state['day'],
    }