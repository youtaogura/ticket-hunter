import argparse
import time

from dotenv import load_dotenv

from src.browser import TicketBrowser
from src.cache import PerformanceCache, PerformanceCacheManager
from src.filter import TicketFilter
from src.logger import HourlyLogger
from src.notifier import LineNotifier
from src.sale_period import parse_performance_date
from src.timezone import now_jst

load_dotenv()


def build_cache(
    browser: TicketBrowser,
    ticket_filter: TicketFilter,
    cache_manager: PerformanceCacheManager,
):
    """一周目: 全公演をスキャンしてキャッシュに保存"""
    print("\n[キャッシュ構築] 全公演情報をスキャンします...")

    browser.goto_top()
    artists = browser.get_artist_links()
    print(f"アーティスト一覧を取得しました（{len(artists)}件）")

    for artist in artists:
        if not ticket_filter.matches_artist(artist["name"]):
            continue

        print(f"  [アーティスト] {artist['name']}")
        browser.goto_artist(artist["href"])

        events = browser.get_event_links()

        for event in events:
            if not ticket_filter.matches_event(event["name"]):
                continue

            print(f"    [イベント] {event['name']}")
            browser.goto_event(event["href"])

            performances = browser.get_all_performances()

            for perf in performances:
                perf_date = parse_performance_date(perf["date"])
                if perf_date is None:
                    continue

                cache_item = PerformanceCache(
                    href=event["href"],
                    date_str=perf["date"],
                    performance_date=perf_date,
                    artist_name=artist["name"],
                    event_name=event["name"],
                )
                cache_manager.add(cache_item)
                print(f"      [公演] {perf['date']} {perf['venue']}")

            browser.go_back()
        browser.go_back()

    cache_manager.set_updated(now_jst())
    print(f"\n[キャッシュ構築完了] {len(cache_manager)}件の公演をキャッシュしました")


def check_tickets_from_cache(
    browser: TicketBrowser,
    cache_manager: PerformanceCacheManager,
    ticket_filter: TicketFilter,
) -> dict | None:
    """キャッシュから販売期間内の公演のみチェック"""
    now = now_jst()
    in_sale = cache_manager.get_in_sale_period(now)

    print(f"\n販売期間内の公演: {len(in_sale)}件")

    if not in_sale:
        return None

    # イベントごとにグループ化して効率的にチェック
    events_to_check: dict[str, list[PerformanceCache]] = {}
    for item in in_sale:
        if not ticket_filter.matches_performance(item.date_str):
            continue
        if item.href not in events_to_check:
            events_to_check[item.href] = []
        events_to_check[item.href].append(item)

    for href, items in events_to_check.items():
        first_item = items[0]
        print(f"\n[アーティスト] {first_item.artist_name}")
        print(f"  [イベント] {first_item.event_name}")

        browser.goto_event(href)
        performances = browser.get_available_performances()
        print(f"    購入可能な公演: {len(performances)}件")

        # キャッシュ内の公演日時と一致するものをチェック
        target_dates = {item.date_str for item in items}

        for perf in performances:
            if perf["date"] not in target_dates:
                print(f"    [公演] {perf['date']} {perf['venue']} - 販売期間外")
                continue

            print(f"    [公演] {perf['date']} {perf['venue']} {perf['price']}")

            if browser.try_purchase(perf):
                print("    → 購入手続き画面に進みました!")
                return {
                    "artist": first_item.artist_name,
                    "event": first_item.event_name,
                    "date": perf["date"],
                    "venue": perf["venue"],
                    "price": perf["price"],
                    "url": browser.page.url,
                }
            else:
                print("    → 購入できませんでした。次の公演をチェックします...")
                browser.goto_event(href)
                performances = browser.get_available_performances()

    return None


class PageError(Exception):
    """ページエラー（指定されたページが表示できません）"""

    pass


