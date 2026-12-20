# Ngày lưu thành số nguyên: 31/12/2026 là 20261231, nên so hai ngày chỉ là so hai số.
from datetime import date, datetime, timedelta


def to_number(d):
    return d.year * 10000 + d.month * 100 + d.day


def to_date(n):
    return date(n // 10000, n // 100 % 100, n % 100)


def today():
    return to_number(date.today())


def add_days(n, days):
    return to_number(to_date(n) + timedelta(days=days))


def is_valid_date(n):
    try:
        to_date(n)
        return True
    except (TypeError, ValueError):
        return False


# Đọc ngày dạng 31/12/2026. Sai định dạng hoặc ngày không có thật thì trả về -1.
def parse_date(text):
    try:
        return to_number(datetime.strptime(text.strip(), "%d/%m/%Y").date())
    except ValueError:
        return -1


def date_text(n):
    return f"{n % 100:02d}/{n // 100 % 100:02d}/{n // 10000}"
