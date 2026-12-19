import minecraft_launcher_lib
import socket, subprocess, os, json, sys

from CrashReport import crash_report
from Constants import default_configuration_file, language_configuration_file, theme_configuration_file, configuration_file
from tkinter import messagebox

def is_connected(host="1.1.1.1", port=53, timeout=2.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except:
        return False

def get_minecraft_versions(mod_loader="vanilla", snapshots=False, version="", minecraft_directory="", connection=False):
    minecraft_versions = []
    mod_loader_versions = []
    status = None

    if connection:
        try:
            if mod_loader == "vanilla":
                for v in minecraft_launcher_lib.utils.get_version_list():
                    if v["type"] == "release":
                        minecraft_versions.append(v["id"])
                    elif snapshots and v["type"] in ("snapshot", "old_beta", "old_alpha"):
                        minecraft_versions.append(v["id"])

            else:
                loader = minecraft_launcher_lib.mod_loader.get_mod_loader(mod_loader)
                for v in loader.get_minecraft_versions(stable_only=not snapshots):
                    splited = v.split(".")
                    if int(splited[1]) <= int(21):
                        minecraft_versions.append(v)
                    else:
                        del splited[0]
                        minecraft_versions.append(".".join([n for n in splited]))

                if version:
                    try:
                        mod_loader_versions = loader.get_loader_versions(version if version.split(".")[0] == "1" else f"1.{version}", stable_only=False)
                    except Exception:
                        mod_loader_versions = []

        except:
            status = False
            minecraft_versions = [v["id"] for v in minecraft_launcher_lib.utils.get_installed_versions(minecraft_directory)]
    else:
        status = False
        minecraft_versions = [v["id"] for v in minecraft_launcher_lib.utils.get_installed_versions(minecraft_directory)]

    return minecraft_versions, mod_loader_versions, status

def is_version_installed(version="", mod_loader="vanilla", loader_version="", minecraft_directory=""):
    target_id = ""

    if mod_loader == "vanilla":
        target_id = version
    else:
        if mod_loader == "fabric":
            target_id = f"fabric-loader-{loader_version}-{version}"
        elif mod_loader == "quilt":
            target_id = f"quilt-loader-{loader_version}-{version}"
        elif mod_loader == "forge":
            target_id = f"{version}-forge-{loader_version}"
        elif mod_loader == "neoforge":
            target_id = f"neoforge-{loader_version}"

    if not target_id in [v["id"] for v in minecraft_launcher_lib.utils.get_installed_versions(minecraft_directory)]:
        return False

    return True

def launch_minecraft(window, username="", version="", mod_loader="vanilla", loader_version="", jvm_arguments=[], java_path="", hide_window=True, minecraft_directory="", language_data=None, theme="light", uuid=None, show_crash_report=True, theme_configuration=None):

    target_id = ""
    if mod_loader == "vanilla":
        target_id = version
    else:
        if mod_loader == "fabric":
            target_id = f"fabric-loader-{loader_version}-{version}"
        elif mod_loader == "quilt":
            target_id = f"quilt-loader-{loader_version}-{version}"
        elif mod_loader == "forge":
            target_id = f"{version}-forge-{loader_version}"
        elif mod_loader == "neoforge":
            target_id = f"neoforge-{loader_version}"

    options = {
        "username": username,
        "uuid": uuid,
        "jvmArguments": jvm_arguments,
        "launcherName": "BukiLauncher",
        "launcherVersion": "2026.5.0",
        "executablePath": java_path
    }

    command = minecraft_launcher_lib.command.get_minecraft_command(target_id, minecraft_directory, options)
    button = window.nametowidget("toolbar").nametowidget("launch_button")

    if hide_window:
        window.withdraw()

    button.config(state="disabled")
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, creationflags=subprocess.CREATE_NO_WINDOW, encoding="utf-8", errors="replace")
    stdout, stderr = process.communicate()
    button.config(state="normal")

    window.deiconify()

    if process.returncode != 0 and show_crash_report is True:
        crash_report(window, language_data=language_data, out=stdout, theme=theme, theme_configuration=theme_configuration)

