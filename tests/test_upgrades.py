import pytest
from unittest.mock import patch
import config
from logic.upgrades import (
    get_upgrade_price, get_upgrade_cooldown_left, can_buy_upgrade, buy_upgrade
)

# ===== ТЕСТОВЫЙ КОНФИГ ЛАБОРATORИИ =====
# Подставляется вместо config.LAB_UPGRADES, чтобы тесты не зависели от реальных цен

LAB = {
    'genetics':  {'max_level': 5, 'base_price': 1000, 'price_multiplier': 2, 'cooldown_sec': 60},
    'selection': {'max_level': 5, 'base_price': 2000, 'price_multiplier': 2, 'cooldown_sec': 120},
    'agronomy':  {'max_level': 3, 'base_price': 3000, 'price_multiplier': 2, 'cooldown_sec': 180},
    'land':      {'max_level': 4, 'base_price': 5000, 'price_multiplier': 2, 'cooldown_sec': 300},
}


@pytest.fixture
def lab_config():
    with patch.object(config, 'LAB_UPGRADES', LAB):
        yield


# ===== ТЕСТЫ ЦЕНЫ =====

def test_get_upgrade_price_unknown_key(dummy_user):
    assert get_upgrade_price(dummy_user, 'rocket') is None

def test_get_upgrade_price_formula(dummy_user, lab_config):
    dummy_user.upgrades['genetics'] = 0
    assert get_upgrade_price(dummy_user, 'genetics') == 1000  # 1000 * 2^0

    dummy_user.upgrades['genetics'] = 2
    assert get_upgrade_price(dummy_user, 'genetics') == 4000  # 1000 * 2^2

def test_get_upgrade_price_max_level(dummy_user, lab_config):
    dummy_user.upgrades['genetics'] = 5
    assert get_upgrade_price(dummy_user, 'genetics') is None

# ===== ТЕСТЫ КУЛДАУНА =====

@patch('logic.upgrades.time.now', return_value=1000)
def test_get_upgrade_cooldown_left(mock_now, dummy_user):
    dummy_user.upgrade_cooldowns['genetics'] = 1042
    assert get_upgrade_cooldown_left(dummy_user, 'genetics') == 42

@patch('logic.upgrades.time.now', return_value=1000)
def test_get_upgrade_cooldown_expired(mock_now, dummy_user):
    dummy_user.upgrade_cooldowns['genetics'] = 500  # Кулдаун давно прошёл
    assert get_upgrade_cooldown_left(dummy_user, 'genetics') == 0

# ===== ТЕСТЫ ПРОВЕРКИ ПОКУПКИ =====

def test_can_buy_upgrade_invalid_key(dummy_user):
    res = can_buy_upgrade(dummy_user, 'rocket')
    assert res['ok'] is False
    assert res['error'] == 'invalid_key'

def test_can_buy_upgrade_max_level(dummy_user, lab_config):
    dummy_user.upgrades['agronomy'] = 3
    res = can_buy_upgrade(dummy_user, 'agronomy')
    assert res['ok'] is False
    assert res['error'] == 'max_level'

@patch('logic.upgrades.time.now', return_value=1000)
def test_can_buy_upgrade_cooldown(mock_now, dummy_user, lab_config):
    dummy_user.upgrade_cooldowns['genetics'] = 1120  # Осталось 120 сек
    res = can_buy_upgrade(dummy_user, 'genetics')
    assert res['ok'] is False
    assert res['error'] == 'cooldown'
    assert res['left_sec'] == 120 #type: ignore

def test_can_buy_upgrade_not_enough_coins(dummy_user, lab_config):
    dummy_user.coin = 500
    res = can_buy_upgrade(dummy_user, 'genetics')
    assert res['ok'] is False
    assert res['error'] == 'not_enough_coins'
    assert res['price'] == 1000 #type: ignore

def test_can_buy_upgrade_ok(dummy_user, lab_config):
    res = can_buy_upgrade(dummy_user, 'genetics')
    assert res['ok'] is True
    assert res['price'] == 1000 #type: ignore

# ===== ТЕСТЫ ПОКУПКИ =====

@patch('logic.upgrades.time.now', return_value=1000)
def test_buy_upgrade_success(mock_now, dummy_user, lab_config):
    dummy_user.coin = 10000
    res = buy_upgrade(dummy_user, 'genetics')

    assert res['ok'] is True
    assert res['price'] == 1000 #type: ignore
    assert res['new_level'] == 1 #type: ignore
    assert dummy_user.coin == 9000      # 10000 - 1000
    assert dummy_user.upgrades['genetics'] == 1
    assert dummy_user.upgrade_cooldowns['genetics'] == 1060  # 1000 + 60

@patch('logic.upgrades.time.now', return_value=1000)
def test_buy_upgrade_no_charge_on_cooldown(mock_now, dummy_user, lab_config):
    dummy_user.upgrade_cooldowns['genetics'] = 2000  # Ещё в кулдауне
    res = buy_upgrade(dummy_user, 'genetics')

    assert res['ok'] is False
    assert res['error'] == 'cooldown'
    assert dummy_user.coin == 1000                # Монеты не тронуты
    assert dummy_user.upgrades['genetics'] == 0   # Уровень не вырос

@patch('logic.upgrades.time.now', return_value=1000)
def test_buy_upgrade_land_adds_slot(mock_now, dummy_user, lab_config):
    dummy_user.coin = 10000
    res = buy_upgrade(dummy_user, 'land')

    assert res['ok'] is True
    assert dummy_user.coin == 5000       # 10000 - 5000
    assert dummy_user.upgrades['land'] == 1
    assert len(dummy_user.slots) == 9    # Было 8, стал 9
    assert dummy_user.slots[-1] is None  # Новый слот пустой

@patch('logic.upgrades.time.now', return_value=1000)
def test_buy_upgrade_land_max_slots(mock_now, dummy_user, lab_config):
    dummy_user.coin = 10000
    dummy_user.slots = [None] * config.SLOT_TOTAL_MAX  # Лимит слотов достигнут

    res = buy_upgrade(dummy_user, 'land')

    assert res['ok'] is False
    assert res['error'] == 'max_slots'
    assert dummy_user.coin == 10000            # Монеты не списаны
    assert len(dummy_user.slots) == config.SLOT_TOTAL_MAX  # Слоты не добавлены
