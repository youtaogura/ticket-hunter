from datetime import datetime, timezone, timedelta

JST = timezone(timedelta(hours=9))


def now_jst() -> datetime:
    """現在時刻をJSTで取得"""
    return datetime.now(JST)