def update_widgets(widgets=None, tooltips=None, tooltip_shown=True, menus=None, language_data=None, java_path=None, theme_configuration=None, mc_dir=None):
    widgets[0].config(text=language_data.get("Options.Username"))
    widgets[1].config(text=language_data.get("Options.MinecraftVersion"))
    widgets[2].config(text=language_data.get("Options.Loader"))
    widgets[3].config(text=language_data.get("Options.LoaderVersion"))

    menus.get("settings").entryconfig(0, label=language_data.get("Settings.Snapshots"))
    menus.get("settings").entryconfig(1, label=language_data.get("Settings.HideWindow"))
    menus.get("settings").entryconfig(2, label=language_data.get("Settings.Tooltips"))
    menus.get("settings").entryconfig(3, label=language_data.get("Settings.CrashReport"))
    menus.get("settings").entryconfig(4, label=f"{language_data.get("Settings.Java")}{java_path}" if java_path else language_data.get("Settings.JavaNotSelected"))
    menus.get("settings").entryconfig(5, label=f"{language_data.get("Settings.MCDir")}{mc_dir}")
    menus.get("settings").entryconfig(6, label=language_data.get("Settings.JVMArgs"))
    menus.get("settings").entryconfig(7, label=language_data.get("Settings.UUID"))
    menus.get("settings").entryconfig(8, label=language_data.get("Settings.Theme"))
    menus.get("settings").entryconfig(9, label=language_data.get("Settings.Language"))
    menus.get("settings").entryconfig(11, label=language_data.get("Settings.About"))

    values = list(theme_configuration.values())
    for thm in theme_configuration:
        thmconf = theme_configuration.get(thm)
        menus.get("themes").entryconfig(values.index(thmconf), label=language_data.get(thmconf.get("label")))

    tooltips[0].configure(text=language_data.get("Tooltip.Launch"), shown=tooltip_shown)
    tooltips[1].configure(text=language_data.get("Tooltip.OpenDirectory"), shown=tooltip_shown)
    tooltips[2].configure(text=language_data.get("Tooltip.ModManager"), shown=tooltip_shown)
    tooltips[3].configure(text=language_data.get("Tooltip.ScreenshotManager"), shown=tooltip_shown)
    tooltips[4].configure(text=language_data.get("Tooltip.Settings"), shown=tooltip_shown)

def open_minecraft_directory(minecraft_directory=""):
    if not os.path.exists(minecraft_directory):
        os.mkdir(minecraft_directory)

    os.startfile(minecraft_directory)

