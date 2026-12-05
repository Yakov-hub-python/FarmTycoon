from .time import now
from .format import format_date
import config
from models import User

def is_vip_active(user: User) -> bool:
    '''
    Прокерка: активен ли VIP у игрока
    
    :param user: Данные игрока
    '''
    
    if not user.vip_until: return False
    return user.vip_until > now()

def apply_vip_bonus(reward: int, user: User) -> int:
    '''
    Прибавление бонуса VIP
    
    :param reward: Награда игрока
    :param user: Данные игрока
    '''
    
    if is_vip_active(user):
        return int(reward * config.VIP_BONUS_MULT)
    return reward

def add_vip_days(user: User, days: int, source: str = 'unknown'):
    '''
    Продление VIP на N дней
    
    :param user: Данные игрока
    :param days: Кол-во дней, на которые продлить VIP
    :param source: Нужно для логирования, откуда продливается VIP
    '''
    
    time_now = now()
    start_from = user.vip_until if is_vip_active(user) else time_now
    user.vip_until = start_from + (days * 24 * 60 * 60)
    
    result_date = format_date(user.vip_until)
    print(f'[VIP] user={user.id} +{days}d source={source} result={result_date}')