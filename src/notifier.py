import os

from linebot.v3.messaging import (
    Configuration,
    ApiClient,
    MessagingApi,
    PushMessageRequest,
    TextMessage,
)


class LineNotifier:
    def __init__(self):
        channel_access_token = os.environ.get("LINE_CHANNEL_ACCESS_TOKEN")
        self._user_id = os.environ.get("LINE_USER_ID")

        if not channel_access_token or not self._user_id:
            self._api = None
            return

        configuration = Configuration(access_token=channel_access_token)
        self._api = MessagingApi(ApiClient(configuration))

    def is_configured(self) -> bool:
        return self._api is not None

    def send(self, message: str):
        if not self._api:
            print("[LINE通知] 設定されていないためスキップします")
            return

        request = PushMessageRequest(
            to=self._user_id,
            messages=[TextMessage(text=message)],
        )
        self._api.push_message(request)
        print("[LINE通知] 送信しました")
