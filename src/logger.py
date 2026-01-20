import sys
from datetime import datetime
from pathlib import Path

from src.timezone import now_jst

LOG_DIR = Path(__file__).parent.parent / "logs"


class HourlyLogger:
    """1時間ごとにファイルを分割するロガー"""

    def __init__(self):
        LOG_DIR.mkdir(exist_ok=True)
        self._current_hour: int | None = None
        self._file = None
        self._original_stdout = sys.stdout

    def _get_log_path(self, now: datetime) -> Path:
        """ログファイルのパスを取得"""
        return LOG_DIR / f"{now.strftime('%Y%m%d_%H')}00.log"

    def _rotate_if_needed(self):
        """必要に応じてログファイルをローテート"""
        now = now_jst()
        current_hour = now.hour

        if self._current_hour != current_hour:
            if self._file:
                self._file.close()

            log_path = self._get_log_path(now)
            self._file = open(log_path, "a", encoding="utf-8")
            self._current_hour = current_hour

    def write(self, message: str):
        """標準出力とファイルの両方に書き込む"""
        self._rotate_if_needed()

        # 標準出力
        self._original_stdout.write(message)
        self._original_stdout.flush()

        # ファイル
        if self._file:
            self._file.write(message)
            self._file.flush()

    def flush(self):
        self._original_stdout.flush()
        if self._file:
            self._file.flush()

    def close(self):
        if self._file:
            self._file.close()
            self._file = None

    def start(self):
        """ロギングを開始（sys.stdoutを置き換え）"""
        sys.stdout = self

    def stop(self):
        """ロギングを停止（sys.stdoutを元に戻す）"""
        sys.stdout = self._original_stdout
        self.close()
