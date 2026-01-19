from dataclasses import dataclass
import re


@dataclass
class TicketFilter:
    artist: str | None = None
    event: str | None = None
    date: str | None = None  # 例: "2026/01/23"
    time: str | None = None  # 例: "18:00"

    def matches_artist(self, artist_name: str) -> bool:
        if self.artist is None:
            return True
        return self.artist in artist_name

    def matches_event(self, event_name: str) -> bool:
        if self.event is None:
            return True
        return self.event in event_name

    def matches_performance(self, date_str: str) -> bool:
        """
        公演日時をチェックする。
        date_str の形式例: "2026/01/23(金) 18:00"
        """
        if self.date is None and self.time is None:
            return True

        if self.date is not None:
            if self.date not in date_str:
                return False

        if self.time is not None:
            time_match = re.search(r"(\d{1,2}:\d{2})", date_str)
            if time_match:
                perf_time = time_match.group(1)
                if perf_time != self.time:
                    return False
            else:
                return False

        return True

    def is_empty(self) -> bool:
        return (
            self.artist is None
            and self.event is None
            and self.date is None
            and self.time is None
        )

    def __str__(self) -> str:
        parts = []
        if self.artist:
            parts.append(f"アーティスト: {self.artist}")
        if self.event:
            parts.append(f"イベント: {self.event}")
        if self.date:
            parts.append(f"日付: {self.date}")
        if self.time:
            parts.append(f"時間: {self.time}")
        return ", ".join(parts) if parts else "フィルターなし"
