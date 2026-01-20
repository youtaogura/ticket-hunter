import time
from pathlib import Path

from playwright.sync_api import sync_playwright, Page, BrowserContext

BASE_URL = "https://relief-ticket.jp"
BASE_BROWSER_DATA_DIR = Path(__file__).parent.parent / ".browser_data"


class TicketBrowser:
    def __init__(
        self,
        profile: str = "default",
        wait_seconds: float = 0,
        browser_data_dir: Path | None = None,
    ):
        self._playwright = None
        self._context: BrowserContext | None = None
        self._page: Page | None = None
        base_dir = browser_data_dir if browser_data_dir else BASE_BROWSER_DATA_DIR
        self._user_data_dir = base_dir / profile
        self._wait_seconds = wait_seconds

    def start(self) -> Page:
        self._user_data_dir.mkdir(parents=True, exist_ok=True)
        print(f"プロファイル: {self._user_data_dir.name}")

        self._playwright = sync_playwright().start()
        # システムにインストールされているChromeを使用
        # reCAPTCHA対策: 自動化検出を回避するオプションを追加
        self._context = self._playwright.chromium.launch_persistent_context(
            user_data_dir=str(self._user_data_dir),
            headless=False,
            channel="chrome",
            ignore_default_args=["--enable-automation"],
            args=["--disable-blink-features=AutomationControlled"],
        )
        self._page = (
            self._context.pages[0] if self._context.pages else self._context.new_page()
        )
        return self._page

    def close(self):
        if self._context:
            self._context.close()
        if self._playwright:
            self._playwright.stop()

    @property
    def page(self) -> Page:
        if self._page is None:
            raise RuntimeError("Browser not started")
        return self._page

    def _wait(self):
        time.sleep(self._wait_seconds)

    def goto_top(self):
        self.page.goto(BASE_URL)
        self._wait()

    def is_logged_in(self) -> bool:
        """ログイン状態をチェックする"""
        # ドロワーメニュー内の「ログイン中」テキストで判定
        login_status = self.page.query_selector("li.login-status")
        return login_status is not None

    def wait_for_login(self):
        """ログインするまで待機する"""
        self.goto_top()

        if self.is_logged_in():
            print("ログイン済みです")
            return

        print("ログインしてください...")
        print("ログインが完了したらEnterキーを押してください")
        input()

        # ログイン後にトップページをリロード
        self.goto_top()

    def goto_event(self, href: str):
        """イベントページへ遷移する"""
        self.page.goto(f"{BASE_URL}{href}")
        self._wait()

    def reload(self):
        """ページをリロードする"""
        self.page.reload()
        self.page.wait_for_load_state("networkidle")
        self._wait()

    def get_available_performances(self) -> list[dict]:
        """イベントページから購入可能な公演一覧を取得する"""
        performances = []
        items = self.page.query_selector_all("div.perform-list.list-group-item")

        for item in items:
            select = item.query_selector("select.ticket-select")
            if not select:
                continue

            options = select.query_selector_all("option[value]:not([value=''])")
            if not options:
                continue

            date_el = item.query_selector("div.lead")
            venue_el = item.query_selector("p.mb-0")
            price_el = item.query_selector("div.mr-3.lead")

            date = date_el.inner_text().strip() if date_el else ""
            venue = venue_el.inner_text().strip() if venue_el else ""
            price = price_el.inner_text().strip() if price_el else ""

            ticket_options = []
            for opt in options:
                value = opt.get_attribute("value")
                text = opt.inner_text().strip()
                ticket_options.append({"value": value, "text": text})

            performances.append({
                "date": date,
                "venue": venue,
                "price": price,
                "select": select,
                "options": ticket_options,
                "element": item,
            })

        return performances

    def try_purchase(self, performance: dict, quantity: int = 1) -> bool:
        """公演のチケット購入を試みる。成功したらTrue、エラーが出たらFalse"""
        select = performance["select"]
        options = performance["options"]

        if not options:
            return False

        # 指定枚数に一致するオプションを探す
        target_option = None
        for opt in options:
            # オプションのテキストから枚数を判定（例: "1枚", "2枚"）
            if f"{quantity}枚" in opt["text"]:
                target_option = opt
                break

        # 一致するオプションがなければ最初のオプションを使用
        if target_option is None:
            target_option = options[0]
            print(f"      [購入試行] {quantity}枚のオプションが見つからないため、{target_option['text']} を使用")

        select.select_option(value=target_option["value"])
        self._wait()

        submit_btn = performance["element"].query_selector(
            'button[type="submit"].btn-warning'
        )
        if not submit_btn:
            return False

        current_url = self.page.url
        submit_btn.click()
        self._wait()

        self.page.wait_for_load_state("networkidle")

        error_message = self.get_error_message()
        new_url = self.page.url

        if new_url != current_url:
            print(f"      [購入試行] 成功, 遷移後URL: {new_url}")
            return True

        print(f"      [購入試行] エラー: {error_message}, 遷移後URL: {new_url}")
        return False

    def get_error_message(self) -> str | None:
        """エラーメッセージを取得する。なければNone"""
        error = self.page.query_selector("#flashAlert.alert-danger")
        if error:
            text = error.inner_text().strip()
            if "ご購入いただけません" in text:
                return text
        return None

    def has_page_error(self) -> bool:
        """ページエラー（指定されたページが表示できません）が表示されているかチェック"""
        error = self.page.query_selector("div.card-outline-danger div.card-header.bg-danger")
        if error:
            text = error.inner_text().strip()
            if "指定されたページが表示できません" in text:
                return True
        return False

