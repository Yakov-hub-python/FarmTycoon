import random
from datetime import datetime, timezone, timedelta

import config
from logic import time as time_logic
from models import User


def get_ready_slots(user: User) -> list:
    '''
    Собирает список созревших и несобранных слотов игрока.
    Единственное место, где напоминалка решает «что готово»:
    делегирует проверку time.is_ready (агрономия, погода, шляпа).

    :param user: Игрок с заполненным списком slots
    :return list: Слоты, у которых time.is_ready == True
    '''
    return [slot for slot in user.slots if time_logic.is_ready(slot, user)]


def is_quiet_hours(now_sec: int) -> bool:
    '''
    Определяет, идёт ли сейчас тихий час (напоминания не шлются).
    Считает час от переданного unix-времени по UTC + смещение из конфига —
    таймзона хостинга не гарантирована, UTC надёжен.

    :param now_sec: Текущее время в unix-секундах
    :return bool: True, если час >= QUIET_START или < QUIET_END
    '''
    hour = datetime.fromtimestamp(now_sec, timezone.utc).hour
    offset = config.REMINDER['TZ_OFFSET_HOURS']
    return (hour + offset) % 24 >= config.REMINDER['QUIET_START'] or (hour + offset) % 24 < config.REMINDER['QUIET_END']


def roll_repeat_min() -> int:
    '''
    Генерирует случайный интервал до следующего напоминания, минут.
    Случайность — чтобы «пульс» бота не совпадал у всех игроков.

    :return int: Целое число от REPEAT_MIN_MIN до REPEAT_MAX_MIN включительно
    '''
    return random.randint(config.REMINDER['REPEAT_MIN_MIN'], config.REMINDER['REPEAT_MAX_MIN'])


def can_remind(user: User, now_sec: int) -> dict[str, bool | str]:
    '''
    Главный фильтр тика: решает, можно ли слать напоминание этому игроку.
    Проверки идут от дешёвых к дорогим; первая же неудача — короткий ответ.
    Ничего не мутирует и ничего не сохраняет — только решение.

    :param user: Игрок с полями remind_enabled, remind_count, remind_next_at
    :param now_sec: Текущее время в unix-секундах
    :return dict: ok: True — можно слать; иначе error: 'disabled' | 'limit' | 'cooldown' | 'quiet'
    '''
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
    '''
    Отмечает отправку напоминания: планирует следующий повтор
    (текущее время + случайные REPEAT_MIN–REPEAT_MAX минут) и наращивает счётчик партии.
    Сохранение в БД здесь НЕ делается — это дело хендлера.

    :param user: Игрок, мутируется in-place
    :param now_sec: Время отправки в unix-секундах
    '''
    user.remind_next_at = now_sec + roll_repeat_min() * 60
    user.remind_count += 1


def reset_batch(user: User) -> None:
    '''
    Сбрасывает счётчик «партии» напоминаний.
    Вызывается при сборе урожая и когда готовых слотов нет.

    :param user: Игрок, мутируется in-place (remind_next_at = 0, remind_count = 0)
    '''
    user.remind_next_at = 0
    user.remind_count = 0
