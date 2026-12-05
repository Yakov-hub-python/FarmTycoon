from models import User


def get_top_coins(users: list[User], limit: int = 10) -> list[User]:
    '''
    Сортирует игроков по количеству монет и возвращает топ N.

    :param users: Список игроков (например, из db.get_all_users())
    :param limit: Сколько игроков вернуть (по умолчанию 10)
    :return list: Отсортированный топ
    '''
    return sorted(users, key=lambda u: u.coin, reverse=True)[:limit]


def get_top_harvest(users: list[User], limit: int = 10) -> list[User]:
    '''
    Сортирует игроков по лучшему урожаю и возвращает топ N.

    :param users: Список игроков
    :param limit: Сколько игроков вернуть (по умолчанию 10)
    :return list: Отсортированный топ
    '''
    users_list = [u for u in users if u.stats.get('best_harvest', 0) > 0] #type: ignore
    users_list.sort(key=lambda u: u.stats['best_harvest'], reverse=True) #type: ignore
    return users_list[:limit]
