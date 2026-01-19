import argparse
import time
from datetime import datetime

from dotenv import load_dotenv

from src.browser import TicketBrowser
from src.filter import TicketFilter
from src.notifier import LineNotifier

load_dotenv()


def check_tickets(browser: TicketBrowser, ticket_filter: TicketFilter) -> dict | None:
    """
    全アーティスト・全イベント・全公演をチェックし、購入可能なチケットを探す。
    購入手続き画面に進めた場合はチケット情報を返す。見つからなければNone。
    """
    browser.goto_top()
    print("トップページを開きました")

    artists = browser.get_artist_links()
    print(f"アーティスト一覧を取得しました（{len(artists)}件）")

    for artist in artists:
        if not ticket_filter.matches_artist(artist["name"]):
            print(f"\n[アーティスト] {artist['name']} - スキップ")
            continue

        print(f"\n[アーティスト] {artist['name']}")
        browser.goto_artist(artist["href"])

        events = browser.get_event_links()
        print(f"  イベント一覧を取得しました（{len(events)}件）")

        for event in events:
            if not ticket_filter.matches_event(event["name"]):
                print(f"  [イベント] {event['name']} - スキップ")
                continue

            print(f"  [イベント] {event['name']}")
            browser.goto_event(event["href"])

            performances = browser.get_available_performances()
            print(f"    購入可能な公演: {len(performances)}件")

            for perf in performances:
                if not ticket_filter.matches_performance(perf["date"]):
                    print(f"    [公演] {perf['date']} {perf['venue']} - スキップ")
                    continue

                print(f"    [公演] {perf['date']} {perf['venue']} {perf['price']}")

                if browser.try_purchase(perf):
                    print("    → 購入手続き画面に進みました!")
                    return {
                        "artist": artist["name"],
                        "event": event["name"],
                        "date": perf["date"],
                        "venue": perf["venue"],
                        "price": perf["price"],
                        "url": browser.page.url,
                    }
                else:
                    print("    → 購入できませんでした。次の公演をチェックします...")
                    browser.goto_event(event["href"])
                    performances = browser.get_available_performances()

            browser.go_back()

        browser.go_back()

    return None


def parse_args() -> tuple[TicketFilter, int | None]:
    parser = argparse.ArgumentParser(description="チケット自動購入アプリ")
    parser.add_argument("--artist", "-a", type=str, help="アーティスト名（部分一致）")
    parser.add_argument("--event", "-e", type=str, help="イベント名（部分一致）")
    parser.add_argument("--date", "-d", type=str, help="公演日（例: 2026/01/23）")
    parser.add_argument("--time", "-t", type=str, help="公演時間（例: 18:00）")
    parser.add_argument(
        "--interval", "-i", type=int, help="定期実行のインターバル（秒）。指定するとチケットが見つかるまで繰り返しチェック"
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

    print(f"フィルター設定: {ticket_filter}")
    if interval:
        print(f"定期実行モード: {interval}秒ごとにチェック")

    try:
        browser.start()
        print("ブラウザを起動しました")

        check_count = 0
        while True:
            check_count += 1
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"\n{'='*50}")
            print(f"チェック #{check_count} - {now}")
            print(f"{'='*50}")

            ticket = check_tickets(browser, ticket_filter)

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


if __name__ == "__main__":
    main()
