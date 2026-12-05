import pytest
from logic.promo import activate_promo

DB = {
    'promos': {
        'AUTUMN': {'type': 'coins', 'amount': 500, 'limit': 10, 'uses': 0},
        'VIPCODE': {'type': 'vip', 'amount': 3, 'limit': 0, 'uses': 0},  # limit 0 = без лимита
        'OLD': {'type': 'coins', 'amount': 100, 'limit': 1, 'uses': 1},
    }
}

# ===== ТЕСТЫ ОШИБОК =====

def test_promo_not_found(dummy_user):
    assert activate_promo(dummy_user, DB, 'NOPE')['error'] == 'not_found' #type: ignore

def test_promo_limit_reached(dummy_user):
    assert activate_promo(dummy_user, DB, 'OLD')['error'] == 'limit_reached' #type: ignore

def test_promo_already_used(dummy_user):
    dummy_user.used_promos = ['AUTUMN']
    assert activate_promo(dummy_user, DB, 'AUTUMN')['error'] == 'already_used' #type: ignore

# ===== ТЕСТЫ УСПЕХА =====

def test_promo_coins(dummy_user):
    res = activate_promo(dummy_user, DB, 'AUTUMN')

    assert res['ok'] is True
    assert dummy_user.coin == 1500       # 1000 + 500
    assert dummy_user.used_promos == ['AUTUMN']
    assert DB['promos']['AUTUMN']['uses'] == 1

def test_promo_case_insensitive(dummy_user):
    res = activate_promo(dummy_user, DB, 'autumn')
    assert res['ok'] is True
    assert dummy_user.used_promos == ['AUTUMN']  # Нормализован к верхнему

def test_promo_vip(dummy_user):
    res = activate_promo(dummy_user, DB, 'VIPCODE')

    assert res['ok'] is True
    assert dummy_user.vip_until > 0
    assert 'VIP' in res['reward_text'] #type: ignore

def test_promo_db_without_promos_key(dummy_user):
    res = activate_promo(dummy_user, {}, 'AUTUMN')
    assert res['ok'] is False
    assert res['error'] == 'not_found'
