from models import User


def get_top_coins(users: list[User], limit: int = 10) -> list[User]:
    '''Сортирует игроков по количеству монет и возвращает топ N.'''
    return sorted(users, key=lambda u: u.coin, reverse=True)[:limit]


def get_top_harvest(users: list[User], limit: int = 10) -> list[User]:
    '''Сортирует игроков по лучшему урожаю и возвращает топ N.'''
    users_list = [u for u in users if u.stats.best_harvest > 0]
    users_list.sort(key=lambda u: u.stats.best_harvest, reverse=True)
    return users_list[:limit]