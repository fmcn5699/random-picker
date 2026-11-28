# -*- coding: utf-8 -*-
"""
random-picker 1
按选项与概率随机抽取。单文件，仅依赖标准库（tkinter + json）。

数据契约：
  %APPDATA%/fmcn5699/cq/sj/*.json     选项配置
  %APPDATA%/fmcn5699/cq/fmcn5699.json 同开发者应用协同记录（v/t/s/m/c）

界面约定：
  · 主窗 720x460（最小 320x240，最大不限），结果窗 560x400（280x240 ~ 1200x800）
  · 全程不使用 -fullscreen，不拦截 <Configure>；主窗不设 maxsize，最大化交给 WM
  · 不使用 ttk，不做主题与阴影；文本硬编码在 LANG（设置 → 语言）
  · 文件操作：菜单栏「文件」→ 保存 / 打开… / 文件列表…
            保存弹命名窗；加载弹极简列表窗；文件列表窗管增删改
  · 抽取时主窗不最小化；关闭主窗询问是否保存（默认不保存）
"""
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tkinter as tk
import tkinter.font as tkfont
import webbrowser
from datetime import datetime
from tkinter import messagebox

APP_NAME = "random-picker"
VERSION = "1"                                   # 纯数字版本号
APP_VER = "%s-%s-Windows-x64" % (APP_NAME, VERSION)
REPO_URL = "https://github.com/fmcn5699/random-picker"
DEV_ID = "fmcn5699"
DATA_DIR = os.path.join(DEV_ID, "cq")
STORE_DIR = os.path.join(DATA_DIR, "sj")
RECORD_NAME = "fmcn5699.json"
DEFAULT_FILENAME = "请输入文本"

FONT = ("Microsoft YaHei", 9)
FONT_RESULT = ("Microsoft YaHei", 26, "bold")
GREY = "#a0a0a0"
LINK_COLOR = "#0066cc"

# ---------------------------------------------------------------- 语言包（硬编码）
LANG = {
    "zh-CN": {
        "label": "简体中文",
        "title": "random-picker",
        "m_file": "文件",
        "m_save": "保存",
        "m_open": "打开…",
        "m_list": "文件列表…",
        "m_new": "新建",
        "m_settings": "设置",
        "m_lang": "语言",
        "m_help": "帮助",
        "m_manual": "使用说明",
        "m_about": "关于",
        "file_name": "文件名：",
        "unsaved": "（未命名）",
        "col_name": "选项名称",
        "col_prob": "概率",
        "add": "＋ 添加选项",
        "remove": "－ 移除选项",
        "even": "均分概率",
        "draw": "抽取",
        "total": "总概率 {n}",
        "over": "超出 {n}，请把总和降到 100 以内",
        "exact": "正好 100",
        "blank": "（空）",
        "blank_name": "输入选项名称…",
        "res_title": "抽取结果",
        "res_close": "关闭",
        "res_again": "再抽一次",
        "no_option": "还没有可抽的选项",
        "need_name": "请先给至少一个选项填写名称",
        "only_zero": "所有选项概率都是 0，没有可抽的项",
        "lst_title_load": "打开文件",
        "lst_title_manage": "文件列表",
        "lst_open": "打开",
        "lst_close": "关闭",
        "lst_new": "新建…",
        "lst_rename": "重命名…",
        "lst_delete": "删除",
        "lst_del_n": "删除  ({n})",
        "lst_dup": "创建副本",
        "lst_copy_name": "复制文件名",
        "lst_reveal": "打开所在文件夹",
        "lst_reload": "重新加载",
        "lst_refresh": "刷新",
        "lst_select_all": "全选",
        "lst_hint": "单击选中，双击加载，右键更多操作",
        "lst_empty": "（这个文件夹里还没有 .json 文件）",
        "lst_count": "共 {n} 个文件",
        "ask_save_title": "保存修改？",
        "ask_save_text": "当前配置还没有保存，要保存吗？",
        "ask_replace": "「{name}」已存在，是否替换？",
        "ask_delete": "确定删除「{name}」？\n删除后不可恢复。",
        "ask_delete_multi": "确定删除选中的 {n} 个文件？\n删除后不可恢复。",
        "ask_reload": "丢弃当前未保存的修改，重新加载「{name}」？",
        "ask_overwrite_cur": "当前选项还没保存，要用「{name}」覆盖吗？",
        "save_tip": "文件名（留空为「{name}」）：",
        "rename_tip": "新文件名：",
        "saved": "已保存 {name}",
        "loaded": "已加载 {name}",
        "exists": "「{name}」已存在。",
        "bad_name": "文件名不能包含 \\ / : * ? \" < > |",
        "fail_save": "保存失败：{err}",
        "fail_del": "删除失败：{err}",
        "fail_ren": "重命名失败：{err}",
        "fail_read": "读不出来，它可能不是本程序保存的配置。",
        "fail_open_dir": "打不开这个文件夹：{err}",
        "help_title": "使用说明",
        "help_text":
        "1. 逐行填写选项名称和概率（0-100 的整数），概率为 0 的选项不会被抽中。\n"
        "2. 最后一行填了内容会自动补一个空行；「－ 移除选项」删掉最后一行。\n"
        "3. 总概率不超过 100 才能抽取；不足的部分会补成一个「（空）」选项，\n"
        "   也就是说有可能抽空。「均分概率」把 100 平均分给已命名的选项。\n"
        "4. 点「抽取」直接弹出结果窗：Esc 关闭，空格再抽一次。\n"
        "5. 保存 / 打开在菜单栏「文件」里，文件放在\n"
        "   %APPDATA%\\fmcn5699\\cq\\sj\\ 下，不需要自己输路径。\n"
        "6. 关闭窗口时会问要不要保存，默认不保存。",
        "about_text": "random-picker\n源码:{url}\n数据目录：{dir}",
        "about_title": "关于",
        "about_link": "源码:",
        "about_copy_title": "复制链接",
        "about_copy_ask": "是否复制仓库链接？\n{url}",
    },
    "en-US": {
        "label": "English",
        "title": "random-picker",
        "m_file": "File",
        "m_save": "Save",
        "m_open": "Open…",
        "m_list": "File list…",
        "m_new": "New",
        "m_settings": "Settings",
        "m_lang": "Language",
        "m_help": "Help",
        "m_manual": "How to use",
        "m_about": "About",
        "file_name": "File name:",
        "unsaved": "(untitled)",
        "col_name": "Option",
        "col_prob": "Chance",
        "add": "＋ Add option",
        "remove": "－ Remove option",
        "even": "Even out",
        "draw": "Draw",
        "total": "Total {n}",
        "over": "{n} over 100, bring the total down first",
        "exact": "Exactly 100",
        "blank": "(empty)",
        "blank_name": "enter option name…",
        "res_title": "Result",
        "res_close": "Close",
        "res_again": "Draw again",
        "no_option": "Nothing to draw from yet",
        "need_name": "Name at least one option first",
        "only_zero": "Every chance is 0, nothing can be drawn",
        "lst_title_load": "Open file",
        "lst_title_manage": "File list",
        "lst_open": "Open",
        "lst_close": "Close",
        "lst_new": "New…",
        "lst_rename": "Rename…",
        "lst_delete": "Delete",
        "lst_del_n": "Delete  ({n})",
        "lst_dup": "Duplicate",
        "lst_copy_name": "Copy file name",
        "lst_reveal": "Open folder",
        "lst_reload": "Reload",
        "lst_refresh": "Refresh",
        "lst_select_all": "Select all",
        "lst_hint": "Click to select, double-click to load, right-click for more",
        "lst_empty": "(no .json files in this folder yet)",
        "lst_count": "{n} file(s)",
        "ask_save_title": "Save changes?",
        "ask_save_text": "This configuration is not saved yet. Save it?",
        "ask_replace": "\"{name}\" already exists. Replace it?",
        "ask_delete": "Delete \"{name}\"?\nThis cannot be undone.",
        "ask_delete_multi": "Delete the {n} selected files?\nThis cannot be undone.",
        "ask_reload": "Discard unsaved changes and reload \"{name}\"?",
        "ask_overwrite_cur": "Current options are not saved. Overwrite them with \"{name}\"?",
        "save_tip": "File name (empty = \"{name}\"):",
        "rename_tip": "New file name:",
        "saved": "Saved {name}",
        "loaded": "Loaded {name}",
        "exists": "\"{name}\" already exists.",
        "bad_name": "A file name cannot contain \\ / : * ? \" < > |",
        "fail_save": "Save failed: {err}",
        "fail_del": "Delete failed: {err}",
        "fail_ren": "Rename failed: {err}",
        "fail_read": "Cannot read it. It may not be a config of this app.",
        "fail_open_dir": "Cannot open that folder: {err}",
        "help_title": "How to use",
        "help_text":
        "1. Fill in option name and chance (0-100 integer) row by row; a 0 chance\n"
        "   option is never drawn.\n"
        "2. A new row appears once the last one is filled; \"－ Remove option\"\n"
        "   deletes the last row.\n"
        "3. Total must be <= 100 to draw. Any shortfall becomes one \"(empty)\"\n"
        "   slot, so drawing nothing is possible. \"Even out\" splits 100 equally.\n"
        "4. Draw opens the result window: Esc closes, Space draws again.\n"
        "5. Save / Open live under the \"File\" menu. Files go to\n"
        "   %APPDATA%\\fmcn5699\\cq\\sj\\ - no path typing needed.\n"
        "6. Closing the window asks whether to save; the default is not to save.",
        "about_text": "random-picker\nSource:{url}\nData folder: {dir}",
        "about_title": "About",
        "about_link": "Source:",
        "about_copy_title": "Copy link",
        "about_copy_ask": "Copy the repository link?\n{url}",
    },
}
DEFAULT_LANG = "zh-CN"
BAD_CHARS = '\\/:*?"<>|'