def set_theme(theme="light", window=None, style=None, textfield=None, menus=None, java_selected=False, theme_configuration=None):
    theme_file = theme_configuration.get(theme).get("file")

    with open(os.path.join("Resources", "Themes", theme_file), "r") as f:
        theme_data = json.load(f)

    window_data = theme_data.get("window")
    frame_data = theme_data.get("frame")
    labelframe_data = theme_data.get("labelframe")
    label_data = theme_data.get("label")
    button_data = theme_data.get("button")
    toolbarbutton_data = theme_data.get("toolbarbutton")
    entry_data = theme_data.get("entry")
    combobox_data = theme_data.get("combobox")
    progressbar_data = theme_data.get("progressbar")
    textfield_data = theme_data.get("textfield")
    menu_data = theme_data.get("menu")
    scrollbar_data = theme_data.get("scrollbar")
    tree_data = theme_data.get("tree")

    style.theme_use("default")

    if window:
        window.configure(
            bg=window_data.get("background")
        )

    style.configure(
        "TFrame",
        background=frame_data.get("background"),
        borderwidth = frame_data.get("borderwidth"),
        relief = frame_data.get("relief")
    )

    style.configure(
        "TLabelframe",
        background=labelframe_data.get("frame").get("background"),
        borderwidth=labelframe_data.get("frame").get("borderwidth"),
        relief=labelframe_data.get("frame").get("relief")
    )
    style.configure(
        "TLabelframe.Label",
        background=labelframe_data.get("label").get("background"),
        foreground=labelframe_data.get("label").get("foreground"),
    )

    style.configure(
        "TEntry",
        focuswidth=entry_data.get("focuswidth"),
        focuscolor=entry_data.get("focuscolor"),
        selectbackground=entry_data.get("selectionbackground"),
        selectforeground=entry_data.get("selectionforeground"),
        foreground=entry_data.get("foreground"),
        fieldbackground=entry_data.get("background"),
        relief=entry_data.get("relief"),
        borderwidth=entry_data.get("borderwidth")
    )
    style.map(
        "TEntry",
        fieldbackground=[
            ("readonly", entry_data.get("disabledbackground")),
            ("disabled", entry_data.get("disabledbackground"))
        ],
        foreground = [
            ("readonly", entry_data.get("foreground")),
            ("disabled", entry_data.get("disabledforeground"))
        ]
    )

    style.configure(
        "TCombobox",
        focuswidth=combobox_data.get("focuswidth"),
        focuscolor=combobox_data.get("focuscolor"),
        selectbackground=combobox_data.get("selectionbackground"),
        selectforeground=combobox_data.get("selectionforeground"),
        foreground=combobox_data.get("foreground"),
        fieldbackground=combobox_data.get("background"),
        relief=combobox_data.get("relief"),
        borderwidth=combobox_data.get("borderwidth"),
        arrowcolor=combobox_data.get("arrowcolor"),
        arrowsize=combobox_data.get("arrowsize")
    )
    style.map(
        "TCombobox",
        fieldbackground=[
            ("readonly", combobox_data.get("background")),
            ("disabled", combobox_data.get("disabledbackground"))
        ],
        foreground=[
            ("readonly", combobox_data.get("foreground")),
            ("disabled", combobox_data.get("disabledforeground"))
        ],
        background=[
            ("active", combobox_data.get("arrowbackground")),
            ("!active", combobox_data.get("arrowbackground")),
        ]
    )

    style.configure(
        "TLabel",
        background=label_data.get("background"),
        foreground=label_data.get("foreground"),
        relief=label_data.get("relief"),
        borderwidth=label_data.get("borderwidth"),
    )

    style.configure(
        "TButton",
        background=button_data.get("background"),
        foreground=button_data.get("foreground"),
    )
    style.map(
        "TButton",
        background=[
          ("pressed", button_data.get("pressedbackground")),
          ("active", button_data.get("background")),
          ("!active", button_data.get("background"))
        ],
        foreground=[
            ("pressed", button_data.get("pressedforeground")),
            ("active", button_data.get("foreground")),
            ("!active", button_data.get("foreground"))
        ]
    )
    style.configure(
        "ToolbarButton.TButton",
        background=toolbarbutton_data.get("normal").get("background"),
        foreground=toolbarbutton_data.get("normal").get("foreground"),
        relief=toolbarbutton_data.get("normal").get("relief"),
        width=5,
        padding=(0, 5),
        font=("Segoe Fluent Icons", 9)
    )
    style.map(
        "ToolbarButton.TButton",
        background=[
            ("pressed", toolbarbutton_data.get("normal").get("pressedbackground")),
            ("active", toolbarbutton_data.get("normal").get("background"))
        ],
        foreground=[
            ("disabled", toolbarbutton_data.get("normal").get("disabledforeground")),
            ("pressed", toolbarbutton_data.get("normal").get("pressedforeground"))
        ]
    )
    style.configure(
        "MarkedToolbarButton.TButton",
        background=toolbarbutton_data.get("marked").get("background"),
        foreground=toolbarbutton_data.get("marked").get("foreground"),
        relief=toolbarbutton_data.get("marked").get("relief"),
        width=5,
        padding=(0, 5),
        font=("Segoe Fluent Icons", 9)
    )
    style.map(
        "MarkedToolbarButton.TButton",
        background=[
            ("pressed", toolbarbutton_data.get("marked").get("pressedbackground")),
            ("active", toolbarbutton_data.get("marked").get("background"))
        ],
        foreground=[
            ("pressed", toolbarbutton_data.get("marked").get("pressedforeground")),
            ("active", toolbarbutton_data.get("marked").get("foreground")),
            ("disabled", toolbarbutton_data.get("marked").get("disabledforeground"))
        ]
    )
    style.configure(
        "DangerousToolbarButton.TButton",
        background=toolbarbutton_data.get("dangerous").get("background"),
        foreground=toolbarbutton_data.get("dangerous").get("foreground"),
        relief=toolbarbutton_data.get("dangerous").get("relief"),
        width=5,
        padding=(0, 5),
        font=("Segoe Fluent Icons", 9)
    )
    style.map(
        "DangerousToolbarButton.TButton",
        background=[
            ("pressed", toolbarbutton_data.get("dangerous").get("pressedbackground")),
            ("active", toolbarbutton_data.get("dangerous").get("background"))
        ],
        foreground=[
            ("pressed", toolbarbutton_data.get("dangerous").get("pressedforeground")),
            ("active", toolbarbutton_data.get("dangerous").get("foreground")),
            ("disabled", toolbarbutton_data.get("dangerous").get("disabledforeground"))
        ]
    )

    style.configure(
        "TProgressbar",
        background=progressbar_data.get("background"),
        troughcolor=progressbar_data.get("progresscolor"),
        borderwidth=progressbar_data.get("borderwidth"),
    )

    style.configure(
        "TScrollbar",
        background=scrollbar_data.get("background"),
        troughcolor=scrollbar_data.get("troughcolor"),
        arrowsize=scrollbar_data.get("arrowsize"),
        arrowcolor=scrollbar_data.get("arrowcolor"),
        borderwidth=scrollbar_data.get("borderwidth")
    )
    style.map(
        "TScrollbar",
        background=[
            ("active", scrollbar_data.get("background")),
            ("!active", scrollbar_data.get("background"))
        ],
        relief=[
            ("pressed", "sunken")
        ]
    )

    style.configure(
        "Treeview",
        background=tree_data.get("background"),
        foreground=tree_data.get("foreground"),
        borderwidth=tree_data.get("borderwidth"),
        focuscolor=tree_data.get("focuscolor"),
        focuswidth=tree_data.get("focuswidth"),
        fieldbackground=tree_data.get("background"),
    )
    style.map(
        "Treeview",
        background=[
            ("selected", tree_data.get("selectionbackground")),
        ],
        foreground = [
            ("selected", tree_data.get("selectionforeground")),
        ]
    )
    style.map(
        "Treeview.Heading",
        background=[
            ("active", tree_data.get("titlebackground")),
            ("!active", tree_data.get("titlebackground"))
        ],
        foreground=[
            ("active", tree_data.get("titleforeground")),
            ("!active", tree_data.get("titleforeground"))
        ]
    )

    if menus is not None:
        menus.get("settings").config(bg=menu_data.get("background"), fg=menu_data.get("foreground"))
        menus.get("settings").entryconfig(4, foreground=menu_data.get("javaselected") if java_selected else menu_data.get("javanotselected"))
        menus.get("themes").config(bg=menu_data.get("background"), fg=menu_data.get("foreground"))
        menus.get("languages").config(bg=menu_data.get("background"), fg=menu_data.get("foreground"))

        for menu in menus.keys():
            for index in range(menus.get(menu).index("end") + 1):
                if not menus.get(menu).type(index) == "separator":
                    menus.get(menu).entryconfig(index, activebackground=menu_data.get("selectionbackground"), activeforeground=menu_data.get("selectionforeground"))

    if textfield is not None:
        textfield.config(bg=textfield_data.get("background"), fg=textfield_data.get("foreground"), bd=textfield_data.get("borderwidth"), relief=textfield_data.get("relief"))

