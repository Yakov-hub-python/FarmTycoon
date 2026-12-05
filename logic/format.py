from config import NUMBER_UNITS, TIME_UNITS
import math
from datetime import datetime

def format_number(n: int | float | str) -> str:
    """
    Форматирует число с разделителем тысяч (пробелом)
    
    :param n: Исходное число или строка
    :return: Строка вида '1 000 000'
    """
    try:
        val = float(n)
        if math.isnan(val) or math.isinf(val):
            return "0"
        # f"{val:,}" ставит запятые (1,000,000), меняем их на пробелы
        return f"{int(val):,}".replace(",", " ")
    except (ValueError, TypeError):
        return "0"

def format_short_number(n: int | float, max_fraction_digits: int = 1) -> str:
    """
    Сокращает число до короткой записи с суффиксом (тыс / млн / млрд / трлн)
    
    :param n: Исходное число
    :param max_fraction_digits: Максимум знаков после точки
    :return: Строка вида '5млн', '1.5тыс' или '0'
    """
    if not isinstance(n, (int, float)) or math.isnan(n) or math.isinf(n):
        return "0"

    sign = "-" if n < 0 else ""
    abs_n = abs(n)

    if abs_n < 1000:
        return f"{sign}{round(abs_n)}"

    for i, unit in enumerate(NUMBER_UNITS):
        value = unit["value"]
        if abs_n < value:
            continue

        scaled = round(abs_n / value, max_fraction_digits)

        if scaled >= 1000 and i > 0:
            bigger_unit = NUMBER_UNITS[i - 1]
            scaled = round(abs_n / bigger_unit["value"], max_fraction_digits)
            return f"{sign}{scaled:g}{bigger_unit['label']}"

        return f"{sign}{scaled:g}{unit['label']}"

    return "0"

def format_time(seconds: int | float) -> str:
    """
    Форматирует секунды в длинную строку: '15 сек.', '1 мин. 30 сек.', '1 ч. 10 мин.'
    
    :param seconds: Время в секундах
    """
    try:
        total = max(0, int(seconds))
    except (ValueError, TypeError):
        total = 0

    if total < 60:
        return f"{total} сек."

    minutes = total // 60
    secs = total % 60

    if total < 3600:
        parts = []
        if minutes > 0: parts.append(f"{minutes} мин.")
        if secs > 0: parts.append(f"{secs} сек.")
        return " ".join(parts)

    if total < 86400:
        hours = total // 3600
        remaining_minutes = (total % 3600) // 60
        parts = []
        if hours > 0: parts.append(f"{hours} ч.")
        if remaining_minutes > 0: parts.append(f"{remaining_minutes} мин.")
        return " ".join(parts)

    days = total // 86400
    remaining_hours = (total % 86400) // 3600
    parts = []
    if days > 0: parts.append(f"{days} дн.")
    if remaining_hours > 0: parts.append(f"{remaining_hours} ч.")
    return " ".join(parts)

def format_short_time(seconds: int | float, max_units: int = 2) -> str:
    '''
    Форматирует секунды в короткую строку без точек.

    :param seconds: Количество секунд
    :param max_units: Сколько единиц времени показывать (1 = «45м», 2 = «1ч 52м»)
    :return: Короткая строка времени
    '''
    try:
        seconds = max(0, int(seconds))
    except (ValueError, TypeError):
        seconds = 0

    start_idx = -1
    
    for i, unit in enumerate(TIME_UNITS):
        if seconds >= unit['sec']:
            start_idx = i
            break

    if start_idx == -1:
        return "0с"

    rest = seconds
    parts = []
    
    for i in range(start_idx, len(TIME_UNITS)):
        if len(parts) >= max_units:
            break
            
        unit = TIME_UNITS[i]
        sec = unit['sec']
        label = unit['label']
        
        value = rest // sec
        rest -= value * sec
        parts.append(f"{value}{label}")

    return " ".join(parts)

def format_date(timestamp: int) -> str:
    """
    Форматирует Unix-timestamp (в секундах) в дату вида 'YYYY.MM.DD'
    """
    try:
        dt = datetime.fromtimestamp(timestamp)
        return dt.strftime("%Y.%m.%d")
    except (ValueError, TypeError, OSError):
        return "1970.01.01"