def tr(key, lang, **kw):
    pack = LANG.get(lang, LANG[DEFAULT_LANG])
    text = pack.get(key)
    if text is None:
        text = LANG[DEFAULT_LANG].get(key, key)
    if "{" in text:
        filled = dict(kw)
        for ph in re.findall(r"\{(\w+)\}", text):
            filled.setdefault(ph, "")
        try:
            text = text.format(**filled)
        except (KeyError, IndexError, ValueError):
            pass
    return text


# ---------------------------------------------------------------- 路径与配置
def appdata_dir():
    return os.environ.get("APPDATA") or os.path.expanduser("~")


def data_root():
    return os.path.join(appdata_dir(), DATA_DIR)


def store_dir():
    return os.path.join(appdata_dir(), STORE_DIR)


def clean_stem(raw):
    stem = (raw or "").strip()
    stem = "".join(c for c in stem if c not in BAD_CHARS).strip().strip(".")
    return stem


def safe_filename(raw):
    stem = clean_stem(raw)
    return (stem or DEFAULT_FILENAME) + ".json"


def list_configs():
    d = store_dir()
    try:
        names = [n for n in os.listdir(d)
                 if n.lower().endswith(".json") and os.path.isfile(os.path.join(d, n))]
    except OSError:
        return []
    return sorted(names, key=lambda n: n.lower())


