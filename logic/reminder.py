import random
from datetime import datetime, timezone, timedelta

import config
from logic import time as time_logic
from models import User


def get_ready_slots(user: User) -> list:
    '''Собирает список созревших слотов игрока.'''
    return [slot for slot in user.slots if time_logic.is_ready(slot, user)]


def is_quiet_hours(now_sec: int) -> bool:
    '''Определяет, идёт ли сейчас тихий час.'''
    hour = datetime.fromtimestamp(now_sec, timezone.utc).hour
    offset = config.REMINDER['TZ_OFFSET_HOURS']
    return (hour + offset) % 24 >= config.REMINDER['QUIET_START'] or (hour + offset) % 24 < config.REMINDER['QUIET_END']


def roll_repeat_min() -> int:
    '''Случайный интервал до следующего напоминания.'''
    return random.randint(config.REMINDER['REPEAT_MIN_MIN'], config.REMINDER['REPEAT_MAX_MIN'])


def can_remind(user: User, now_sec: int) -> dict[str, bool | str]:
    '''Главный фильтр тика напоминаний.'''
    if user.remind_enabled is not True:
        return {'ok': False, 'error': 'disabled'}
    if user.remind_count >= config.REMINDER['MAX_PER_BATCH']:
        return {'ok': False, 'error': 'limit'}
    if now_sec < user.remind_next_at:
        return {'ok': False, 'error': 'cooldown'}
    if is_quiet_hours(now_sec):
        return {'ok': False, 'error': 'quiet'}
    return {'ok': True}


def mark_sent(user: User, now_sec: int) -> None:
    '''Отмечает отправку напоминания.'''
    user.remind_next_at = now_sec + roll_repeat_min() * 60
    user.remind_count += 1


def reset_batch(user: User) -> None:
    '''Сбрасывает счётчик «партии» напоминаний.'''
    user.remind_next_at = 0
    user.remind_count = 0