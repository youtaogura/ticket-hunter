import tkinter as tk
from tkinter import ttk


class SettingsDialog:
    def __init__(self, parent: tk.Tk, config: dict):
        self.result = None
        self.config = config.copy()

        self.dialog = tk.Toplevel(parent)
        self.dialog.title("設定")
        self.dialog.geometry("450x250")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()

        self._create_widgets()
        self._load_values()

        # ウィンドウを中央に配置
        self.dialog.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - self.dialog.winfo_width()) // 2
        y = parent.winfo_y() + (parent.winfo_height() - self.dialog.winfo_height()) // 2
        self.dialog.geometry(f"+{x}+{y}")

    def _create_widgets(self):
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # LINE設定フレーム
        line_frame = ttk.LabelFrame(main_frame, text="LINE通知設定", padding="10")
        line_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(line_frame, text="Channel Access Token").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.token_var = tk.StringVar()
        self.token_entry = ttk.Entry(line_frame, textvariable=self.token_var, width=40, show="*")
        self.token_entry.grid(row=0, column=1, sticky=tk.EW, pady=5, padx=(10, 0))

        ttk.Label(line_frame, text="User ID").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.user_id_var = tk.StringVar()
        self.user_id_entry = ttk.Entry(line_frame, textvariable=self.user_id_var, width=40)
        self.user_id_entry.grid(row=1, column=1, sticky=tk.EW, pady=5, padx=(10, 0))

        line_frame.columnconfigure(1, weight=1)

        # デフォルト設定フレーム
        default_frame = ttk.LabelFrame(main_frame, text="デフォルト値", padding="10")
        default_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(default_frame, text="プロファイル").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.profile_var = tk.StringVar()
        self.profile_combo = ttk.Combobox(
            default_frame, textvariable=self.profile_var, width=15, values=["default", "p1", "p2", "p3"]
        )
        self.profile_combo.grid(row=0, column=1, sticky=tk.W, pady=5, padx=(10, 0))

        ttk.Label(default_frame, text="チケット枚数").grid(row=0, column=2, sticky=tk.W, pady=5, padx=(20, 0))
        self.quantity_var = tk.IntVar()
        self.quantity_spin = ttk.Spinbox(default_frame, textvariable=self.quantity_var, from_=1, to=10, width=5)
        self.quantity_spin.grid(row=0, column=3, sticky=tk.W, pady=5, padx=(10, 0))

        ttk.Label(default_frame, text="待機時間 (秒)").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.wait_var = tk.DoubleVar()
        self.wait_spin = ttk.Spinbox(default_frame, textvariable=self.wait_var, from_=0, to=10, increment=0.5, width=5)
        self.wait_spin.grid(row=1, column=1, sticky=tk.W, pady=5, padx=(10, 0))

        # ボタンフレーム
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)

        ttk.Button(button_frame, text="保存", command=self._on_save).pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(button_frame, text="キャンセル", command=self._on_cancel).pack(side=tk.RIGHT)

    def _load_values(self):
        """設定値を読み込む"""
        self.token_var.set(self.config.get("line_channel_access_token", ""))
        self.user_id_var.set(self.config.get("line_user_id", ""))
        self.profile_var.set(self.config.get("default_profile", "default"))
        self.quantity_var.set(self.config.get("default_quantity", 1))
        self.wait_var.set(self.config.get("default_wait", 0.0))

    def _on_save(self):
        """保存ボタン押下時"""
        self.config["line_channel_access_token"] = self.token_var.get().strip()
        self.config["line_user_id"] = self.user_id_var.get().strip()
        self.config["default_profile"] = self.profile_var.get()
        self.config["default_quantity"] = self.quantity_var.get()
        self.config["default_wait"] = self.wait_var.get()
        self.result = self.config
        self.dialog.destroy()

    def _on_cancel(self):
        """キャンセルボタン押下時"""
        self.dialog.destroy()
