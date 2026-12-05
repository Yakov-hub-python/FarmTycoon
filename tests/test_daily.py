import pytest
from datetime import datetime, timezone, timedelta
from logic.daily import day_key, get_streak_state, claim

# ===== ХЕЛПЕР: ФИКСИРОВАННЫЕ МЕТКИ (UTC+3, как в конфиге) =====

def ts(y: int, m: int, d: int, h: int, mi: int = 0) -> int:
    return int(datetime(y, m, d, h, mi, tzinfo=timezone(timedelta(hours=3))).timestamp())

NOW = ts(2026, 11, 28, 12)          # сегодня 12:00
YESTERDAY = ts(2026, 11, 27, 15)    # вчера
TWO_DAYS_AGO = ts(2026, 11, 26, 15) # позавчера

# Формула награды: BASE_REWARD_BONUS + day * STREAK_BONUS + min(BALANCE_CAP, round(coin / BALANCE_DIVISOR))
# При dummy_user.coin = 1000: 5000 + day * 1000 + 10

# ===== ТЕСТЫ КЛЮЧА ДНЯ =====

def test_day_key():
    assert day_key(NOW) == '2026-11-28'

def test_day_key_border():  # 23:50 и 00:10 — разные дни
    assert day_key(ts(2026, 11, 27, 23, 50)) == '2026-11-27'
    assert day_key(ts(2026, 11, 28, 0, 10)) == '2026-11-28'

# ===== ТЕСТЫ СОСТОЯНИЯ СЕРИИ =====

def test_first_ever_claim(dummy_user):
    dummy_user.streak_last_claim = 0
    state = get_streak_state(dummy_user, NOW)
    assert state['can_claim'] is True
    assert state['day'] == 1
    assert state['next_reward'] == 6010   # 5000 + 1*1000 + 10

def test_claimed_today(dummy_user):
    dummy_user.streak_days = 3
    dummy_user.streak_last_claim = ts(2026, 11, 28, 9)
    state = get_streak_state(dummy_user, NOW)
    assert state['can_claim'] is False   # Уже забрал сегодня
    assert state['day'] == 3
    assert state['continues'] is True

def test_claimed_yesterday(dummy_user):
    dummy_user.streak_days = 3
    dummy_user.streak_last_claim = YESTERDAY
    state = get_streak_state(dummy_user, NOW)
    assert state['can_claim'] is True
    assert state['day'] == 4             # Серия продолжается
    assert state['next_reward'] == 9010  # 5000 + 4*1000 + 10

def test_streak_broken(dummy_user):
    dummy_user.streak_days = 5
    dummy_user.streak_last_claim = TWO_DAYS_AGO  # Пропустил день
    state = get_streak_state(dummy_user, NOW)
    assert state['can_claim'] is True
    assert state['day'] == 1             # Сброс
    assert state['continues'] is False
    assert state['next_reward'] == 6010

def test_streak_max_day(dummy_user):
    dummy_user.streak_days = 10          # Выше длины таблицы наград (7)
    dummy_user.streak_last_claim = YESTERDAY
    state = get_streak_state(dummy_user, NOW)
    assert state['day'] == 7
    assert state['next_reward'] == 12010 # 5000 + 7*1000 + 10

@pytest.mark.parametrize("coin,expected_balance_part", [
    (0, 0),            # Пустой баланс — только база и серия
    (1000, 10),        # round(1000 / 100)
    (500_000, 5000),   # Ровно на капе: min(5000, 5000)
    (1_000_000, 5000), # Выше капа — ограничено BALANCE_CAP
])
def test_reward_balance_component(dummy_user, coin, expected_balance_part):
    dummy_user.coin = coin
    state = get_streak_state(dummy_user, NOW)
    assert state['next_reward'] == 5000 + 1 * 1000 + expected_balance_part

# ===== ТЕСТЫ ЗАБОРА =====

def test_claim_success(dummy_user):
    dummy_user.streak_days = 2
    dummy_user.streak_last_claim = YESTERDAY
    res = claim(dummy_user, NOW)

    assert res['reward'] == 8010         # 5000 + 3*1000 + 10
    assert dummy_user.streak_days == 3
    assert dummy_user.streak_best == 3   # Рекорд обновился
    assert dummy_user.streak_last_claim == NOW

def test_claim_updates_best(dummy_user):
    dummy_user.streak_days = 1
    dummy_user.streak_best = 5           # Старый рекорд выше
    dummy_user.streak_last_claim = YESTERDAY
    claim(dummy_user, NOW)

    assert dummy_user.streak_days == 2
    assert dummy_user.streak_best == 5   # Рекорд не ухудшился

def test_claim_twice_a_day(dummy_user):
    dummy_user.streak_days = 2
    dummy_user.streak_last_claim = ts(2026, 11, 28, 9)
    before = dict(streak_days=dummy_user.streak_days, best=dummy_user.streak_best)

    res = claim(dummy_user, NOW)
    assert res['reward'] == 0            # Предохранитель от гонок
    assert dummy_user.streak_days == before['streak_days']
    assert dummy_user.streak_best == before['best']

def test_claim_across_midnight(dummy_user):
    # Забор в 23:50 и в 00:10 — два разных дня серии
    dummy_user.streak_days = 1
    dummy_user.streak_last_claim = ts(2026, 11, 27, 23, 50)
    state = get_streak_state(dummy_user, ts(2026, 11, 28, 0, 10))
    assert state['can_claim'] is True
    assert state['day'] == 2