def read_resources():
    if os.path.exists("Resources"):
        if os.path.exists(default_configuration_file):
            with open(default_configuration_file, "r", encoding="utf-8") as f:
                default_configuration = json.load(f)
        else:
            messagebox.showerror("Error", "The default configuration file not found.")
            sys.exit()

        if os.path.exists(language_configuration_file):
            with open(language_configuration_file, "r", encoding="utf-8") as f:
                language_configuration = json.load(f)
        else:
            messagebox.showerror("Error", "The language configuration file not found.")
            sys.exit()

        if os.path.exists(theme_configuration_file):
            with open(theme_configuration_file, "r", encoding="utf-8") as f:
                theme_configuration = json.load(f)
        else:
            messagebox.showerror("Error", "The theme configuration file not found.")
            sys.exit()

        if os.path.exists(configuration_file):
            try:
                with open(configuration_file, "r", encoding="utf-8") as f:
                    configuration = json.load(f)

                for key, value in default_configuration.items():
                    configuration.setdefault(key, value)

            except json.JSONDecodeError:
                messagebox.showwarning("Warning", "The configuration file is corrupt. The settings have been reset.")
                configuration = default_configuration.copy()
        else:
            messagebox.showwarning("Warning", "The configuration file not found. The settings have been reset.")
            configuration = default_configuration.copy()

        try:
            language_file = os.path.join("Resources", "Languages", f"{configuration.get("language")}.json")

            with open(language_file, "r", encoding="utf-8") as f:
                language_data = json.load(f)
        except FileNotFoundError:
            messagebox.showerror("Error", "The language data not found.")
            sys.exit()
        except json.JSONDecodeError as e:
            messagebox.showerror("Error", "The language data is corrupt.")
            sys.exit()

        return language_configuration, theme_configuration, configuration, language_data

    else:
        messagebox.showerror("Error", "The resources directory not found.")
        sys.exit()