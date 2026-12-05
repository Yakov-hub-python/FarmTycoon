import pytest
from logic.expand import next_slot_number, next_slot_price, expand

# ===== ТЕСТЫ НОМЕРА И ЦЕНЫ СЛОТА =====

def test_next_slot_number(dummy_user):
    assert next_slot_number(dummy_user) == 9  # 8 стартовых слотов + 1

def test_next_slot_price_before_paid_slots(dummy_user):
    # 9-й слот — первый платный: 5000 * 3^(9-9) = 5000
    assert next_slot_price(dummy_user) == 5000

def test_next_slot_price_grows(dummy_user):
    dummy_user.slots = [None] * 10  # Следующий — 11-й
    # 5000 * 3^(11-9) = 45000
    assert next_slot_price(dummy_user) == 45000

# ===== ТЕСТЫ ПОКУПКИ =====

def test_expand_success(dummy_user):
    dummy_user.coin = 10000
    res = expand(dummy_user)

    assert res['ok'] is True
    assert res['price'] == 5000 #type: ignore
    assert res['slot_number'] == 9 #type: ignore
    assert dummy_user.coin == 5000
    assert len(dummy_user.slots) == 9
    assert dummy_user.slots[-1] is None

def test_expand_not_enough_coins(dummy_user):
    dummy_user.coin = 100
    res = expand(dummy_user)

    assert res['ok'] is False
    assert res['error'] == 'not_enough_coins'
    assert res['price'] == 5000 #type: ignore
    assert dummy_user.coin == 100          # Монеты не тронуты
    assert len(dummy_user.slots) == 8      # Слоты не добавлены

def test_expand_max_slots(dummy_user):
    dummy_user.coin = 10_000_000
    dummy_user.slots = [None] * 16  # Достигнут SLOT_MAX_COUNT
    res = expand(dummy_user)

    assert res['ok'] is False
    assert res['error'] == 'max_count_slots'
    assert len(dummy_user.slots) == 16
