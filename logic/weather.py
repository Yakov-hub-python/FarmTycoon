from .time import now
import config

def get_current_event() -> dict[str, str | int]:
    '''
    Получение текущего ивента
    '''
    
    two_hours = 2 * 60 * 60
    index = int((now() / two_hours) % len(config.WEATHER))
    return config.WEATHER[index]