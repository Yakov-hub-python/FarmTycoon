from logic.format import format_short_number, format_short_time, format_number

def test_format_number():
    assert format_number(1000) == "1 000"
    assert format_number("2500000") == "2 500 000"
    assert format_number(None) == "0" #type: ignore

def test_format_short_number():
    assert format_short_number(5000000) == "5млн"
    assert format_short_number(1500) == "1.5тыс"
    assert format_short_number(999) == "999"
    assert format_short_number(999_999) == "1млн"

def test_format_short_time():
    assert format_short_time(0) == "0с"
    assert format_short_time(65) == "1м 5с"
    assert format_short_time(3900) == "1ч 5м"
    assert format_short_time(86400 * 2 + 3600 * 3) == "2д 3ч"