def touch_record(exe_path=None):
    """维护 %APPDATA%/fmcn5699/cq/fmcn5699.json（v/t/s/m/c）。损坏先备份再重建。"""
    path = os.path.join(data_root(), RECORD_NAME)
    rec = {}
    try:
        os.makedirs(data_root(), exist_ok=True)
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            if isinstance(loaded, dict):
                rec = loaded
            else:
                raise ValueError("record is not an object")
    except (OSError, ValueError, json.JSONDecodeError):
        try:
            if os.path.exists(path):
                shutil.copy2(path, path + ".bak")
        except OSError:
            pass
        rec = {}
    now = datetime.now()
    if not rec.get("t"):
        rec["t"] = now.strftime("%Y-%m-%d %H:%M:%S")
    rec["v"] = APP_VER
    rec["s"] = sys.argv[0] if sys.argv and sys.argv[0] else (exe_path or "")
    rec["m"] = "window"
    try:
        rec["c"] = int(rec.get("c", 0)) + 1
    except (TypeError, ValueError):
        rec["c"] = 1
    try:
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(rec, f, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
    except OSError:
        pass
    return rec


def to_prob(value):
    try:
        n = int(float(str(value).strip()))
    except (ValueError, AttributeError):
        return 0
    return max(0, min(100, n))


def load_config(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    items = []
    if isinstance(data, dict):
        keys = [k for k in data if k.startswith("选项") and k.endswith("的名称")]
        for k in sorted(keys, key=lambda x: (len(x), x)):
            idx = k[2:-3]
            name = str(data.get(k, "") or "")
            prob = to_prob(data.get("选项%s的概率" % idx, 0))
            items.append([name, prob])
        if not items and isinstance(data.get("items"), list):          # 兼容 alternate 格式
            for it in data["items"]:
                if isinstance(it, dict):
                    items.append([str(it.get("name", "") or ""), to_prob(it.get("prob", 0))])
                elif isinstance(it, (list, tuple)) and len(it) == 2:
                    items.append([str(it[0] or ""), to_prob(it[1])])
    elif isinstance(data, list):                                       # 兼容纯数组格式
        for it in data:
            if isinstance(it, dict):
                items.append([str(it.get("name", "") or ""), to_prob(it.get("prob", 0))])
            elif isinstance(it, (list, tuple)) and len(it) == 2:
                items.append([str(it[0] or ""), to_prob(it[1])])
            elif isinstance(it, str):
                items.append([it, 0])
    if not items:
        items = [["", 0]]
    if not any(n.strip() for n, _ in items):
        items = [["", 0]]
    return items


def dump_config(items):
    out = {"总选项数量": len(items)}
    for i, (name, prob) in enumerate(items, 1):
        out["选项%d的名称" % i] = name
        out["选项%d的概率" % i] = to_prob(prob)
    return out


def write_json_atomic(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


# ---------------------------------------------------------------- 窗口工具
def center_on(win, w, h, master=None, hope_after=False):
    """把 win 居中：优先相对 master，取不到 master 尺寸则退回屏幕居中。"""
    if master is not None and hope_after:
        master.update_idletasks()
    mw = master.winfo_width() if master is not None else 0
    mh = master.winfo_height() if master is not None else 0
    mx = master.winfo_rootx() if master is not None else 0
    my = master.winfo_rooty() if master is not None else 0
    usable_master = master is not None and mw > 50 and mh > 50
    sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
    if usable_master:
        x = mx + (mw - w) // 2
        y = my + (mh - h) // 2
    else:
        x = (sw - w) // 2
        y = (sh - h) // 2
    x = max(0, min(x, sw - w))
    y = max(0, min(y, sh - h))
    win.geometry("%dx%d+%d+%d" % (w, h, x, y))


def setup_window(win, w, h, min_w, min_h, max_w, max_h, title=""):
    if title:
        win.title(title)
    win.minsize(min_w, min_h)
    win.maxsize(max_w, max_h)
    win.resizable(True, True)
    center_on(win, w, h)


def bind_mousewheel(canvas, callback):
    canvas.bind_all("<MouseWheel>", lambda e: callback(-1 if e.delta > 0 else 1), add="+")
    canvas.bind_all("<Button-4>", lambda e: callback(-1), add="+")
    canvas.bind_all("<Button-5>", lambda e: callback(1), add="+")


# ---------------------------------------------------------------- 小控件
class PlaceholderEntry(tk.Entry):
    """空值时显示灰色占位符；占位文字只存在控件里，不写入 StringVar。"""

    def __init__(self, master, placeholder="", **kw):
        self._ph = placeholder
        self._showing = False
        self._busy = False
        self._ph_preview = False
        kw.setdefault("fg", "black")
        tk.Entry.__init__(self, master, **kw)
        # 刻意不使用 textvariable：Tk 会把 StringVar 和控件内容互相同步，
        # 而占位态需要在控件里临时放提示文字，两边会互相覆盖、把用户输入清掉。
        self._var = None
        self.bind("<FocusIn>", self._on_focus_in, add="+")
        self.bind("<FocusOut>", self._on_focus_out, add="+")
        self._showing = False
        self.config(fg="black")

    def _raw(self):
        return tk.Entry.get(self)

    def _write_raw(self, text):
        self._busy = True
        try:
            tk.Entry.delete(self, 0, "end")
            tk.Entry.insert(self, 0, text)
        finally:
            self._busy = False

    def _set_var(self, text):
        if self._var is None:
            return
        self._busy = True
        try:
            self._var.set(text)
        finally:
            self._busy = False

    def _paint_ph(self):
        if self._raw() == self._ph:
            self._showing = True
            self.config(fg=GREY)
            self._set_var("")
            return
        self._showing = True
        self._write_raw(self._ph)
        self.config(fg=GREY)
        self._set_var("")

    def _clear_ph(self):
        if self._showing:
            self._showing = False
            self.config(fg="black")
            self._write_raw("")

    @property
    def is_placeholder(self):
        return self._showing or self._ph_preview

    def real_value(self):
        """真实内容。注意：不要重写 get()——Tk 内部也用它同步 textvariable。"""
        return "" if self._showing else self._raw()

    def put(self, text):
        """程序化填入文本（空串则显示预览文本）。"""
        self._ph_preview = False
        if text:
            self._showing = False
            self.config(fg="black")
            self._write_raw(text)
            self._set_var(text)
        else:
            self.show_placeholder()

    def set_real(self, text):
        self._showing = False
        self._ph_preview = False
        self.config(fg="black")
        self._write_raw(text)
        self._set_var(text)

    def show_placeholder(self):
        self._ph_preview = True
        self.after_idle(self._sync_ph)

    def _sync_ph(self):
        """预览文字只在 FocusIn/FocusOut 里切换，这里只负责校对，绝不改写内容。"""
        if not self.winfo_exists() or self._busy:
            return
        try:
            focused = self.focus_get() is self
        except tk.TclError:
            return
        if focused:
            # 有焦点时一定是待输入态：预览文字已在 FocusIn 里清掉
            if self._showing or self._ph_preview:
                self._showing = False
                self._ph_preview = False
                self.config(fg="black")
            return
        if self.is_placeholder or not self._raw().strip():
            # 空着离开：显示灰色预览文字，真实值保持为空
            self._paint_ph()
        elif self._showing:
            self._showing = False
            self.config(fg="black")

    def _on_focus_in(self, _e=None):
        self._clear_ph()
        self._ph_preview = False
        self.config(fg="black")

    def _on_focus_out(self, _e=None):
        self.after_idle(self._sync_ph)

    def preview(self):
        """把占位符改成可编辑的预览文本：显示灰色文字，但值仍为空。"""
        self._ph_preview = True
        self._sync_ph()
        return self


class ProbEntry(tk.Entry):
    """只接受 0-100 整数的概率输入。"""

    def __init__(self, master, on_change=None, **kw):
        self._on_change = on_change
        kw.setdefault("width", 6)
        kw.setdefault("justify", "center")
        tk.Entry.__init__(self, master, **kw)
        vcmd = (master.register(self._validate), "%P")
        self.config(validate="key", validatecommand=vcmd)
        self.bind("<FocusOut>", self._fix)

    def _validate(self, p):
        return p == "" or (p.isdigit() and len(p) <= 3 and int(p) <= 100)

    def _fix(self, _e=None):
        v = to_prob(self.get())
        if self.get() != str(v):
            self.delete(0, "end")
            self.insert(0, str(v))
        if self._on_change:
            self._on_change()

    def value(self):
        return to_prob(self.get())


class AskString(tk.Toplevel):
    def __init__(self, master, title, prompt, initial=""):
        tk.Toplevel.__init__(self, master)
        self.title(title)
        self.resizable(False, False)
        self.transient(master)
        self.result = None
        tk.Label(self, text=prompt, anchor="w", justify="left").pack(
            padx=14, pady=(12, 4), fill="x")
        self.var = tk.StringVar(value=initial)
        ent = tk.Entry(self, textvariable=self.var, width=32)
        ent.pack(padx=14, pady=(0, 10))
        ent.select_range(0, "end")
        bar = tk.Frame(self)
        bar.pack(padx=14, pady=(0, 12), fill="x")
        self.btn_ok = tk.Button(bar, text="OK", width=9, command=self._ok)
        self.btn_ok.pack(side="right")
        tk.Button(bar, text="Cancel", width=9, command=self._cancel).pack(side="right", padx=(0, 8))
        self.bind("<Return>", lambda e: self._ok())
        self.bind("<Escape>", lambda e: self._cancel())
        self.grab_set()
        ent.focus_set()
        center_on(self, 360, 130, master, hope_after=True)

    def _ok(self):
        self.result = self.var.get().strip()
        self.grab_release()
        self.destroy()

    def _cancel(self):
        self.result = None
        self.grab_release()
        self.destroy()


def ask_string(master, title, prompt, initial=""):
    dlg = AskString(master, title, prompt, initial)
    master.wait_window(dlg)
    return dlg.result

# ---------------------------------------------------------------- 文件列表窗
class FileListWindow(tk.Toplevel):
    """两种模式：
       mode="load"   极简，只用于加载（无右键菜单、无增删改）
       mode="manage" 管理（右键菜单：加载/新建/重命名/删除/副本/复制名/打开目录/刷新/全选）
    """

    def __init__(self, app, mode="load"):
        tk.Toplevel.__init__(self, app.root)
        self.app = app
        self.mode = mode
        self.sel_name = None
        self.title(tr("lst_title_load" if mode == "load" else "lst_title_manage", app.lang))
        self.minsize(300, 240)
        self.maxsize(900, 800)
        self.resizable(True, True)
        self.transient(app.root)
        if mode == "manage":
            self.protocol("WM_DELETE_WINDOW", self.destroy)
        else:
            self.grab_set()
        center_on(self, 420, 340, app.root, hope_after=True)

        top = tk.Frame(self)
        top.pack(fill="x", padx=10, pady=(10, 4))
        self.lbl_hint = tk.Label(top, text=tr("lst_hint", app.lang), anchor="w", fg=GREY)
        self.lbl_hint.pack(side="left", fill="x", expand=True)

        mid = tk.Frame(self, bd=1, relief="sunken")
        mid.pack(fill="both", expand=True, padx=10, pady=4)
        self.listbox = tk.Listbox(mid, selectmode="extended", activestyle="dotbox",
                                  exportselection=False, font=FONT)
        sb = tk.Scrollbar(mid, orient="vertical", command=self.listbox.yview)
        self.listbox.config(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.listbox.pack(side="left", fill="both", expand=True)
        self.listbox.bind("<Double-Button-1>", self._on_double)
        self.listbox.bind("<<ListboxSelect>>", self._on_select)
        if mode == "manage":
            self.listbox.bind("<Button-3>", self._popup)
            self.listbox.bind("<Delete>", lambda e: self._delete())
            self.listbox.bind("<F2>", lambda e: self._rename())
            self.listbox.bind("<F5>", lambda e: self.reload())

        self.lbl_count = tk.Label(self, text="", anchor="w", fg=GREY)
        self.lbl_count.pack(fill="x", padx=10)

        bottom = tk.Frame(self)
        bottom.pack(fill="x", padx=10, pady=(6, 10))
        self.btn_ok = tk.Button(bottom, text=tr("lst_open", app.lang), command=self._load_selected)
        self.btn_ok.pack(side="right")
        self.btn_new = tk.Button(bottom, text=tr("lst_new", app.lang), command=self._new)
        if mode == "manage":
            self.btn_new.pack(side="left")
        tk.Button(bottom, text=tr("lst_close", app.lang),
                  command=self.destroy).pack(side="right", padx=(0, 8))

        self.menu = tk.Menu(self, tearoff=0)
        self.reload()
        self.listbox.focus_set()

    # ------------------------------------------------------------ 数据
    def reload(self, keep=None):
        names = list_configs()
        self.listbox.delete(0, "end")
        for n in names:
            self.listbox.insert("end", n)
        self.lbl_count.config(text=tr("lst_count", self.app.lang, n=len(names)))
        if not names:
            self.listbox.insert("end", tr("lst_empty", self.app.lang))
            self.listbox.itemconfig(0, fg=GREY)
            self.sel_name = None
            return
        if keep and keep in names:
            idx = names.index(keep)
        else:
            cur = self.sel_name
            idx = names.index(cur) if cur in names else 0
        self.listbox.selection_clear(0, "end")
        self.listbox.selection_set(idx)
        self.listbox.see(idx)
        self.sel_name = names[idx]
        try:
            self.app._set_name(os.path.splitext(names[idx])[0])
        except tk.TclError:
            pass

    # ------------------------------------------------------------ 选中
    def _selected_names(self):
        out = []
        for i in self.listbox.curselection():
            t = self.listbox.get(i)
            if t and t[0] != "（":
                out.append(t)
        return out

    def _on_select(self, _e=None):
        names = self._selected_names()
        if len(names) == 1:
            self.sel_name = names[0]
            try:
                self.app._set_name(os.path.splitext(names[0])[0])
            except tk.TclError:
                pass
        self._sync_menu()

    def _on_double(self, _e=None):
        names = self._selected_names()
        if names:
            self.sel_name = names[0]
            self._load_selected()

    # ------------------------------------------------------------ 右键菜单
    def _sync_menu(self):
        if self.mode != "manage":
            return
        names = self._selected_names()
        n = len(names)
        m = self.menu
        m.delete(0, "end")
        if n == 0:
            m.add_command(label=tr("lst_new", self.app.lang), command=self._new)
            m.add_command(label=tr("lst_refresh", self.app.lang), command=self.reload)
            m.add_command(label=tr("lst_select_all", self.app.lang),
                          command=lambda: (self.listbox.selection_set(0, "end"), self._on_select()))
            return
        if n == 1:
            m.add_command(label=tr("lst_open", self.app.lang), command=self._load_selected)
            m.add_command(label=tr("lst_new", self.app.lang), command=self._new)
            m.add_separator()
            m.add_command(label=tr("lst_rename", self.app.lang), command=self._rename)
            m.add_command(label=tr("lst_delete", self.app.lang), command=self._delete)
            m.add_command(label=tr("lst_dup", self.app.lang), command=self._duplicate)
            m.add_separator()
            m.add_command(label=tr("lst_copy_name", self.app.lang), command=self._copy_name)
            m.add_command(label=tr("lst_reveal", self.app.lang), command=self._reveal)
        else:
            m.add_command(label=tr("lst_del_n", self.app.lang, n=n), command=self._delete)
            m.add_separator()
            m.add_command(label=tr("lst_refresh", self.app.lang), command=self.reload)
            m.add_command(label=tr("lst_select_all", self.app.lang),
                          command=lambda: (self.listbox.selection_set(0, "end"), self._on_select()))
        if n == 1:
            m.add_separator()
            m.add_command(label=tr("lst_reload", self.app.lang), command=self._reload_into_app)

    def _popup(self, event):
        if self.mode != "manage":
            return
        i = self.listbox.nearest(event.y)
        if i >= 0:
            t = self.listbox.get(i)
            if t and t[0] != "（" and i not in self.listbox.curselection():
                self.listbox.selection_clear(0, "end")
                self.listbox.selection_set(i)
                self._on_select()
        self._sync_menu()
        try:
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()

    # ------------------------------------------------------------ 动作
    def _load_selected(self):
        names = self._selected_names()
        if not names:
            return
        if self.app.load_file(names[0], ask=True) is False:
            return
        if self.mode == "load":
            self.destroy()

    def _reload_into_app(self):
        names = self._selected_names()
        if names:
            self.app.load_file(names[0], ask=False, force=True)

    def _new(self):
        self.app.new_config()
        self.reload()

    def _rename(self):
        names = self._selected_names()
        if len(names) != 1:
            return
        old = names[0]
        stem = os.path.splitext(old)[0]
        new = ask_string(self, tr("lst_rename", self.app.lang), tr("rename_tip", self.app.lang), stem)
        if new is None:
            return
        target = safe_filename(new)
        if target == old:
            return
        src = os.path.join(store_dir(), old)
        dst = os.path.join(store_dir(), target)
        if os.path.exists(dst):
            if not messagebox.askyesno(tr("lst_rename", self.app.lang),
                                       tr("ask_replace", self.app.lang, name=target),
                                       parent=self):
                return
        try:
            os.replace(src, dst)
        except OSError as exc:
            messagebox.showerror("error", tr("fail_ren", self.app.lang, err=exc), parent=self)
            return
        if self.app.current_name == old:
            self.app.current_name = target
            self.app._set_name(os.path.splitext(target)[0])
            self.app.dirty = False
            self.app.set_status(tr("saved", self.app.lang, name=target))
        self.reload(keep=target)

    def _delete(self):
        names = self._selected_names()
        if not names:
            return
        if len(names) == 1:
            msg = tr("ask_delete", self.app.lang, name=names[0])
        else:
            msg = tr("ask_delete_multi", self.app.lang, n=len(names))
        if not messagebox.askyesno(tr("lst_delete", self.app.lang), msg, parent=self):
            return
        failed = []
        for n in names:
            try:
                os.remove(os.path.join(store_dir(), n))
                if self.app.current_name == n:
                    self.app.current_name = None
                    self.app._set_name("")
                    self.app.dirty = False
            except OSError:
                failed.append(n)
        if failed:
            messagebox.showerror("error",
                                 tr("fail_del", self.app.lang, err=", ".join(failed)), parent=self)
        self.reload()

    def _duplicate(self):
        names = self._selected_names()
        if len(names) != 1:
            return
        old = names[0]
        stem = os.path.splitext(old)[0]
        new = ask_string(self, tr("lst_dup", self.app.lang),
                         tr("save_tip", self.app.lang, name=DEFAULT_FILENAME), stem + " - 副本")
        if new is None:
            return
        target = safe_filename(new)
        src = os.path.join(store_dir(), old)
        dst = os.path.join(store_dir(), target)
        if os.path.exists(dst):
            if not messagebox.askyesno(tr("lst_dup", self.app.lang),
                                       tr("ask_replace", self.app.lang, name=target), parent=self):
                return
        try:
            shutil.copy2(src, dst)
        except OSError as exc:
            messagebox.showerror("error", tr("fail_save", self.app.lang, err=exc), parent=self)
            return
        self.reload(keep=target)

    def _copy_name(self):
        names = self._selected_names()
        if not names:
            return
        self.clipboard_clear()
        self.clipboard_append("\n".join(names))
        self.app.set_status(names[0])

    def _reveal(self):
        names = self._selected_names()
        path = os.path.join(store_dir(), names[0]) if names else store_dir()
        try:
            if sys.platform.startswith("win"):
                subprocess.Popen(["explorer", "/select,", os.path.normpath(path)])
            elif sys.platform == "darwin":
                subprocess.Popen(["open", "-R", path])
            else:
                subprocess.Popen(["xdg-open", store_dir()])
        except OSError as exc:
            messagebox.showerror("error", tr("fail_open_dir", self.app.lang, err=exc), parent=self)

    def apply_lang(self):
        self.title(tr("lst_title_load" if self.mode == "load" else "lst_title_manage", self.app.lang))
        self.lbl_hint.config(text=tr("lst_hint", self.app.lang))
        self.lbl_count.config(text=tr("lst_count", self.app.lang,
                                      n=len([1 for i in range(self.listbox.size())
                                             if self.listbox.get(i)[:1] != "（"])))
        self.btn_ok.config(text=tr("lst_open", self.app.lang))
        self.btn_new.config(text=tr("lst_new", self.app.lang))
        self._sync_menu()

# ---------------------------------------------------------------- 结果窗
class ResultWindow(tk.Toplevel):
    def __init__(self, app, pool):
        tk.Toplevel.__init__(self, app.root)
        self.app = app
        self.pool = pool                 # [(name, weight)]，weight>0
        self.total = sum(w for _, w in pool) or 1
        self.title(tr("res_title", app.lang))
        self.minsize(280, 240)
        self.maxsize(1200, 800)
        self.resizable(True, True)
        self.transient(app.root)
        self.lift()
        center_on(self, 560, 400, app.root, hope_after=True)

        self.lbl = tk.Label(self, text="", anchor="center", justify="center",
                            font=FONT_RESULT, wraplength=520)
        self.lbl.place(relx=0.5, rely=0.42, anchor="center", relwidth=0.92)

        bar = tk.Frame(self)
        bar.pack(side="bottom", fill="x", padx=12, pady=(0, 12))
        self.btn_close = tk.Button(bar, text=tr("res_close", app.lang),
                                   width=12, command=self.close)
        self.btn_again = tk.Button(bar, text=tr("res_again", app.lang),
                                   width=12, command=self.draw)
        self.btn_close.pack(side="left", expand=True, fill="x", padx=(0, 5))
        self.btn_again.pack(side="left", expand=True, fill="x", padx=(5, 0))

        self.bind("<Escape>", lambda e: self.close())
        self.bind("<space>", lambda e: self.draw())
        self.bind("<Configure>", self._on_resize)
        self.protocol("WM_DELETE_WINDOW", self.close)
        # 打开就先抽一次，不等 after_idle：idle 回调在某些环境（无 WM、
        # 或主循环被模态 grab 挡住时）可能迟迟不派发，结果窗会一片空白。
        # 字体/换行宽度由 fit_font 按当前尺寸兜住，之后 <Configure> 会再校正。
        self.draw()

    # ------------------------------------------------------------ 抽取
    def draw(self):
        if not self.winfo_exists():
            return
        pick = random.choices([n for n, _ in self.pool],
                              weights=[w for _, w in self.pool], k=1)[0]
        blank = tr("blank", self.app.lang)
        self.lbl.config(text=(blank if not pick.strip() else pick))
        self.fit_font()
        self.app.set_status(tr("res_title", self.app.lang))
        if hasattr(self.app, "result_wins"):
            self.app.result_wins = [w for w in self.app.result_wins
                                    if w.winfo_exists() and w is not self]

    def fit_font(self):
        h = max(self.winfo_height(), 240)
        if h >= 460:
            size = 30
        elif h >= 380:
            size = 24
        elif h >= 320:
            size = 19
        elif h >= 280:
            size = 15
        else:
            size = 11
        text = self.lbl.cget("text")
        if len(text) > 18:
            size = min(size, 15)
        elif len(text) > 10:
            size = min(size, 20)
        self.lbl.config(font=("Microsoft YaHei", size, "bold"),
                        wraplength=max(int(self.winfo_width() * 0.9) - 20, 160))

    def _on_resize(self, _e=None):
        self.fit_font()

    def close(self):
        if self.winfo_exists():
            self.destroy()

    def apply_lang(self):
        self.title(tr("res_title", self.app.lang))
        self.btn_close.config(text=tr("res_close", self.app.lang))
        self.btn_again.config(text=tr("res_again", self.app.lang))
        self.fit_font()


class AboutDialog(tk.Toplevel):
    def __init__(self, app):
        tk.Toplevel.__init__(self, app.root)
        self.app = app
        self.title(tr("about_title", app.lang))
        self.resizable(False, False)
        self.transient(app.root)
        self.grab_set()
        body = tk.Frame(self)
        body.pack(padx=16, pady=(14, 6), fill="both", expand=True)
        # 「源码:」整行嵌在正文里：按下不动作，松手仍在该行才触发，避免误触
        self._press = None
        self.lbl_text = tk.Text(body, height=3, width=52, wrap="none",
                                borderwidth=0, highlightthickness=0,
                                bg=self["bg"], cursor="xterm", undo=False)
        self.lbl_text.pack(fill="x")
        self.lbl_text.insert("end", "")
        self.lbl_text.config(state="disabled")
        self._link_font = tkfont.Font(root=self.lbl_text,
                                      font=self.lbl_text["font"])
        # 仅 URL 段落用 blue，前缀与其余正文保持黑色
        self.lbl_text.tag_config("link", foreground="#0000ff", underline=True)
        self.lbl_text.tag_config("hot", foreground="#004499", underline=True)
        # 兜底：Text 默认前景为空，未设 fg 时部分 Tk 版本不绘制彩色 tag
        self.lbl_text.config(fg="black")
        # 只读：不可用鼠标编辑/选中文本，左右键只用于触发链接
        self.lbl_text.bind("<Key>", lambda e: "break")
        for ev in ("<Button-2>", "<Double-Button-1>", "<Triple-Button-1>"):
            self.lbl_text.bind(ev, lambda e: "break")
        self.lbl_text.tag_bind("link", "<Button-1>", self._press_link)
        self.lbl_text.tag_bind("link", "<B1-Motion>", self._check_leave)
        self.lbl_text.tag_bind("link", "<ButtonRelease-1>", self._release_link)
        self.lbl_text.tag_bind("link", "<Button-3>", self._press_link)
        self.lbl_text.tag_bind("link", "<ButtonRelease-3>", self._release_copy)
        self.lbl_text.bind("<Enter>", lambda e: self._over(True))
        # 注意：tag_bind 的按钮事件先于控件级绑定触发，若在这里无条件清 _press，
        # 会把「刚在链接上按下」的状态抹掉，导致松手时判定失效、链接点不动。
        # 所以只在指针真的离开控件范围时才作废这次按下。
        self.lbl_text.bind("<Leave>", self._leave)
        self.btn_ok = tk.Button(self, text="OK", width=10, command=self.destroy)
        self.btn_ok.pack(pady=(6, 12))
        self.bind("<Escape>", lambda e: self.destroy())
        self._apply()

    def _press_link(self, e):
        self._press = (e.x_root, e.y_root)

    def _leave(self, e=None):
        """指针离开整个控件才作废按下状态；移出链接但仍在控件内不清。"""
        self._over(False)
        if self._press is None:
            return
        try:
            x, y = e.x, e.y
        except AttributeError:
            self._press = None
            return
        if x < 0 or y < 0 or x > self.lbl_text.winfo_width() or y > self.lbl_text.winfo_height():
            self._press = None

    def _check_leave(self, e):
        if not self._press:
            return
        if abs(e.x_root - self._press[0]) > 4 or abs(e.y_root - self._press[1]) > 4:
            self._press = None

    def _hit_test(self, e):
        """按下与松手都在链接字符区间内才算一次有效点击。"""
        try:
            i = self.lbl_text.index("@%d,%d" % (e.x, e.y))
            r = self.lbl_text.tag_ranges("link")
            if not r:
                return False
            return self.lbl_text.compare(i, ">=", str(r[0])) and \
                self.lbl_text.compare(i, "<", str(r[1]))
        except tk.TclError:
            return False

    def _release_link(self, e):
        pressed = self._press is not None            # 没在链接上按下（例如拖进来才松手）不算
        px, py = self._press if pressed else (e.x_root, e.y_root)
        self._press = None
        if not pressed or abs(e.x_root - px) > 4 or abs(e.y_root - py) > 4:
            return                                   # 未按或拖动过，不当作点击
        if not self._hit_test(e):
            return                                   # 松手时不在链接字符上
        self._open()

    def _open(self):
        """用系统默认浏览器打开仓库链接。"""
        try:
            webbrowser.open(REPO_URL, new=2)
        except Exception:
            # 打不开时把链接显示到状态栏，用户仍可手动复制
            self.app.set_status(REPO_URL)

    def _release_copy(self, e):
        pressed = self._press is not None
        px, py = self._press if pressed else (e.x_root, e.y_root)
        self._press = None
        if not pressed or abs(e.x_root - px) > 4 or abs(e.y_root - py) > 4:
            return
        if not self._hit_test(e):
            return
        if not messagebox.askyesno(tr("about_copy_title", self.app.lang),
                                   tr("about_copy_ask", self.app.lang, url=REPO_URL, repo=REPO_URL),
                                   parent=self):
            return
        try:
            self.clipboard_clear()
            self.clipboard_append(REPO_URL)
            self.update()
            self.app.set_status(REPO_URL)
        except tk.TclError:
            self.app.set_status(REPO_URL)

    def _over(self, inside):
        hot = bool(inside and self.lbl_text.tag_ranges("link"))
        if hot:
            self.lbl_text.config(cursor="hand2")
            self.lbl_text.tag_add("hot", "link.first", "link.last")
        else:
            self.lbl_text.config(cursor="xterm")
            self.lbl_text.tag_remove("hot", "1.0", "end")

    def _apply(self):
        self.title(tr("about_title", self.app.lang))
        lines = tr("about_text", self.app.lang, dir=data_root(), url=REPO_URL)
        pref = tr("about_link", self.app.lang)
        self.lbl_text.config(state="normal")
        self.lbl_text.delete("1.0", "end")
        for i, ln in enumerate(lines.split("\n")):
            if i:
                self.lbl_text.insert("end", "\n")
            if ln.startswith(pref):
                self.lbl_text.insert("end", pref)
                self.lbl_text.insert("end", ln[len(pref):], "link")
            else:
                self.lbl_text.insert("end", ln)
        self.lbl_text.config(state="disabled")
        n = max(lines.count("\n") + 1, 1)
        self.lbl_text.config(height=n, width=max(self._link_font.measure(lines) + 4, 20))
        self.btn_ok.config(text=tr("res_close", self.app.lang))
        self._over(False)
        center_on(self, 470, 40 + n * self._link_font.metrics("linespace") + 56,
                  self.app.root, hope_after=True)


# ---------------------------------------------------------------- 主窗
class _MenuItems(object):
    """菜单项登记表：按 key 记住项的位置，切语言时就地改标签。

    为什么要这层封装：
      * Tk 的菜单项索引在 add/delete/separator 混用时会漂移；
      * apply_lang 若先 delete(0,'end') 再重建，会遇到时序问题
        （重建过程中 Tk 尚未完成布局），表现为
        _tkinter.TclError: unknown option "-label"；
      * 直接用数字索引 entryconfig 同样脆。

    这里只在构建期 add 一次，之后一律用 entryconfigure(index, ...)
    改已有项，不再删除重建。
    """

    def __init__(self, menu):
        self.menu = menu
        self.slots = []          # [(index, key_or_None)]

    def _index(self):
        """取“刚添加那一项”的真实索引。

        不再自己维护计数器：菜单里混有 add_separator() 等不经本类添加的项，
        自计数的 n 会和真实索引错开一位，导致 entryconfigure 改到分隔线上，
        抛出 _tkinter.TclError: unknown option "-label"。
        """
        try:
            idx = self.menu.index(tk.END)
        except tk.TclError:
            return None
        if isinstance(idx, int) and idx >= 0:
            return idx
        return self.menu.index("last")

    def _remember(self, key):
        idx = self._index()
        if idx is not None:
            self.slots.append((idx, key))

    def add(self, key, command):
        self.menu.add_command(label=tr(key, DEFAULT_LANG), command=command)
        self._remember(key)

    def add_cascade(self, key, submenu):
        self.menu.add_cascade(label=tr(key, DEFAULT_LANG), menu=submenu)
        self._remember(key)

    def add_radio(self, label, value, var, command):
        self.menu.add_radiobutton(label=label, value=value,
                                  variable=var, command=command)
        self._remember(None)

    def add_separator(self):
        """分隔线也登记进来（key=None，切语言时跳过），保证后续索引不错位。"""
        self.menu.add_separator()
        self._remember(None)

    def apply_lang(self, lang):
        for idx, key in self.slots:
            if key is None:
                continue
            try:
                self.menu.entryconfigure(idx, label=tr(key, lang))
            except tk.TclError:
                # 索引万一失效（理论上不会），跳过而不是让整个界面崩掉
                pass


class PickerApp(object):
    MAIN_W, MAIN_H = 720, 460
    MAIN_MIN = (320, 240)

    def __init__(self, root):
        self.root = root
        self.lang = DEFAULT_LANG
        self.items = [["", 0]]
        self.current_name = None          # 当前文件名（含 .json），None = 未命名
        self.dirty = False
        self.status_timer = None
        self.result_wins = []
        self.list_win = None

        root.title(tr("title", self.lang) + " " + APP_VER)
        root.minsize(*self.MAIN_MIN)
        root.resizable(True, True)
        center_on(root, self.MAIN_W, self.MAIN_H)
        root.bind("<Configure>", self._on_configure)
        root.protocol("WM_DELETE_WINDOW", self.close)

        self._build_menu()
        self._build_body()
        self.apply_lang()
        self._append_blank_if_needed()
        for r in self.rows:                 # 初始空行画上占位文字
            r["name"]._sync_ph()
        self._refresh_total()

    # ------------------------------------------------------------ 菜单
    def _build_menu(self):
        """构建菜单栏。

        注意：级联菜单的标签只能通过 menubar.entryconfigure(编号) 修改。
        编号就是 add_cascade 的先后顺序，这里写死为 0/1/2——菜单栏只在这
        一个地方构建，之后不再增删顶级项，所以不会漂移（子菜单内部的项
        怎么增删都不影响它）。
        另外两条路都会抛 TclError，正是启动即闪退的原因：
          · 传菜单对象     -> bad menu entry index
          · 子菜单 .config -> unknown option "-label"（子菜单没有该选项）
        也别用 menubar.index('last') 反查：Tk 9 下空菜单会返回 None。
        """
        self.menubar = tk.Menu(self.root)
        self.root.config(menu=self.menubar)

        # ---- 文件 ----
        self.m_file = tk.Menu(self.menubar, tearoff=0)
        self.mi_save = _MenuItems(self.m_file)
        self.mi_save.add("m_save", self.save)
        self.mi_save.add("m_open", self.open_dialog)
        self.mi_save.add("m_list", self.open_list_manage)
        self.mi_save.add_separator()
        self.mi_save.add("m_new", self.new_config)
        self._mi_file = 0        # 「文件」级联在菜单栏中的编号（固定，见下方说明）
        self.menubar.add_cascade(label=tr("m_file", self.lang), menu=self.m_file)

        # ---- 设置 / 语言 ----
        self.m_set = tk.Menu(self.menubar, tearoff=0)
        self.m_lang = tk.Menu(self.m_set, tearoff=0)
        self.mi_lang_cascade = _MenuItems(self.m_set)
        self.mi_lang_cascade.add_cascade("m_lang", self.m_lang)
        self.var_lang = tk.StringVar(value=self.lang)
        self.mi_lang = _MenuItems(self.m_lang)
        for code in ("zh-CN", "en-US"):
            self.mi_lang.add_radio(LANG[code]["label"], code, self.var_lang,
                                   lambda c=code: self.set_lang(c))
        self._mi_set = 1         # 「设置」级联编号
        self.menubar.add_cascade(label=tr("m_settings", self.lang), menu=self.m_set)

        # ---- 帮助 ----
        self.m_help = tk.Menu(self.menubar, tearoff=0)
        self.mi_help = _MenuItems(self.m_help)
        self.mi_help.add("m_manual", self.show_manual)
        self.mi_help.add_separator()
        self.mi_help.add("m_about", self.show_about)
        self._mi_help = 2        # 「帮助」级联编号
        self.menubar.add_cascade(label=tr("m_help", self.lang), menu=self.m_help)

    # ------------------------------------------------------------ 主体
    def _build_body(self):
        top = tk.Frame(self.root)
        top.pack(fill="x", padx=12, pady=(10, 6))
        self.lbl_file = tk.Label(top, anchor="w")
        self.lbl_file.pack(side="left")
        # 同样不用 textvariable，避免 StringVar 与占位文字互相覆盖
        self.ent_name = tk.Entry(top, width=26)
        self.ent_name.bind("<FocusIn>", self._name_focus_in)
        self.ent_name.bind("<FocusOut>", self._name_focus_out)
        self._name_ph = True
        self.ent_name.pack(side="left", padx=(6, 0))
        self.ent_name.bind("<KeyRelease>", lambda e: self._mark_dirty())

        mid = tk.Frame(self.root, bd=1, relief="sunken")
        mid.pack(fill="both", expand=True, padx=12, pady=4)
        head = tk.Frame(mid)
        head.pack(fill="x")
        self.lbl_c1 = tk.Label(head, width=30, anchor="w")
        self.lbl_c2 = tk.Label(head, width=8, anchor="center")
        self.lbl_c3 = tk.Label(head, width=4)
        self.lbl_c1.pack(side="left", padx=(6, 0))
        self.lbl_c2.pack(side="left")
        self.lbl_c3.pack(side="right", padx=(0, 6))

        canvas_wrap = tk.Frame(mid)
        canvas_wrap.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(canvas_wrap, bd=0, highlightthickness=0, height=150)
        sb = tk.Scrollbar(canvas_wrap, orient="vertical", command=self.canvas.yview)
        self.canvas.config(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.rows_host = tk.Frame(self.canvas)
        self.canvas.create_window((0, 0), window=self.rows_host, anchor="nw", tags="host")
        self.rows_host.bind("<Configure>",
                            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", self._on_canvas_resize)
        bind_mousewheel(self.canvas, self._scroll)
        self.rows = []

        tools = tk.Frame(self.root)
        tools.pack(fill="x", padx=12, pady=(4, 2))
        self.btn_add = tk.Button(tools, command=self.add_option)
        self.btn_remove = tk.Button(tools, command=self.remove_option)
        self.btn_even = tk.Button(tools, command=self.even_out)
        self.btn_add.pack(side="left")
        self.btn_remove.pack(side="left", padx=6)
        self.btn_even.pack(side="left")

        bottom = tk.Frame(self.root)
        bottom.pack(fill="x", padx=12, pady=(2, 10))
        self.lbl_status = tk.Label(bottom, anchor="w", fg=GREY)
        self.lbl_status.pack(side="left", fill="x", expand=True)
        self.lbl_total = tk.Label(bottom, anchor="e")
        self.lbl_total.pack(side="left", padx=(0, 10))
        self.btn_draw = tk.Button(bottom, width=12, command=self.draw)
        self.btn_draw.pack(side="right")

    def _on_canvas_resize(self, event):
        self.canvas.itemconfig("host", width=event.width)

    def _scroll(self, direction):
        if self.rows_host.winfo_reqheight() > self.canvas.winfo_height():
            self.canvas.yview_scroll(direction, "units")

    def _enforce_max(self):
        """最大尺寸已不设上限，无需收敛；保留空实现以兼容调用点。"""
        return

    def _on_configure(self, event=None):
        if event is not None and event.widget is not self.root:
            return
        # 最大尺寸无上限：最大化完全交给 WM，这里不做任何 geometry 干预，
        # 否则窗口会被拽成左上角一小块。

    # ------------------------------------------------------------ 选项行
    def _build_row(self, name="", prob=0):
        row = tk.Frame(self.rows_host)
        row.pack(fill="x", pady=1)
        ent = PlaceholderEntry(row, placeholder=tr("blank_name", self.lang), width=28)
        if name:
            ent.put(name)
        else:
            ent.preview()
        ent.pack(side="left", padx=(6, 6), fill="x", expand=True)
        pe = ProbEntry(row, on_change=self._on_prob_change)
        pe.insert(0, str(to_prob(prob)))
        pe.pack(side="left")
        btn = tk.Button(row, text="✕", width=3, command=lambda r=row: self._remove_row(r))
        btn.pack(side="right", padx=(6, 6))

        def changed(_e=None):
            self._sync_items()
            self._append_blank_if_needed()
            self._refresh_total()
            self._mark_dirty()
        ent.bind("<KeyRelease>", changed)
        ent.bind("<FocusOut>", lambda e: (changed(), self._normalize_rows()))
        return {"row": row, "name": ent, "prob": pe, "del": btn}

    def _sync_items(self):
        self.items = []
        for r in self.rows:
            ent = r["name"]
            nm = "" if ent.is_placeholder else tk.Entry.get(ent).strip()
            self.items.append([nm, r["prob"].value()])

    def _normalize_rows(self):
        """去掉中间的纯空行，保持列表紧凑；末尾始终留一个空行。

        这里必须“增量”增删，不能 _rebuild 全量重建：
        _rebuild 会销毁所有行控件，而本方法正是在 <FocusOut> 里被调用的——
        焦点切到隔壁输入框的那一刻把隔壁也销毁，轻则吃掉这次输入，
        重则 Tk 报 "bad window path name" 直接崩。
        """
        self._sync_items()
        # 1) 删掉中间（非末尾）的纯空行
        i = 0
        while i < len(self.rows) - 1:
            it = self.items[i]
            if not it[0].strip() and it[1] <= 0:
                self.rows[i]["row"].destroy()
                self.rows.pop(i)
                self.items.pop(i)
            else:
                i += 1
        if not self.rows:
            self.rows.append(self._build_row("", 0))
            self.items = [["", 0]]
        # 2) 末尾补一个空行 / 收掉多余空行
        self._append_blank_if_needed()
        self._sync_items()
        self._refresh_total()

    def _rebuild(self, items):
        for r in self.rows:
            r["row"].destroy()
        self.rows = []
        for name, prob in items:
            self.rows.append(self._build_row(name, prob))
        self._append_blank_if_needed()
        self._sync_items()
        self._refresh_total()

    def _row_filled(self, r):
        ent = r["name"]
        return (not ent.is_placeholder and bool(ent.get().strip())) or r["prob"].value() > 0

    def _append_blank_if_needed(self):
        """末尾始终保留一个空行供录入；已有空行则不重复追加，多余空行清掉。"""
        if not self.rows:
            self.rows.append(self._build_row("", 0))
            return
        if self._row_filled(self.rows[-1]):
            self.rows.append(self._build_row("", 0))
        while len(self.rows) > 1 and not self._row_filled(self.rows[-2]):
            self.rows[-2]["row"].destroy()
            self.rows.pop(-2)

    def add_option(self):
        self.rows.append(self._build_row("", 0))
        self._sync_items()
        self._refresh_total()
        self.rows[-1]["name"].focus_set()

    def remove_option(self):
        """手动移除：优先删末尾空行，否则删最后一行；只剩一行时清空。"""
        if not self.rows:
            return
        if len(self.rows) == 1:
            self.rows[0]["name"].set_real("")
            self.rows[0]["prob"].delete(0, "end")
            self.rows[0]["prob"].insert(0, "0")
        else:
            victim = None
            for r in reversed(self.rows):
                if not self._row_filled(r):
                    victim = r
                    break
            if victim is None:
                victim = self.rows[-1]
            victim["row"].destroy()
            self.rows = [r for r in self.rows if r is not victim]
        self._append_blank_if_needed()
        self._sync_items()
        self._refresh_total()
        self._mark_dirty()

    def _remove_row(self, row):
        target = None
        for r in list(self.rows):
            if r["row"] is row:
                target = r
                break
        if target is None or len(self.rows) <= 1:
            return
        target["row"].destroy()
        self.rows = [r for r in self.rows if r is not target]
        self._append_blank_if_needed()
        self._sync_items()
        self._refresh_total()
        self._mark_dirty()

    # ------------------------------------------------------------ 文件名框
    def _name_focus_in(self, _e=None):
        if self._name_ph:
            self._name_ph = False
            self.ent_name.config(fg="black")
            self.ent_name.delete(0, "end")

    def _name_focus_out(self, _e=None):
        if not self.ent_name.get().strip():
            self._name_ph = True
            self.ent_name.config(fg=GREY)
            self.ent_name.delete(0, "end")
            self.ent_name.insert(0, tr("unsaved", self.lang))
            self._name_ph = False

    def _set_name(self, stem):
        stem = stem or ""
        self._name_ph = not stem
        self.ent_name.config(fg="black")
        self.ent_name.delete(0, "end"); self.ent_name.insert(0, stem)
        self._name_ph = False
        if not stem:
            self._name_focus_out()

    def _refresh_name_placeholder(self):
        if self._name_ph:
            self._name_focus_out()
        else:
            self.ent_name.config(fg="black")

    # ------------------------------------------------------------ 概率
    def _on_prob_change(self):
        self._sync_items()
        self._refresh_total()
        self._mark_dirty()

    def _named(self):
        return [it for it in self.items if it[0].strip()]

    def _refresh_total(self):
        total = sum(p for _, p in self.items)
        if total > 100:
            txt = tr("over", self.lang, n=total - 100)
        elif total == 100:
            txt = tr("exact", self.lang)
        else:
            txt = tr("total", self.lang, n=total)
        self.lbl_total.config(text=txt)
        ok = bool(self._named()) and total <= 100
        try:
            self.btn_draw.config(state="normal" if ok else "disabled")
        except tk.TclError:
            pass

    def even_out(self):
        named = self._named()
        if not named:
            return
        base = 100 // len(named)
        rest = 100 - base * len(named)
        for r in self.rows:
            nm = "" if r["name"].is_placeholder else tk.Entry.get(r["name"]).strip()
            if nm:
                idx = [n for n, _ in named].index(nm)
                r["prob"].delete(0, "end")
                r["prob"].insert(0, str(base + (rest if idx == 0 else 0)))
            else:
                r["prob"].delete(0, "end")
                r["prob"].insert(0, "0")
        self._sync_items()
        self._refresh_total()
        self._mark_dirty()

    # ------------------------------------------------------------ 抽取
    def _pool(self):
        named = [(n, p) for n, p in self.items if n.strip() and p > 0]
        if not named:
            return None
        total = sum(p for _, p in named)
        if total < 100:
            named = named + [("", 100 - total)]      # 不足自动补一个「（空）」
        return named

    def draw(self):
        pool = self._pool()
        if pool is None:
            named = self._named()
            msg = tr("need_name", self.lang) if not named else tr("only_zero", self.lang)
            self.set_status(msg)
            messagebox.showinfo(tr("draw", self.lang), msg, parent=self.root)
            return
        # 主窗保持不动，只是被结果窗盖住；可重复打开多个抽取窗
        win = ResultWindow(self, pool)
        self.result_wins = [w for w in self.result_wins if w.winfo_exists()]
        self.result_wins.append(win)

    # ------------------------------------------------------------ 状态
    def set_status(self, text, hold=4000):
        if self.status_timer:
            try:
                self.root.after_cancel(self.status_timer)
            except tk.TclError:
                pass
            self.status_timer = None
        self.lbl_status.config(text=text, fg=GREY)
        if hold:
            self.status_timer = self.root.after(hold, self._clear_status)

    def _clear_status(self):
        self.status_timer = None
        try:
            self.lbl_status.config(text="")
        except tk.TclError:
            pass

    def _mark_dirty(self):
        self.dirty = True

    # ------------------------------------------------------------ 文件操作
    def _current_stem(self):
        if self.current_name:
            return os.path.splitext(self.current_name)[0]
        return DEFAULT_FILENAME

    def save(self):
        target = safe_filename(self.ent_name.get().strip())
        path = os.path.join(store_dir(), target)
        if os.path.exists(path) and target != self.current_name:
            if not messagebox.askyesno(tr("m_save", self.lang),
                                       tr("ask_replace", self.lang, name=target),
                                       parent=self.root):
                return False
        self._sync_items()
        named = [[n.strip(), p] for n, p in self.items if n.strip()]
        if not named:
            self.set_status(tr("need_name", self.lang))
            return False
        try:
            os.makedirs(store_dir(), exist_ok=True)
            write_json_atomic(path, dump_config(named))
        except OSError as exc:
            messagebox.showerror("error", tr("fail_save", self.lang, err=exc), parent=self.root)
            return False
        self.current_name = target
        self.dirty = False
        self._set_name(os.path.splitext(target)[0])
        self.set_status(tr("saved", self.lang, name=target))
        if self.list_win and self.list_win.winfo_exists():
            self.list_win.reload(keep=target)
        return True

    def new_config(self):
        if self.dirty and not self._ask_save_again():
            return
        self._rebuild([["", 0]])
        self.current_name = None
        self._set_name("")
        self.dirty = False
        self.set_status("")

    def open_dialog(self):
        if self.dirty and not self._ask_save_again():
            return
        FileListWindow(self, mode="load")

    def open_list_manage(self):
        if self.list_win is not None and self.list_win.winfo_exists():
            self.list_win.lift()
            self.list_win.focus_set()
            self.list_win.reload()
            return
        self.list_win = FileListWindow(self, mode="manage")

    def load_file(self, filename, ask=False, force=False):
        path = os.path.join(store_dir(), filename)
        try:
            items = load_config(path)
        except (OSError, ValueError, json.JSONDecodeError):
            messagebox.showerror("error", tr("fail_read", self.lang), parent=self.root)
            return False
        if ask and self.dirty and not force:
            if not messagebox.askyesno(tr("m_open", self.lang),
                                       tr("ask_overwrite_cur", self.lang, name=filename),
                                       parent=self.root):
                return False
        self._rebuild(items)
        self.current_name = filename
        self.dirty = False
        try:
            self._set_name(os.path.splitext(filename)[0])
        except tk.TclError:
            pass
        self._refresh_name_placeholder()
        self.set_status(tr("loaded", self.lang, name=filename))
        return True

    # ------------------------------------------------------------ 语言
    def set_lang(self, code, silent=False):
        if code == self.lang:
            return
        self.lang = code
        self._refresh_name_placeholder()
        self.apply_lang()
        self._refresh_total()
        self.set_status("")
        for w in list(self.result_wins):
            if w.winfo_exists():
                w.apply_lang()
        if self.list_win is not None and self.list_win.winfo_exists():
            self.list_win.apply_lang()

    def apply_lang(self):
        self.root.title(tr("title", self.lang) + " " + APP_VER)
        # 菜单：就地改标签，不删除重建，也不按数字索引访问顶级菜单
        # 级联菜单的标签归“菜单栏里那一条”所有，只能用 menubar.entryconfigure
        # + 数字索引改。另外两条路都会抛 TclError：
        #   · 传菜单对象      -> bad menu entry index
        #   · 子菜单 .config  -> unknown option "-label"（子菜单压根没有该选项）
        # 索引在 _build_menu 里记下，子菜单内部增删项不影响它（那是菜单里的项）。
        # 兜底：级联索引万一取不到，跳过而不是让整个界面崩掉
        for _idx, _key in ((self._mi_file, "m_file"),
                           (self._mi_set, "m_settings"),
                           (self._mi_help, "m_help")):
            try:
                self.menubar.entryconfigure(_idx, label=tr(_key, self.lang))
            except tk.TclError:
                pass
        self.mi_save.apply_lang(self.lang)
        self.mi_lang_cascade.apply_lang(self.lang)
        self.mi_help.apply_lang(self.lang)
        self.var_lang.set(self.lang)
        self.lbl_file.config(text=tr("file_name", self.lang))
        self.lbl_c1.config(text=tr("col_name", self.lang))
        self.lbl_c2.config(text=tr("col_prob", self.lang))
        self.btn_add.config(text=tr("add", self.lang))
        self.btn_remove.config(text=tr("remove", self.lang))
        self.btn_even.config(text=tr("even", self.lang))
        self.btn_draw.config(text=tr("draw", self.lang))
        for r in self.rows:
            r["del"].config(text="✕")
            # 只换预览文字本身，不动控件内容：
            # 此前这里无条件 show_placeholder()，会把正在编辑、已有内容的
            # 输入框一并刷成灰色空框（items 里却还留着旧值，界面与数据脱节）。
            ent = r["name"]
            ent._ph = tr("blank_name", self.lang)
            if ent.is_placeholder:
                ent.config(fg=GREY)
                ent.after_idle(ent._sync_ph)
            else:
                ent.config(fg="black")

    def show_manual(self):
        win = tk.Toplevel(self.root)
        win.title(tr("help_title", self.lang))
        win.minsize(420, 260)
        win.maxsize(760, 700)
        win.resizable(True, True)
        center_on(win, 520, 400, self.root, hope_after=True)
        txt = tk.Text(win, wrap="word", bd=0, highlightthickness=0, font=FONT)
        sb = tk.Scrollbar(win, orient="vertical", command=txt.yview)
        txt.config(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        txt.pack(side="left", fill="both", expand=True, padx=(12, 0), pady=12)
        txt.insert("1.0", tr("help_text", self.lang))
        txt.config(state="disabled")
        tk.Button(win, text=tr("res_close", self.lang),
                  command=win.destroy).pack(pady=(0, 12))

    def show_about(self):
        AboutDialog(self)

    # ------------------------------------------------------------ 关闭
    def _ask_save_again(self):
        return messagebox.askyesno(tr("ask_save_title", self.lang),
                                   tr("ask_save_text", self.lang), parent=self.root)

    def close(self):
        if self.dirty:
            answer = messagebox.askyesnocancel(tr("ask_save_title", self.lang),
                                               tr("ask_save_text", self.lang),
                                               parent=self.root)
            if answer is None:                      # 取消：不关
                return
            if answer is True:                      # 是：保存；保存失败则不关
                if not self.save():
                    return
        for w in list(self.result_wins):
            if w.winfo_exists():
                w.destroy()
        if self.list_win is not None and self.list_win.winfo_exists():
            self.list_win.destroy()
        self.root.destroy()


def main():
    try:
        os.makedirs(store_dir(), exist_ok=True)
    except OSError:
        pass
    touch_record()
    root = tk.Tk()
    PickerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
