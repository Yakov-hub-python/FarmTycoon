import pytest
from unittest.mock import patch
from logic.lootbox import (
    get_lootbox, roll_chance, roll_lootbox_drop,
    get_seed_fallback, plural_days, open_lootbox,
)

# ===== ТЕСТЫ КОНФИГА КЕЙСА =====

def test_get_lootbox_valid():
    box = get_lootbox('common')
    assert box is not None
    assert box['price'] == 10_000 #type: ignore

def test_get_lootbox_numeric_key():
    assert get_lootbox(1) is None       # Строки-числа не являются ключами

def test_get_lootbox_invalid():
    assert get_lootbox('mystic') is None

# ===== ТЕСТЫ РОЛЛА =====

def test_roll_chance_empty():
    assert roll_chance([]) is None

@patch('logic.lootbox.random.uniform', return_value=0.0)
def test_roll_chance_first_drop(mock_uniform):
    drops = get_lootbox('common')['drops'] #type: ignore
    assert roll_chance(drops) is drops[0]

@patch('logic.lootbox.random.uniform', return_value=99.99)
def test_roll_chance_last_drop(mock_uniform):
    # Сумма шансов common = 100, ролл 99.99 добирается до последнего дропа
    drops = get_lootbox('common')['drops'] #type: ignore
    assert roll_chance(drops) is drops[-1]

def test_roll_lootbox_drop_none():
    assert roll_lootbox_drop(None) is None

# ===== ТЕСТЫ КОМПЕНСАЦИИ ЗА СЕМЯ =====

def test_get_seed_fallback():
    # 500 кг × 1200 мон/кг × 0.8 = 480 000
    assert get_seed_fallback({'max_weight_kg': 500, 'price_per_kg': 1200}) == 480_000

def test_get_seed_fallback_bad_data():
    assert get_seed_fallback(None) == 0
    assert get_seed_fallback({}) == 0

# ===== ТЕСТЫ СКЛОНЕНИЯ =====

@pytest.mark.parametrize("days,expected", [
    (1, 'день'), (2, 'дня'), (5, 'дней'),
    (11, 'дней'), (21, 'день'), (22, 'дня'), (25, 'дней'),
])
def test_plural_days(days, expected):
    assert plural_days(days) == expected

# ===== ТЕСТЫ ОТКРЫТИЯ =====

def test_open_lootbox_invalid(dummy_user):
    assert open_lootbox(dummy_user, 'mystic')['error'] == 'invalid_lootbox' #type: ignore

def test_open_lootbox_no_money(dummy_user):
    dummy_user.coin = 100
    res = open_lootbox(dummy_user, 'common')
    assert res['ok'] is False
    assert res['error'] == 'not_enough_coins'
    assert dummy_user.coin == 100

def test_open_daily_case_uses_a_rolling_24_hour_cooldown(dummy_user):
    first_claim = 1_800_000_000
    with patch('logic.lootbox.now', side_effect=[
        first_claim,
        first_claim + 24 * 60 * 60 - 1,
        first_claim + 24 * 60 * 60,
    ]), patch('logic.lootbox.roll_lootbox_drop', return_value={'type': 'coins', 'amount': 1000}):
        first = open_lootbox(dummy_user, 'daily')
        too_soon = open_lootbox(dummy_user, 'daily')
        ready_again = open_lootbox(dummy_user, 'daily')

    assert first['ok'] is True
    assert too_soon['error'] == 'daily_already_claimed'
    assert ready_again['ok'] is True
    assert dummy_user.last_free_case == first_claim + 24 * 60 * 60
    assert dummy_user.coin == 3000

@patch('logic.lootbox.roll_lootbox_drop')
def test_open_lootbox_coins(mock_roll, dummy_user):
    mock_roll.return_value = {'type': 'coins', 'amount': 7_000}
    dummy_user.coin = 50_000
    res = open_lootbox(dummy_user, 'common')

    assert res['ok'] is True
    assert dummy_user.coin == 47_000    # 50 000 - 10 000 + 7 000
    assert 'монет' in res['text'] #type: ignore

