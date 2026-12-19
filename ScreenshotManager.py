import os, sys, shutil
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from Functions import set_theme
from ErrorHandler import error_handler
from Constants import icon_path
from Tooltips import Tooltip
from PIL import Image, ImageTk
from datetime import datetime

sys.excepthook = error_handler

def screenshot_manager(parent, language_data=None, tooltips=True, theme="light", minecraft_directory="", theme_configuration=None):
    selected_screenshot = None
    split_selection = None
    screenshots = []
    in_rename = False

    window = tk.Toplevel(parent)
    window.title(language_data.get("ScreenshotManager.Title"))
    window.resizable(False, False)
    window.transient(parent)
    window.focus_force()
    window.grab_set()

    if os.path.exists(icon_path):
        window.iconbitmap(icon_path)

    style = ttk.Style()
    style.theme_use("default")

    set_theme(window=window, theme=theme, style=style, theme_configuration=theme_configuration)

    ttk.Label(window, text=language_data.get("ScreenshotManager.Title"), font=("Segoe UI", 12, "bold")).pack(padx=20, pady=(20, 0))

    main_frame = ttk.Frame(window, borderwidth=1, relief="raised", padding=10)
    main_frame.pack(padx=20, pady=20)

    screenshots_frame = ttk.Frame(main_frame, borderwidth=1, relief="raised", padding=10)
    screenshots_frame.pack(side="left", fill="x", padx=(0, 10))

    screenshots_tree = ttk.Treeview(screenshots_frame, columns=("screenshot", "date"), show="headings", height="15")
    screenshots_tree.pack(side="left")
    screenshots_tree.heading("screenshot", text=language_data.get("ScreenshotManager.ScreenshotsTree.Screenshot"))
    screenshots_tree.heading("date", text=language_data.get("ScreenshotManager.ScreenshotsTree.Date"))
    screenshots_tree.column("screenshot", width=200, minwidth=200)
    screenshots_tree.column("date", width=100, minwidth=100)

    scrollbar = ttk.Scrollbar(screenshots_frame, orient="vertical", command=screenshots_tree.yview)
    scrollbar.pack(side="right", fill="both")

    screenshots_tree.configure(yscrollcommand=scrollbar.set)

    details_frame = ttk.Frame(main_frame, borderwidth=1, relief="raised", padding=10, width=406)
    details_frame.pack(side="right", fill="y")
    details_frame.pack_propagate(False)

    screenshot_image = ttk.Label(details_frame, borderwidth=1, relief="raised")

    name_entry = ttk.Entry(details_frame, state="disabled")

    def get_screenshots(event=None):
        nonlocal screenshots

        screenshots.clear()
        screenshot_image.pack_forget()
        name_entry.pack_forget()
        screenshot_toolbar.pack_forget()

        for f in os.listdir(os.path.join(minecraft_directory, "screenshots")):
            if os.path.isfile(os.path.join(minecraft_directory, "screenshots", f)):
                screenshots.append(f)

        screenshots_tree.selection_remove(screenshots_tree.selection())
        screenshots_tree.delete(*screenshots_tree.get_children())

        for s in screenshots:
            screenshots_tree.insert("", tk.END, iid=s, values=(os.path.splitext(s)[0], datetime.fromtimestamp(os.path.getctime(os.path.join(minecraft_directory, "screenshots", s))).strftime("%Y/%m/%d")))

    def update_details(event=None):
        nonlocal selected_screenshot, in_rename, split_selection

        if not details_frame.winfo_exists():
            return

        selection = screenshots_tree.selection()

        if selection:
            selected_screenshot = selection[0]
            split_selection = os.path.splitext(selection[0])[0]
        else:
            selected_screenshot = ".png"
            split_selection = ""
            screenshot_image.pack_forget()
            name_entry.pack_forget()
            screenshot_toolbar.pack_forget()
            return

        in_rename = False
        screenshot_image.pack()
        name_entry.pack(fill="x", pady=10)
        name_entry.config(state="normal")
        name_entry.delete(0, "end")
        name_entry.insert(0, split_selection)
        name_entry.config(state="disabled")
        screenshot_toolbar.pack(anchor="w")

        try:
            image = ImageTk.PhotoImage(image=Image.open(os.path.join(minecraft_directory, "screenshots", selected_screenshot)).resize((384, 240)))
            screenshot_image.config(image=image)
            screenshot_image.image = image
        except:
            return

    def rename_screenshot(event=None):
        nonlocal in_rename

        in_rename = True
        name_entry.config(state="normal")
        rename_button.config(state="disabled")

    def exit_rename_screenshot(event=None):
        try:
            os.rename(os.path.join(minecraft_directory, "screenshots", selected_screenshot), os.path.join(minecraft_directory, "screenshots", f"{name_entry.get()}.png"))
            name_entry.config(state="disabled")
            rename_button.config(state="normal")
            get_screenshots()
        except FileExistsError:
            messagebox.showerror(language_data.get("Messagebox.Title.Error"), language_data.get("Messagebox.Content.ScreenshotAlreadyExists"))
        except FileNotFoundError:
            messagebox.showerror(language_data.get("Messagebox.Title.Error"), language_data.get("Messagebox.Content.ScreenshotAccessDenied"))
        except PermissionError:
            messagebox.showerror(language_data.get("Messagebox.Title.Error"), language_data.get("Messagebox.Content.ScreenshotAccessDenied"))
        except:
            pass

    def delete_screenshot(event=None):
        try:
            os.remove(os.path.join(minecraft_directory, "screenshots", selected_screenshot))
            get_screenshots()
        except FileNotFoundError:
            messagebox.showerror(language_data.get("Messagebox.Title.Error"), language_data.get("Messagebox.Content.ScreenshotAccessDenied"))
        except PermissionError:
            messagebox.showerror(language_data.get("Messagebox.Title.Error"), language_data.get("Messagebox.Content.ScreenshotAccessDenied"))
        except:
            pass

    def export_screenshot(event=None):
        try:
            path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[(language_data.get("ScreenshotManager.Export.PNGImage"), "*.png")], title=language_data.get("ScreenshotManager.Export.Title"))
            shutil.copy(os.path.join(minecraft_directory, "screenshots", selected_screenshot), path)
        except:
            pass

    screenshot_toolbar = ttk.Frame(details_frame)

    rename_button = ttk.Button(screenshot_toolbar, text="\ue104", style="ToolbarButton.TButton", command=rename_screenshot)
    rename_button.grid(row=0, column=0)
    rename_tooltip = Tooltip(rename_button, text=language_data.get("Tooltip.ScreenshotManager.Rename"), shown=tooltips)

    export_button = ttk.Button(screenshot_toolbar, text="\ue93a", style="ToolbarButton.TButton", command=export_screenshot)
    export_button.grid(row=0, column=1)
    export_tooltip = Tooltip(export_button, text=language_data.get("Tooltip.ScreenshotManager.Export"), shown=tooltips)

    delete_button = ttk.Button(screenshot_toolbar, text="\ue107", style="DangerousToolbarButton.TButton", command=delete_screenshot)
    delete_button.grid(row=0, column=2)
    delete_tooltip = Tooltip(delete_button, text=language_data.get("Tooltip.ScreenshotManager.Delete"), shown=tooltips)

    name_entry.bind("<Return>", exit_rename_screenshot)
    screenshots_tree.bind("<<TreeviewSelect>>", update_details)

    get_screenshots()