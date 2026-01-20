import argparse

from dotenv import load_dotenv

from src.browser import TicketBrowser
from src.filter import TicketFilter
from src.logger import HourlyLogger
from src.notifier import LineNotifier
from src.timezone import now_jst

load_dotenv()


class PageError(Exception):
    """ページエラー（指定されたページが表示できません）"""

    pass


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="チケット自動購入アプリ")
    parser.add_argument(
        "--url",
        "-u",
        type=str,
        required=True,
        help="イベントページのパス（例: /events/artist/40/127）",
    )
    parser.add_argument("--date", "-d", type=str, help="公演日（例: 2026/01/23）")
    parser.add_argument("--time", "-t", type=str, help="公演時間（例: 18:00）")
    parser.add_argument(
        "--profile",
        "-p",
        type=str,
        default="default",
        help="ブラウザプロファイル名（並列実行時に別名を指定）",
    )
    parser.add_argument(
        "--quantity",
        "-q",
        type=int,
        default=1,
        help="購入するチケット枚数（デフォルト: 1）",
    )
    parser.add_argument(
        "--wait",
        "-w",
        type=float,
        default=0,
        help="各操作後の待機時間（秒）（デフォルト: 0）",
    )

    return parser.parse_args()


def run(
    browser: TicketBrowser,
    event_path: str,
    ticket_filter: TicketFilter,
    notifier: LineNotifier,
    quantity: int = 1,
):
    """高速モード: 指定イベントページを直接チェックするループ"""
    # 最初に1回だけイベントページに遷移
    browser.goto_event(event_path)

    check_count = 0
    while True:
        check_count += 1
        now_str = now_jst().strftime("%Y-%m-%d %H:%M:%S")
        print(f"\n[チェック] #{check_count} - {now_str}")

        try:
            ticket = check_tickets(browser, event_path, ticket_filter, quantity=quantity)
        except PageError as e:
            print(f"\n[エラー] {e}")
            notifier.send(f"ページエラーが発生しました\n\n{e}\n\nイベント: {event_path}")
            break

        if ticket:
            print("\n購入可能なチケットを発見しました!")
            print("購入手続きを進めてください。")

            message = (
                f"チケットが見つかりました!\n\n"
                f"イベント: {ticket['event']}\n"
                f"日時: {ticket['date']}\n"
                f"会場: {ticket['venue']}\n"
                f"価格: {ticket['price']}\n"
                f"URL: {ticket['url']}"
            )
            notifier.send(message)
            break


def check_tickets(
    browser: TicketBrowser,
    event_path: str,
    ticket_filter: TicketFilter,
    quantity: int = 1,
) -> dict | None:
    """現在のページから購入可能チケットをチェック（ページ遷移なし）"""
    browser.reload()

    if browser.has_page_error():
        raise PageError("指定されたページが表示できません")

    performances = browser.get_available_performances()

    if not performances:
        return None

    i = 0
    while i < len(performances):
        perf = performances[i]

        if not ticket_filter.matches_performance(perf["date"]):
            i += 1
            continue

        if browser.try_purchase(perf, quantity=quantity):
            return {
                "event": event_path,
                "date": perf["date"],
                "venue": perf["venue"],
                "price": perf["price"],
                "url": browser.page.url,
            }
        else:
            # 購入失敗時はページを再読み込みしてリストを再取得
            browser.reload()

            if browser.has_page_error():
                raise PageError("指定されたページが表示できません")

            performances = browser.get_available_performances()
            i += 1

    return None


def main():
    args = parse_args()

    ticket_filter = TicketFilter(
        date=args.date,
        time=args.time,
    )

    browser = TicketBrowser(profile=args.profile, wait_seconds=args.wait)
    notifier = LineNotifier()
    logger = HourlyLogger()

    logger.start()

    print(f"イベントページ: {args.url}")
    print(f"チケット枚数: {args.quantity}")
    print(f"待機時間: {args.wait}秒")
    if not ticket_filter.is_empty():
        print(f"フィルター設定: {ticket_filter}")

    try:
        browser.start()
        print("ブラウザを起動しました")

        # ログイン待機
        browser.wait_for_login()

        run(browser, args.url, ticket_filter, notifier, quantity=args.quantity)

        input("\nEnterキーを押すとブラウザを閉じます...")

    finally:
        browser.close()
        print("ブラウザを閉じました")
        logger.stop()


if __name__ == "__main__":
    main()
