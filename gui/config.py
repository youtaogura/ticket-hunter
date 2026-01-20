import json
import sys
from pathlib import Path


def get_app_support_dir() -> Path:
    """アプリケーションサポートディレクトリを取得"""
    if sys.platform == "win32":
        # Windows: %APPDATA%\TicketHunter
        import os
        app_data = os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming")
        app_support = Path(app_data) / "TicketHunter"
    elif sys.platform == "darwin":
        # macOS: ~/Library/Application Support/TicketHunter
        app_support = Path.home() / "Library" / "Application Support" / "TicketHunter"
    else:
        # Linux: ~/.config/TicketHunter
        app_support = Path.home() / ".config" / "TicketHunter"

    app_support.mkdir(parents=True, exist_ok=True)
    return app_support


def get_config_path() -> Path:
    """設定ファイルのパスを取得"""
    return get_app_support_dir() / "config.json"


def get_browser_data_dir() -> Path:
    """ブラウザデータの保存先を取得"""
    return get_app_support_dir() / ".browser_data"


def get_logs_dir() -> Path:
    """ログファイルの保存先を取得"""
    logs_dir = get_app_support_dir() / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    return logs_dir


DEFAULT_CONFIG = {
    "line_channel_access_token": "",
    "line_user_id": "",
    "default_profile": "default",
    "default_quantity": 1,
    "default_wait": 0.0,
}


def load_config() -> dict:
    """設定を読み込む"""
    config_path = get_config_path()
    if config_path.exists():
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                config = json.load(f)
                # デフォルト値をマージ
                return {**DEFAULT_CONFIG, **config}
        except (json.JSONDecodeError, IOError):
            pass
    return DEFAULT_CONFIG.copy()


def save_config(config: dict):
    """設定を保存する"""
    config_path = get_config_path()
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
