from dataclasses import dataclass
from datetime import date, datetime, time

from src.sale_period import is_in_sale_period
from src.timezone import JST


@dataclass
class PerformanceCache:
    href: str  # イベントページのパス (例: "/events/artist/42/131")
    date_str: str  # 公演日時文字列 "2026/01/23(金) 18:00"
    performance_date: date  # パースした公演日
    artist_name: str
    event_name: str


class PerformanceCacheManager:
    def __init__(self):
        self._cache: list[PerformanceCache] = []
        self._last_update: datetime | None = None

    def add(self, item: PerformanceCache):
        self._cache.append(item)

    def set_updated(self, now: datetime):
        self._last_update = now

    def get_in_sale_period(self, now: datetime) -> list[PerformanceCache]:
        """販売期間内の公演のみを返す"""
        return [
            item
            for item in self._cache
            if is_in_sale_period(item.performance_date, now)
        ]

    def should_refresh(self, now: datetime) -> bool:
        """キャッシュをリフレッシュすべきかどうか判定（JST）"""
        if self._last_update is None:
            return True

        today_11am = datetime.combine(now.date(), time(11, 0), tzinfo=JST)

        # 現在11:00以降 かつ 前回更新が今日の11:00より前
        if now >= today_11am and self._last_update < today_11am:
            return True

        return False

    def clear(self):
        self._cache.clear()
        self._last_update = None

    def is_empty(self) -> bool:
        return len(self._cache) == 0

    def __len__(self) -> int:
        return len(self._cache)
