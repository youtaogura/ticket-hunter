import re
from datetime import date, datetime, timedelta, time

from src.timezone import JST


def parse_performance_date(date_str: str) -> date | None:
    """
    公演日時文字列から日付を抽出する。
    例: "2026/01/23(金) 18:00" -> date(2026, 1, 23)
    """
    match = re.search(r"(\d{4})/(\d{1,2})/(\d{1,2})", date_str)
    if not match:
        return None

    year = int(match.group(1))
    month = int(match.group(2))
    day = int(match.group(3))

    return date(year, month, day)


def is_in_sale_period(performance_date: date, now: datetime) -> bool:
    """
    現在が販売期間内かどうか判定する（JST）。
    販売期間: 公演日の5日前 11:00 〜 公演日の2日前 11:59
    """
    sale_start = datetime.combine(
        performance_date - timedelta(days=5),
        time(11, 0),
        tzinfo=JST,
    )

    sale_end = datetime.combine(
        performance_date - timedelta(days=2),
        time(11, 59, 59),
        tzinfo=JST,
    )

    return sale_start <= now <= sale_end
