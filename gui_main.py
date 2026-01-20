#!/usr/bin/env python3
import tkinter as tk

from gui.app import TicketHunterApp


def main():
    root = tk.Tk()
    app = TicketHunterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
