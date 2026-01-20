import threading
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox

from gui.config import load_config, save_config, get_browser_data_dir
from gui.settings import SettingsDialog


class TicketHunterApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Ticket Hunter")
        self.root.geometry("600x500")
        self.root.minsize(500, 400)

        self.config = load_config()
        self.running = False
        self.worker_thread = None
        self._dialog_event = threading.Event()
        self._dialog_result = None

        self._create_widgets()
        self._load_defaults()

    def _create_widgets(self):
        # メインフレーム
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # フォームフレーム
        form_frame = ttk.LabelFrame(main_frame, text="チケット検索設定", padding="10")
        form_frame.pack(fill=tk.X, pady=(0, 10))

        # URL (必須)
        ttk.Label(form_frame, text="イベントURL *").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.url_var = tk.StringVar()
        self.url_entry = ttk.Entry(form_frame, textvariable=self.url_var, width=50)
        self.url_entry.grid(row=0, column=1, columnspan=2, sticky=tk.EW, pady=2)
        ttk.Label(form_frame, text="例: /events/artist/40/127", foreground="gray").grid(
            row=1, column=1, columnspan=2, sticky=tk.W
        )

        # 公演日
        ttk.Label(form_frame, text="公演日").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.date_var = tk.StringVar()
        self.date_entry = ttk.Entry(form_frame, textvariable=self.date_var, width=20)
        self.date_entry.grid(row=2, column=1, sticky=tk.W, pady=2)
        ttk.Label(form_frame, text="例: 2026/01/23", foreground="gray").grid(
            row=2, column=2, sticky=tk.W, padx=(10, 0)
        )

        # 公演時間
        ttk.Label(form_frame, text="公演時間").grid(row=3, column=0, sticky=tk.W, pady=2)
        self.time_var = tk.StringVar()
        self.time_entry = ttk.Entry(form_frame, textvariable=self.time_var, width=20)
        self.time_entry.grid(row=3, column=1, sticky=tk.W, pady=2)
        ttk.Label(form_frame, text="例: 18:00", foreground="gray").grid(
            row=3, column=2, sticky=tk.W, padx=(10, 0)
        )

        # プロファイル
        ttk.Label(form_frame, text="プロファイル").grid(row=4, column=0, sticky=tk.W, pady=2)
        self.profile_var = tk.StringVar()
        self.profile_combo = ttk.Combobox(
            form_frame, textvariable=self.profile_var, width=17, values=["default", "p1", "p2", "p3"]
        )
        self.profile_combo.grid(row=4, column=1, sticky=tk.W, pady=2)

        # チケット枚数
        ttk.Label(form_frame, text="チケット枚数").grid(row=5, column=0, sticky=tk.W, pady=2)
        self.quantity_var = tk.IntVar(value=1)
        self.quantity_spin = ttk.Spinbox(
            form_frame, textvariable=self.quantity_var, from_=1, to=10, width=5
        )
        self.quantity_spin.grid(row=5, column=1, sticky=tk.W, pady=2)

        # 待機時間
        ttk.Label(form_frame, text="待機時間 (秒)").grid(row=6, column=0, sticky=tk.W, pady=2)
        self.wait_var = tk.DoubleVar(value=0.0)
        self.wait_spin = ttk.Spinbox(
            form_frame, textvariable=self.wait_var, from_=0, to=10, increment=0.5, width=5
        )
        self.wait_spin.grid(row=6, column=1, sticky=tk.W, pady=2)

        form_frame.columnconfigure(1, weight=1)

        # ボタンフレーム
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(0, 10))

        self.start_button = ttk.Button(button_frame, text="開始", command=self._on_start)
        self.start_button.pack(side=tk.LEFT, padx=(0, 5))

        self.stop_button = ttk.Button(button_frame, text="停止", command=self._on_stop, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=(0, 5))

        self.settings_button = ttk.Button(button_frame, text="設定", command=self._on_settings)
        self.settings_button.pack(side=tk.RIGHT)

        # ログ表示
        log_frame = ttk.LabelFrame(main_frame, text="ログ", padding="5")
        log_frame.pack(fill=tk.BOTH, expand=True)

        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # クリアボタン
        clear_button = ttk.Button(log_frame, text="クリア", command=self._clear_log)
        clear_button.pack(anchor=tk.E, pady=(5, 0))

    def _load_defaults(self):
        """設定からデフォルト値を読み込む"""
        self.profile_var.set(self.config.get("default_profile", "default"))
        self.quantity_var.set(self.config.get("default_quantity", 1))
        self.wait_var.set(self.config.get("default_wait", 0.0))

    def _log(self, message: str):
        """ログを追加"""
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.configure(state=tk.DISABLED)

    def _clear_log(self):
        """ログをクリア"""
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.configure(state=tk.DISABLED)

    def _validate_inputs(self) -> bool:
        """入力値を検証"""
        url = self.url_var.get().strip()
        if not url:
            messagebox.showerror("エラー", "イベントURLは必須です")
            self.url_entry.focus()
            return False

        if not url.startswith("/"):
            messagebox.showerror("エラー", "URLは / で始まる必要があります\n例: /events/artist/40/127")
            self.url_entry.focus()
            return False

        return True

    def _on_start(self):
        """開始ボタン押下時"""
        if not self._validate_inputs():
            return

        # LINE設定の確認
        if not self.config.get("line_channel_access_token") or not self.config.get("line_user_id"):
            result = messagebox.askyesno(
                "確認",
                "LINE通知が設定されていません。\nチケット発見時に通知されませんが、続行しますか？"
            )
            if not result:
                self._on_settings()
                return

        self.running = True
        self.start_button.configure(state=tk.DISABLED)
        self.stop_button.configure(state=tk.NORMAL)
        self._set_form_state(False)

        self._log("チケット検索を開始します...")

        # ワーカースレッドで実行
        self.worker_thread = threading.Thread(target=self._run_worker, daemon=True)
        self.worker_thread.start()

    def _on_stop(self):
        """停止ボタン押下時"""
        self.running = False
        self._log("停止中...")
        self.stop_button.configure(state=tk.DISABLED)

    def _on_settings(self):
        """設定ボタン押下時"""
        dialog = SettingsDialog(self.root, self.config)
        self.root.wait_window(dialog.dialog)
        if dialog.result:
            self.config = dialog.result
            save_config(self.config)
            self._log("設定を保存しました")

    def _set_form_state(self, enabled: bool):
        """フォームの有効/無効を切り替え"""
        state = tk.NORMAL if enabled else tk.DISABLED
        self.url_entry.configure(state=state)
        self.date_entry.configure(state=state)
        self.time_entry.configure(state=state)
        self.profile_combo.configure(state=state)
        self.quantity_spin.configure(state=state)
        self.wait_spin.configure(state=state)

    def _run_worker(self):
        """ワーカースレッドで実行"""
        try:
            self._run_ticket_check()
        except Exception as e:
            self.root.after(0, lambda: self._log(f"エラー: {e}"))
        finally:
            self.root.after(0, self._on_worker_done)

    def _on_worker_done(self):
        """ワーカー終了時"""
        self.running = False
        self.start_button.configure(state=tk.NORMAL)
        self.stop_button.configure(state=tk.DISABLED)
        self._set_form_state(True)
        self._log("終了しました")

    def _show_dialog_sync(self, dialog_type: str, title: str, message: str):
        """ワーカースレッドから同期的にダイアログを表示"""
        self._dialog_event.clear()
        self._dialog_result = None

        def show():
            if dialog_type == "info":
                messagebox.showinfo(title, message)
            elif dialog_type == "warning":
                messagebox.showwarning(title, message)
            elif dialog_type == "error":
                messagebox.showerror(title, message)
            self._dialog_event.set()

        self.root.after(0, show)
        self._dialog_event.wait()

    def _run_ticket_check(self):
        """チケットチェックを実行"""
        import os
        from src.browser import TicketBrowser
        from src.filter import TicketFilter
        from src.notifier import LineNotifier
        from src.timezone import now_jst

        # 環境変数を設定（LINE通知用）
        os.environ["LINE_CHANNEL_ACCESS_TOKEN"] = self.config.get("line_channel_access_token", "")
        os.environ["LINE_USER_ID"] = self.config.get("line_user_id", "")

        url = self.url_var.get().strip()
        date = self.date_var.get().strip() or None
        time_str = self.time_var.get().strip() or None
        profile = self.profile_var.get()
        quantity = self.quantity_var.get()
        wait = self.wait_var.get()

        self.root.after(0, lambda: self._log(f"イベントURL: {url}"))
        self.root.after(0, lambda: self._log(f"チケット枚数: {quantity}"))
        self.root.after(0, lambda: self._log(f"待機時間: {wait}秒"))

        ticket_filter = TicketFilter(date=date, time=time_str)
        if not ticket_filter.is_empty():
            self.root.after(0, lambda: self._log(f"フィルター: {ticket_filter}"))

        # ブラウザデータのパスを設定
        browser_data_dir = get_browser_data_dir()
        browser = TicketBrowser(profile=profile, wait_seconds=wait, browser_data_dir=browser_data_dir)
        notifier = LineNotifier()

        try:
            self.root.after(0, lambda: self._log("ブラウザを起動しています..."))
            browser.start()
            self.root.after(0, lambda: self._log("ブラウザを起動しました"))

            # ログイン待機
            browser.goto_top()
            if not browser.is_logged_in():
                self.root.after(0, lambda: self._log("ログインしてください..."))
                self._show_dialog_sync("info", "ログイン", "ブラウザでログインしてから、OKを押してください")
                browser.goto_top()

            self.root.after(0, lambda: self._log("ログイン済みです"))

            # イベントページへ遷移
            browser.goto_event(url)
            self.root.after(0, lambda: self._log("イベントページに遷移しました"))

            check_count = 0
            while self.running:
                check_count += 1
                now_str = now_jst().strftime("%Y-%m-%d %H:%M:%S")
                self.root.after(0, lambda c=check_count, t=now_str: self._log(f"[チェック] #{c} - {t}"))

                browser.reload()

                if browser.has_page_error():
                    self.root.after(0, lambda: self._log("[エラー] ページエラーが発生しました"))
                    notifier.send(f"ページエラーが発生しました\n\nイベント: {url}")
                    break

                performances = browser.get_available_performances()

                if not performances:
                    continue

                for perf in performances:
                    if not self.running:
                        break

                    if not ticket_filter.matches_performance(perf["date"]):
                        continue

                    if browser.try_purchase(perf, quantity=quantity):
                        ticket_info = {
                            "event": url,
                            "date": perf["date"],
                            "venue": perf["venue"],
                            "price": perf["price"],
                            "url": browser.page.url,
                        }
                        self.root.after(0, lambda: self._log("購入可能なチケットを発見しました!"))
                        message = (
                            f"チケットが見つかりました!\n\n"
                            f"イベント: {ticket_info['event']}\n"
                            f"日時: {ticket_info['date']}\n"
                            f"会場: {ticket_info['venue']}\n"
                            f"価格: {ticket_info['price']}\n"
                            f"URL: {ticket_info['url']}"
                        )
                        notifier.send(message)
                        self._show_dialog_sync("info", "チケット発見!", "購入手続きを進めてください")
                        self.running = False
                        return
                    else:
                        browser.reload()
                        if browser.has_page_error():
                            self.root.after(0, lambda: self._log("[エラー] ページエラーが発生しました"))
                            notifier.send(f"ページエラーが発生しました\n\nイベント: {url}")
                            self.running = False
                            return
                        break

        finally:
            browser.close()
            self.root.after(0, lambda: self._log("ブラウザを閉じました"))
