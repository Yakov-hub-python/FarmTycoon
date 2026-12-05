import pytest
from unittest.mock import patch
from datetime import datetime, timezone, timedelta
from logic.reminder import is_quiet_hours, roll_repeat_min, can_remind, mark_sent, reset_batch, get_ready_slots

def ts(y: int, m: int, d: int, h: int) -> int:
    return int(datetime(y, m, d, h, tzinfo=timezone(timedelta(hours=3))).timestamp())

# ===== ТЕСТЫ ТИХИХ ЧАСОВ (QUIET 22:00–09:00) =====

@pytest.mark.parametrize("hour,expected", [
    (0, True), (5, True), (8, True),   # До 9:00 — тихо
    (9, False), (12, False), (21, False),
    (22, True), (23, True),
])
def test_quiet_hours(hour, expected):
    assert is_quiet_hours(ts(2026, 11, 28, hour)) is expected

# ===== ТЕСТЫ ИНТЕРВАЛА =====

def test_roll_repeat_min_range():
    for _ in range(100):
        val = roll_repeat_min()
        assert 60 <= val <= 120          # REPEAT_MIN_MIN..REPEAT_MAX_MIN

# ===== ТЕСТЫ ФИЛЬТРА =====

def test_can_remind_ok(dummy_user):
    assert can_remind(dummy_user, ts(2026, 11, 28, 12)) == {'ok': True}

def test_can_remind_disabled(dummy_user):
    dummy_user.remind_enabled = False
    assert can_remind(dummy_user, 1000)['error'] == 'disabled' #type: ignore

def test_can_remind_limit(dummy_user):
    dummy_user.remind_count = 3          # MAX_PER_BATCH = 3
    assert can_remind(dummy_user, 1000)['error'] == 'limit' #type: ignore

def test_can_remind_cooldown(dummy_user):
    dummy_user.remind_next_at = 2000     # Следующее напоминание в будущем
    assert can_remind(dummy_user, 1000)['error'] == 'cooldown' #type: ignore

def test_can_remind_quiet(dummy_user):
    assert can_remind(dummy_user, ts(2026, 11, 28, 23))['error'] == 'quiet' #type: ignore

# ===== ТЕСТЫ ОТМЕТОК =====

def test_mark_sent(dummy_user):
    mark_sent(dummy_user, 1000)
    assert dummy_user.remind_count == 1
    # Следующее — через случайные 60–120 минут
    assert 1000 + 60 * 60 <= dummy_user.remind_next_at <= 1000 + 120 * 60

def test_reset_batch(dummy_user):
    dummy_user.remind_count = 3
    dummy_user.remind_next_at = 5000
    reset_batch(dummy_user)
    assert dummy_user.remind_next_at == 0
    assert dummy_user.remind_count == 0

# ===== ТЕСТЫ ГОТОВЫХ СЛОТОВ =====

@patch('logic.reminder.time_logic.is_ready', side_effect=[True, False, True])
def test_get_ready_slots(mock_ready, dummy_user):
    dummy_user.slots = [{'crop': 'wheat'}, None, {'crop': 'carrot'}]
    ready = get_ready_slots(dummy_user)
    assert len(ready) == 2
