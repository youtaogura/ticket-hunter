from dotenv import load_dotenv

from src.browser import TicketBrowser
from src.notifier import LineNotifier

load_dotenv()


def check_tickets(browser: TicketBrowser) -> dict | None:
    """
    全アーティスト・全イベント・全公演をチェックし、購入可能なチケットを探す。
    購入手続き画面に進めた場合はチケット情報を返す。見つからなければNone。
    """
    browser.goto_top()
    print("トップページを開きました")

    artists = browser.get_artist_links()
    print(f"アーティスト一覧を取得しました（{len(artists)}件）")

    for artist in artists:
        print(f"\n[アーティスト] {artist['name']}")
        browser.goto_artist(artist["href"])

        events = browser.get_event_links()
        print(f"  イベント一覧を取得しました（{len(events)}件）")

        for event in events:
            print(f"  [イベント] {event['name']}")
            browser.goto_event(event["href"])

            performances = browser.get_available_performances()
            print(f"    購入可能な公演: {len(performances)}件")

            for perf in performances:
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


def main():
    browser = TicketBrowser()
    notifier = LineNotifier()

    try:
        browser.start()
        print("ブラウザを起動しました")

        ticket = check_tickets(browser)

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
        else:
            print("\n購入可能なチケットは見つかりませんでした。")
            notifier.send("チケットチェック完了: 購入可能なチケットは見つかりませんでした。")

        input("\nEnterキーを押すとブラウザを閉じます...")

    finally:
        browser.close()
        print("ブラウザを閉じました")


if __name__ == "__main__":
    main()
