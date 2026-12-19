import tkinter as tk
from tkinter import ttk, messagebox
from ErrorHandler import error_handler
from Functions import set_theme
from Constants import icon_path
import os, sys

sys.excepthook = error_handler

def set_uuid(parent, language_data=None, uuid="", theme="light", theme_configuration=None):
    new_uuid = ""

    window = tk.Toplevel(parent)
    window.title(language_data.get("UUID.Title"))
    window.resizable(False, False)
    window.transient(parent)
    window.focus_force()

    if os.path.exists(icon_path):
        window.iconbitmap(icon_path)

    style = ttk.Style()
    style.theme_use("default")

    set_theme(window=window, theme=theme, style=style, theme_configuration=theme_configuration)

    ttk.Label(window, text=language_data.get("UUID.Title"), font=("Segoe UI", 12, "bold")).pack(padx=20, pady=20)

    main_frame = ttk.Frame(window, borderwidth=1, relief="raised", padding=10)
    main_frame.pack(padx=20, pady=(0, 20))

    ttk.Label(main_frame, text=language_data.get("UUID.Content"), wraplength=350, justify="center").pack(pady=(0, 10))

    uuid_entry = ttk.Entry(main_frame)
    uuid_entry.pack(fill="x")
    uuid_entry.insert(0, uuid)

    def on_exit():
        nonlocal new_uuid
        new_uuid = uuid_entry.get()
        splited = new_uuid.split("-")

        if len(splited) != 5:
            messagebox.showerror(language_data.get("Messagebox.Title.Error"), language_data.get("Messagebox.Content.InvalidUUID"))
            return
        else:
            if len(splited[0]) != 8 or len(splited[1]) != 4 or len(splited[2]) != 4 or len(splited[3]) != 4 or len(splited[4]) != 12:
                messagebox.showerror(language_data.get("Messagebox.Title.Error"), language_data.get("Messagebox.Content.InvalidUUID"))
                return

        window.destroy()

    window.protocol("WM_DELETE_WINDOW", on_exit)

    window.grab_set()
    parent.wait_window(window)
    return new_uuid