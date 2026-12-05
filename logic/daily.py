from datetime import datetime, timezone, timedelta

from config import STREAK_BONUS, STREAK_REWARDS, STREAK_TZ_OFFSET_HOURS, BASE_REWARD_BONUS, BALANCE_CAP, BALANCE_DIVISOR
from models import User

REWARDS = STREAK_REWARDS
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


def get_streak_state(user: User, now_sec: int) -> dict[str, bool | int]:
    '''
    Считает состояние ежедневной серии входов.
    Серия живёт по календарной дате (UTC+3), а не «24 часа с последнего забора»:
    забор в 23:50 и в 00:10 следующего дня — это два разных дня серии.
    Серия продолжается, только если последний забор был «вчера» (или сегодня).
    Пропуск полного календарного дня сбрасывает серию на 1.
    Дни выше длины таблицы наград дают последнюю (максимальную) награду.

    :param user: Данные игрока
    :param now_sec: Текущее Unix-время в секундах
    :return dict: canClaim (can_claim), day, continues, nextReward (next_reward)
    '''
    today = day_key(now_sec)
    yesterday = day_key(now_sec - 24 * 60 * 60)
    was_today = user.streak_last_claim > 0 and day_key(user.streak_last_claim) == today
    was_yesterday = user.streak_last_claim > 0 and day_key(user.streak_last_claim) == yesterday

    can_claim = not was_today
    if can_claim:
        day = min(user.streak_days + 1, len(REWARDS)) if was_yesterday else 1
    else:
        day = min(user.streak_days, len(REWARDS))
    reward: int = BASE_REWARD_BONUS + day * STREAK_BONUS + min(BALANCE_CAP, round(user.coin / BALANCE_DIVISOR))
    return {
        'can_claim': can_claim,
        'day': day,
        'continues': was_today or was_yesterday,
        'next_reward': reward,
    }


def claim(user: User, now_sec: int) -> dict[str, int]:
    '''
    Проводит забор ежедневной награды: двигает поля серии.
    Вызывается ТОЛЬКО после проверки get_streak_state()['can_claim'] в обработчике,
    но содержит защитный предохранитель от гонок: если забор уже был сегодня,
    возвращает reward: 0 и не мутирует ничего.

    :param user: Данные игрока (мутируются поля streak_days / streak_best / streak_last_claim)
    :param now_sec: Текущее Unix-время в секундах
    :return dict: Начисляемая награда в монетах (0 — если забор недоступен)
    '''
    state = get_streak_state(user, now_sec)
    if not state['can_claim']:
        return {'reward': 0}
    user.streak_days = state['day']
    user.streak_best = max(user.streak_best, state['day'])
    user.streak_last_claim = now_sec
    return {'reward': state['next_reward']}
