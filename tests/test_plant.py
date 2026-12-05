import pytest
from unittest.mock import patch
from logic.plant import plant, harvest_slot

# ===== ТЕСТЫ ПОСАДКИ =====

def test_plant_success(dummy_user):
    # Сажаем пшеницу (стоит 15 монет)
    res = plant(dummy_user, 'wheat')
    
    assert res['ok'] is True
    assert dummy_user.coin == 985  # 1000 - 15
    assert dummy_user.slots[0] is not None
    assert dummy_user.slots[0]['crop'] == 'wheat'

def test_plant_no_money(dummy_user):
    dummy_user.coin = 10 # Монет не хватает
    res = plant(dummy_user, 'wheat')
    
    assert res['ok'] is False
    assert res['error'] == 'not_enough_coins'
    assert dummy_user.slots[0] is None

def test_plant_occupied_slot(dummy_user):
    dummy_user.slots[0] = {'crop': 'wheat', 'planted_at': 1000, 'weather_growth': 1.0, 'weather_sell': 1.0}
    res = plant(dummy_user, 'wheat', index=0)
    
    assert res['ok'] is False
    assert res['error'] == 'slot_occupied'

# ===== ТЕСТЫ СБОРА =====

@patch('logic.plant.roll_weight', return_value=2.0)
@patch('logic.plant.roll_mutation', return_value='common')
@patch('logic.plant.time_left', return_value=0)
def test_harvest_success(mock_time_left, mock_mutation, mock_weight, dummy_user):
    dummy_user.slots[0] = {
        'crop': 'wheat', 'planted_at': 1000, 'weather_growth': 1.0, 'weather_sell': 1.0
    }

    res = harvest_slot(dummy_user, index=0)

    assert res['ok'] is True
    assert dummy_user.slots[0] is None
    assert res['item']['reward'] == 36 #type: ignore
    assert dummy_user.coin == 1036
    assert dummy_user.stats['best_harvest'] == 36


@patch('logic.plant.time_left', return_value=10)
def test_harvest_not_ready(mock_time_left, dummy_user):
    dummy_user.slots[0] = {
        'crop': 'wheat', 'planted_at': 1000, 'weather_growth': 1.0, 'weather_sell': 1.0
    }

    res = harvest_slot(dummy_user, index=0)

    assert res['ok'] is False
    assert res['error'] == 'not_ready'
    assert res['left'] == 10