@patch('logic.lootbox.roll_lootbox_drop')
def test_open_lootbox_vip(mock_roll, dummy_user):
    mock_roll.return_value = {'type': 'vip', 'days': 2}
    dummy_user.coin = 200_000
    res = open_lootbox(dummy_user, 'silver')

    assert res['ok'] is True
    assert dummy_user.coin == 100_000   # 200 000 - 100 000
    assert dummy_user.vip_until > 0
    assert 'VIP' in res['text'] #type: ignore

@patch('logic.lootbox.plant.plant', return_value={'ok': True})
@patch('logic.lootbox.roll_lootbox_drop')
@patch('logic.lootbox.random.random', return_value=0.0)
def test_open_lootbox_seed_planted(mock_rand, mock_roll, mock_plant, dummy_user):
    mock_roll.return_value = {'type': 'seed', 'pool': ['goldenGrape', 'moonWheat']}
    dummy_user.coin = 200_000
    res = open_lootbox(dummy_user, 'silver')

    assert res['ok'] is True
    assert dummy_user.coin == 100_000   # Только цена кейса
    assert 'посажено' in res['text'] #type: ignore

@patch('logic.lootbox.plant.plant', return_value={'ok': False, 'error': 'no_free_slots'})
@patch('logic.lootbox.roll_lootbox_drop')
def test_open_lootbox_seed_fallback(mock_roll, mock_plant, dummy_user):
    mock_roll.return_value = {'type': 'seed', 'pool': ['goldenGrape']}
    dummy_user.coin = 200_000
    res = open_lootbox(dummy_user, 'silver')

    assert res['ok'] is True
    # Golden grape: 200 000 - 100 000 (кейс) + 96 000 (компенсация)
    assert dummy_user.coin == 196_000
    assert 'Нет грядок' in res['text'] #type: ignore

@patch('logic.lootbox.roll_lootbox_drop')
def test_open_lootbox_unknown_crop_refund(mock_roll, dummy_user):
    mock_roll.return_value = {'type': 'seed', 'pool': ['fake_crop']}
    dummy_user.coin = 200_000
    res = open_lootbox(dummy_user, 'silver')

    assert res['ok'] is False
    assert res['error'] == 'unknown_crop'
    assert dummy_user.coin == 200_000   # Деньги за кейс вернулись

# ===== ТЕСТЫ ДЖЕКПОТА И ЗАГЛУШКИ =====

@patch('logic.lootbox.roll_lootbox_drop')
def test_open_lootbox_jackpot(mock_roll, dummy_user):
    mock_roll.return_value = {'type': 'coins', 'amount': 50_000, 'jackpot': True}
    dummy_user.coin = 50_000
    res = open_lootbox(dummy_user, 'common')

    assert res['ok'] is True
    assert dummy_user.coin == 90_000         # 50 000 - 10 000 + 50 000
    assert 'lucky' in dummy_user.owned_titles
    # Текст содержит и награду, и джекпот — а не только титул
    assert 'монет' in res['text'] #type: ignore
    assert 'джекпот' in res['text'] #type: ignore

@patch('logic.lootbox.plant.plant', return_value={'ok': True})
@patch('logic.lootbox.roll_lootbox_drop')
def test_open_lootbox_jackpot_seed(mock_roll, mock_plant, dummy_user):
    # Серебряный кейс: семенной джекпот — текст о посадке не теряется
    mock_roll.return_value = {'type': 'seed', 'pool': ['moonWheat'], 'jackpot': True}
    dummy_user.coin = 200_000
    res = open_lootbox(dummy_user, 'silver')

    assert res['ok'] is True
    assert dummy_user.coin == 100_000        # Только цена кейса
    assert 'lucky' in dummy_user.owned_titles
    assert 'посажено' in res['text'] #type: ignore
    assert 'джекпот' in res['text'] #type: ignore

@patch('logic.lootbox.roll_lootbox_drop')
def test_open_lootbox_unknown_type_stub(mock_roll, dummy_user):
    # Неизвестный тип дропа — заглушка вместо пустого текста, но ок True
    mock_roll.return_value = {'type': 'mystery'}
    dummy_user.coin = 50_000
    res = open_lootbox(dummy_user, 'common')

    assert res['ok'] is True
    assert res['text'] == '✅ Награда' #type: ignore
    assert dummy_user.coin == 40_000         # Кейс оплачен, награды нет
