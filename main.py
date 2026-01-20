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


def parse_args() -> tuple[TicketFilter, int | None]:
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

    args = parser.parse_args()

    ticket_filter = TicketFilter(
        artist=args.artist,
        event=args.event,
        date=args.date,
        time=args.time,
    )

    return ticket_filter, args.interval


def main():
    ticket_filter, interval = parse_args()
    browser = TicketBrowser()
    notifier = LineNotifier()
    cache_manager = PerformanceCacheManager()
    logger = HourlyLogger()

    logger.start()

    print(f"フィルター設定: {ticket_filter}")
    if interval:
        print(f"定期実行モード: {interval}秒ごとにチェック")

    try:
        browser.start()
        print("ブラウザを起動しました")

        # ログイン待機
        browser.wait_for_login()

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

        input("\nEnterキーを押すとブラウザを閉じます...")

    finally:
        browser.close()
        print("ブラウザを閉じました")
        logger.stop()


if __name__ == "__main__":
    main()