def rapid_check(
    browser: TicketBrowser,
    event_path: str,
    ticket_filter: TicketFilter,
    quantity: int = 1,
) -> dict | None:
    """高速モード: 現在のページから購入可能チケットをチェック（ページ遷移なし）"""
    browser.page.reload()
    browser.page.wait_for_load_state("networkidle")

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
            browser.page.reload()
            browser.page.wait_for_load_state("networkidle")

            if browser.has_page_error():
                raise PageError("指定されたページが表示できません")

            performances = browser.get_available_performances()
            i += 1

    return None


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="チケット自動購入アプリ")
    parser.add_argument("--artist", "-a", type=str, help="アーティスト名（部分一致）")
    parser.add_argument("--event", "-e", type=str, help="イベント名（部分一致）")
    parser.add_argument("--date", "-d", type=str, help="公演日（例: 2026/01/23）")
    parser.add_argument("--time", "-t", type=str, help="公演時間（例: 18:00）")
    parser.add_argument(
        "--interval",
        "-i",
        type=int,
        help="定期実行のインターバル（秒）。指定するとチケットが見つかるまで繰り返しチェック",
    )
    parser.add_argument(
        "--url",
        "-u",
        type=str,
        help="高速モード: イベントページのパス（例: /events/artist/40/127）を直接指定",
    )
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

    return parser.parse_args()


def main():
    args = parse_args()

    ticket_filter = TicketFilter(
        artist=args.artist,
        event=args.event,
        date=args.date,
        time=args.time,
    )

    browser = TicketBrowser(profile=args.profile)
    notifier = LineNotifier()
    logger = HourlyLogger()

    logger.start()

    # 高速モードかどうか
    is_rapid_mode = args.url is not None

    if is_rapid_mode:
        print(f"高速モード: {args.url}")
    else:
        print(f"フィルター設定: {ticket_filter}")

    if args.interval:
        print(f"定期実行モード: {args.interval}秒ごとにチェック")

    try:
        browser.start()
        print("ブラウザを起動しました")

        # ログイン待機
        browser.wait_for_login()

        if is_rapid_mode:
            run_rapid_mode(browser, args.url, ticket_filter, notifier, quantity=args.quantity)
        else:
            run_normal_mode(browser, ticket_filter, notifier, args.interval, quantity=args.quantity)

        input("\nEnterキーを押すとブラウザを閉じます...")

    finally:
        browser.close()
        print("ブラウザを閉じました")
        logger.stop()


def run_rapid_mode(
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
        print(f"\n[高速] チェック #{check_count} - {now_str}")

        try:
            ticket = rapid_check(browser, event_path, ticket_filter, quantity=quantity)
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


def run_normal_mode(
    browser: TicketBrowser,
    ticket_filter: TicketFilter,
    notifier: LineNotifier,
    interval: int | None,
):
    """通常モード: キャッシュを使った全公演チェック"""
    cache_manager = PerformanceCacheManager()

    check_count = 0
    while True:
        check_count += 1
        now = now_jst()
        now_str = now.strftime("%Y-%m-%d %H:%M:%S")
        print(f"\n{'='*50}")
        print(f"チェック #{check_count} - {now_str}")
        print(f"{'='*50}")

        # キャッシュリフレッシュ判定
        if cache_manager.should_refresh(now):
            if not cache_manager.is_empty():
                print("[キャッシュクリア] 11:00を過ぎたためキャッシュをクリアします")
            cache_manager.clear()
            build_cache(browser, ticket_filter, cache_manager)

        # 販売期間内の公演のみチェック
        ticket = check_tickets_from_cache(browser, cache_manager, ticket_filter)

        if ticket:
            print("\n購入可能なチケットを発見しました!")
            print("購入手続きを進めてください。")

            message = (
                f"チケットが見つかりました!\n\n"
                f"アーティスト: {ticket['artist']}\n"
                f"イベント: {ticket['event']}\n"
                f"日時: {ticket['date']}\n"
                f"会場: {ticket['venue']}\n"
                f"価格: {ticket['price']}\n"
                f"URL: {ticket['url']}"
            )
            notifier.send(message)
            break
        else:
            print("\n購入可能なチケットは見つかりませんでした。")

            if interval is None:
                break

            print(f"{interval}秒後に再チェックします...")
            time.sleep(interval)


if __name__ == "__main__":
    main()
