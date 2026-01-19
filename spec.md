# チケット自動購入アプリ

## 概要

https://relief-ticket.jp/ というチケットのリセールサイトで、購入可能なチケットがあるかを定期的にチェックし、見つかったら購入手続き画面を開くアプリケーションを作成する。

## 技術要件

- 言語：Python
- ブラウザ操作ライブラリ：Playwrite
- 通知方法：Slack

## 機能詳細

- 実行を開始したら、1 分に 1 回販売状況をチェックするスクリプトを定期実行する。

### 販売状況チェックスクリプト処理詳細

```
<div class="card mb-4 card-top-category">
  <div class="card-header">
    <div class="h2 mb-0 text-primary">ARTIST</div>
  </div>
  <div class="card-body">
    <div class="row">
      <div class="col-sm-12 mb-2">
        <a class="btn btn-primary btn-block bg-warning" style="border-radius: 4px; padding-top:12px; padding-bottom: 12px; font-size:1.1rem;" href="/events/artist/11">
          timelesz<i class="fa fa-caret-right pull-right"></i>
</a>      </div>
      <div class="col-sm-12 mb-2">
        <a class="btn btn-primary btn-block bg-warning" style="border-radius: 4px; padding-top:12px; padding-bottom: 12px; font-size:1.1rem;" href="/events/artist/38">
          Travis Japan<i class="fa fa-caret-right pull-right"></i>
</a>      </div>
      <div class="col-sm-12 mb-2">
        <a class="btn btn-primary btn-block bg-warning" style="border-radius: 4px; padding-top:12px; padding-bottom: 12px; font-size:1.1rem;" href="/events/artist/40">
          SixTONES<i class="fa fa-caret-right pull-right"></i>
</a>      </div>
      <div class="col-sm-12 mb-2">
        <a class="btn btn-primary btn-block bg-warning" style="border-radius: 4px; padding-top:12px; padding-bottom: 12px; font-size:1.1rem;" href="/events/artist/16">
          なにわ男子<i class="fa fa-caret-right pull-right"></i>
</a>      </div>
      <div class="col-sm-12 mb-2">
        <a class="btn btn-primary btn-block bg-warning" style="border-radius: 4px; padding-top:12px; padding-bottom: 12px; font-size:1.1rem;" href="/events/artist/41">
          King &amp; Prince<i class="fa fa-caret-right pull-right"></i>
</a>      </div>
      <div class="col-sm-12 mb-2">
        <a class="btn btn-primary btn-block bg-warning" style="border-radius: 4px; padding-top:12px; padding-bottom: 12px; font-size:1.1rem;" href="/events/artist/42">
          中島健人<i class="fa fa-caret-right pull-right"></i>
</a>      </div>
    </div>
  </div>
</div>
```

- 上のような構造の HTML を発見し、<a>を上から走査していく。
  - 全て走査し終わり、購入可能なチケットが見つからなかった場合、処理を終了する。
- `/events/artist/<artist-id>` に遷移する。

```
<div class="col-lg-8 offset-lg-2">
  <h1>中島健人</h1>
  <p style="margin-bottom:15px">リセール対象公演</p>
  <div class="card card-top-ticketlist" style="margin-bottom:40px">
      <a class="d-block" href="/events/artist/42/131">
        <div class="card-body py-2">
          <div class="card-body-inline mt-1 small">
            <h3 class="mb-0 text-body">THIS IS KENTY -IDOL ver2.0-</h3>
          </div>
        </div>
</a>  </div>
</div>
```

- 上のような構造の HTML を発見し、 `class="d-block"` な<a>をを上から走査していく。
  - 全て走査し終わり、購入可能なチケットが見つからなかった場合、前のページに戻り次のアーティストのチケットをチェックする。
- `/events/artist/<artist-id>/<event-id>` に遷移する。

```
<div class="list-group list-group-flush">
      <div class="perform-list list-group-item py-3 ">
        <div class="lead">2026/01/23(金) 18:00</div>
        <p class="mb-0">[東京] 有明アリーナ</p>
        <form class="ticket-form" data-my-domain="my.relief-ticket.jp" action="https://my.relief-ticket.jp/checkout/attention/2600-0001-3189-0103" accept-charset="UTF-8" method="get">
          <div class="mt-2 d-flex justify-content-between align-items-center">
            <div class="d-flex justify-content-between align-items-center">
              <div class="mr-3 lead">¥9,800</div>
              <div>
                <select name="h" class="form-control ticket-select" required="">
                  <option value="">枚数</option>
                  <option value="87FiHTdavH0wwWZbsIXzFw" data-ticket-no="2600-0001-3189-0103">2枚</option>
                </select>
              </div>
            </div>
          </div>
          <div class="text-right mt-2">
            <button name="commit" type="submit" value="commit" class="btn btn-warning text-white rounded">購入手続きへ</button>
          </div>
</form>      </div>
      <div class="perform-list list-group-item py-3 text-muted">
        <div class="lead">2026/01/24(土) 13:00</div>
        <p class="mb-0">[東京] 有明アリーナ</p>
      </div>
      <div class="perform-list list-group-item py-3 ">
        <div class="lead">2026/01/24(土) 18:00</div>
        <p class="mb-0">[東京] 有明アリーナ</p>
        <form class="ticket-form" data-my-domain="my.relief-ticket.jp" action="https://my.relief-ticket.jp/checkout/attention/2600-0001-3193-0198" accept-charset="UTF-8" method="get">
          <div class="mt-2 d-flex justify-content-between align-items-center">
            <div class="d-flex justify-content-between align-items-center">
              <div class="mr-3 lead">¥9,800</div>
              <div>
                <select name="h" class="form-control ticket-select" required="">
                  <option value="">枚数</option>
                  <option value="4d6kvhfqLyfBafdJIsgXAA" data-ticket-no="2600-0001-3193-0198">2枚</option>
                </select>
              </div>
            </div>
          </div>
          <div class="text-right mt-2">
            <button name="commit" type="submit" value="commit" class="btn btn-warning text-white rounded">購入手続きへ</button>
          </div>
</form>      </div>
      <div class="perform-list list-group-item py-3 text-muted">
        <div class="lead">2026/01/25(日) 14:00</div>
        <p class="mb-0">[東京] 有明アリーナ</p>
      </div>
    </div>
```

- 上のような構造の HTML を発見し、 <select> から選択できる最低の枚数を選択し、「購入手続きへ」ボタンをクリックする。
  - 選択可能な公演が存在しない( enabled な <select> が存在しない )場合、もしくは全ての公演をチェックし終わって、購入可能なチケットが見つからない場合、前のページに戻り、次のイベントをチェックする。
  - 次のページに進むことができた場合、操作をストップし、通知を送る。（TODO として実装は後ほど）
- 同じ URL が再描画され、以下のようなエラーメッセージが表示された場合、購入不可能なため、次の公演をチェックする。

```
<div id="flashAlert" class="flash alert alert-dismissable alert-danger" title="クリックすると閉じます" style="cursor: pointer;">
    <button type="button" class="close" aria-hidden="true">×</button>
    <p class="message">現在お選びいただいたチケットは、他のお客様が購入手続き中のため、ご購入いただけません。</p>
  </div>
```

### 補足要件

- 全ての公演から購入可能なチケットを発見する処理をまずは実装してください。
- 将来的に、確保するチケットの種類を限定するために以下の情報を実行時引数などで指定できるようにしたいので、それを前提に設計を行なってください。
  - アーティスト名の指定
  - イベント名の指定
  - 公演日時の指定