import os, sys, requests, threading, webbrowser
import tkinter as tk
from tkinter import ttk
from Functions import set_theme
from ErrorHandler import error_handler
from Constants import icon_path, version

sys.excepthook = error_handler

class UpdateCheckerFrame():
    def __init__(self, parent=None, language_data=None, theme="light", theme_configuration=None):
        self.parent = parent
        self.language_data = language_data
        self.theme = theme
        self.theme_configuration = theme_configuration
        self.tag_name = None
        self.body = None
        self.html_url = None

        self.style = ttk.Style()
        self.style.theme_use("default")

        self.main_frame = ttk.Frame(self.parent, borderwidth=1, relief="raised", padding=10)

        self.label = ttk.Label(self.main_frame, text="", wraplength=250, justify="center", anchor="center")
        self.label.pack(fill="x")

        self.body_text = tk.Text(self.main_frame, font=("Consolas", 9), height=5, state="disabled", width=40, wrap="none")

        self.open_page_button = ttk.Button(self.main_frame, text=self.language_data.get("UpdateChecker.OpenPage"), command=lambda: webbrowser.open(self.html_url))

        set_theme(theme=self.theme, style=self.style, theme_configuration=self.theme_configuration, textfield=self.body_text)

    def check_updates(self):
        try:
            self.main_frame.grid(row=3, sticky="ew", padx=20, pady=(0, 20))
            self.label.config(text=self.language_data.get("UpdateChecker.Checking"))
            self.body_text.grid_forget()
            self.open_page_button.grid_forget()

            api_url = "https://api.github.com/repos/Usbugraus/BukiLauncher/releases"
            response = requests.get(api_url, timeout=10)
            if response.status_code == 200:
                version_data = response.json()
                if version_data[0]["tag_name"] != version:
                    self.tag_name = version_data[0]["tag_name"]
                    self.body = version_data[0]["body"]
                    self.html_url = version_data[0]["html_url"]

                    if self.tag_name is not None and self.body is not None and self.html_url is not None:
                        self.label.config(text=f"{self.language_data.get("UpdateChecker.Available")}{self.tag_name}")
                        self.body_text.pack(fill="x", pady=10)
                        self.body_text.config(state="normal")
                        self.body_text.delete("1.0", "end")
                        self.body_text.insert("1.0", self.body)
                        self.body_text.config(state="disabled")
                        self.open_page_button.pack(fill="x")
                    else:
                        self.label.config(text=self.language_data.get("UpdateChecker.CheckError"))
                        self.main_frame.after(5000, lambda: self.main_frame.grid_forget())
                        return None
                else:
                    self.main_frame.grid_forget()
                    return None
        except:
            self.label.config(text=self.language_data.get("UpdateChecker.CheckError"))
            self.main_frame.after(5000, lambda: self.main_frame.grid_forget())
            return None

    def configure(self, language_data=None, theme="light"):
        self.language_data = language_data
        self.theme = theme
        self.body_text.pack_forget()
        self.open_page_button.pack_forget()
        self.open_page_button.config(text=self.language_data.get("UpdateChecker.OpenPage"))
        set_theme(theme=self.theme, style=self.style, theme_configuration=self.theme_configuration, textfield=self.body_text)

        if self.tag_name is not None and self.body is not None and self.html_url is not None:
            self.label.config(text=f"{self.language_data.get("UpdateChecker.Available")}{self.tag_name}")
            self.body_text.pack(fill="x", pady=10)
            self.body_text.config(state="normal")
            self.body_text.delete("1.0", "end")
            self.body_text.insert("1.0", self.body)
            self.body_text.config(state="disabled")
            self.open_page_button.pack(fill="x")
        else:
            self.label.config(text=self.language_data.get("UpdateChecker.CheckError"))