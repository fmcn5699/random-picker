# -*- coding: utf-8 -*-
"""
数据：
  %APPDATA%/fmcn5699/cq/fmcn5699.json   运行记录
  %APPDATA%/fmcn5699/cq/rp_ui.json      本程序界面数据
  %APPDATA%/fmcn5699/cq/sj/*.json       选项配置
"""
import os
import re
import sys
import json
import time
import random
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

APP_EN = "random picker 1"
FALLBACK = "en-US"
BLANK_CODE = "ne-KO"
SYS_LANG_DEBUG = []
REPO = "https://github.com/fmcn5699/random-picker"

# ---------------------------------------------------------------- 语言包
LANGS = [
    ("system",  "system"),
    ("en-US",   "English"),
    ("zh-CN",   "简体中文"),
    ("zh-TW",   "臺灣正體"),
    ("zh-HK",   "香港繁體"),
    ("zh-MO",   "澳門繁體"),
    ("ja-JP",   "日本語"),
    ("ko-KR",   "한국어"),
    ("es-ES",   "Español"),
    ("ne-KO",   "Vlpoaük"),
    ("pt-BR",   "Português (BR)"),
    ("ru-RU",   "Русский"),
]

T = {
"en-US": {
        "win_title": "Random Picker 1", "file": "File", "set": "Settings", "help": "Help",
        "new": "New", "save": "Save", "save_as": "Save As…", "open_ext": "Open From File…", "quit": "Exit",
        "language": "Language", "follow": "Follow System", "manual": "User Guide", "dlg_del": "Remove option", "about": "About",
        "filename": "File:", "untitled": "(untitled)", "col_no": "#", "col_name": "Option", "col_prob": "Prob",
        "add": "+ Add Option", "even": "Even Split", "hint_del": "Right-click the No., or double-click it quickly, to delete",
        "total": "Total %(s)s", "draw": "Draw", "draw_multi": "Draw Multiple",
        "ask_del": "Delete option #%(s)s 「%(n)s」?", "ask_del_blank": "Delete empty option #%(s)s?",
        "picked_n": "Picked %(s)s items", "again": "Draw Again", "again_n": "Draw %(s)s More",
        "close": "Close", "empty": "(empty)",
        "qty_title": "Draw Count", "qty_label": "Count:", "start": "Start", "qty_dedup": "No repeat",
        "qty_tip": "Presets:", "qty_bad": "Count must be an integer >= 1", "qty_over": "Max %(s)s with no-repeat",
        "no_weight": "Nothing to draw (all probabilities are 0)", "over100": "Total exceeds 100",
        "no_name_even": "No named option to split",
        "confirm_save": "Save as 「%(n)s」?", "replace": "A config with that name exists. Replace it?",
        "save_ok": "Saved", "load_fail": "Cannot read this file",
        "open_folder": "Open Folder", "delete": "Delete", "rename": "Rename", "files": "File List",
        "no_select": "Select a file first", "ask_del_file": "Delete 「%(n)s」?",
        "prob_int": "Only integers are allowed", "discard": "Discard unsaved changes?",
        "unsaved_quit": "You have unsaved changes. Quit anyway?", "picked": "Result:",
        "replace_many": "Loading 「%(n)s」 replaces the %(s)s filled rows. Replace?", "src_prefix": "Source:",
    },
"zh-CN": {
        "win_title": "随机选择器 1", "file": "文件", "set": "设置", "help": "帮助",
        "new": "新建", "save": "保存", "save_as": "保存为…", "open_ext": "从外部打开…", "quit": "退出",
        "language": "语言", "follow": "跟随系统", "manual": "使用说明", "dlg_del": "移除选项", "about": "关于",
        "filename": "文件名：", "untitled": "(未命名)", "col_no": "#", "col_name": "选项名称", "col_prob": "概率",
        "add": "＋ 添加选项", "even": "均分概率", "hint_del": "右键编号，或左键快速双击编号，删除该行",
        "total": "总概率 %(s)s", "draw": "抽取", "draw_multi": "抽取多项",
        "ask_del": "确定删除第 %(s)s 个选项「%(n)s」？", "ask_del_blank": "确定删除第 %(s)s 个空选项？",
        "picked_n": "共抽到 %(s)s 项", "again": "再抽一次", "again_n": "再抽 %(s)s 次",
        "close": "关闭", "empty": "(空)",
        "qty_title": "抽取数量", "qty_label": "抽取数量：", "start": "开始抽取", "qty_dedup": "开启去重",
        "qty_tip": "常用：", "qty_bad": "数量必须是 1 以上的整数", "qty_over": "去重上限为 %(s)s 个",
        "no_weight": "没有可抽的选项（概率都是 0）", "over100": "总概率超过 100，抽不动",
        "no_name_even": "没有带名称的选项可均分",
        "confirm_save": "确定保存为「%(n)s」？", "replace": "已存在同名配置，要替换吗？",
        "save_ok": "已保存", "load_fail": "读不出来，这不是本程序的配置文件",
        "open_folder": "打开所在文件夹", "delete": "删除", "rename": "重命名", "files": "文件列表",
        "no_select": "请先选择一个文件", "ask_del_file": "确定删除「%(n)s」？",
        "prob_int": "概率只能是整数，小数已拒收", "discard": "放弃当前未保存的内容？",
        "unsaved_quit": "还有没保存的内容，确定退出？", "picked": "抽取结果：",
        "replace_many": "载入「%(n)s」将替换当前已填写的 %(s)s 行选项，是否替换？", "src_prefix": "源码：",
    },
"zh-TW": {
        "win_title": "隨機選擇器 1", "file": "檔案", "set": "設定", "help": "說明",
        "new": "新增", "save": "儲存", "save_as": "另存新檔…", "open_ext": "從外部開啟…", "quit": "結束",
        "language": "語言", "follow": "跟隨系統", "manual": "使用說明", "dlg_del": "移除選項", "about": "關於",
        "filename": "檔案名稱：", "untitled": "(未命名)", "col_no": "#", "col_name": "選項名稱", "col_prob": "機率",
        "add": "＋ 新增選項", "even": "平均分配機率", "hint_del": "在編號上按右鍵，或快速按兩下編號，即可刪除該列",
        "total": "總機率 %(s)s", "draw": "抽出", "draw_multi": "抽出多項",
        "ask_del": "確定要刪除第 %(s)s 個選項「%(n)s」嗎？", "ask_del_blank": "確定要刪除第 %(s)s 個空白選項嗎？",
        "picked_n": "共抽出 %(s)s 項", "again": "再抽一次", "again_n": "再抽 %(s)s 次",
        "close": "關閉", "empty": "(空白)",
        "qty_title": "抽出數量", "qty_label": "抽出數量：", "start": "開始抽出", "qty_dedup": "不重複抽取",
        "qty_tip": "常用：", "qty_bad": "數量必須是 1 以上的整數", "qty_over": "不重複上限為 %(s)s 個",
        "no_weight": "沒有可抽出的選項（機率全為 0）", "over100": "總機率超過 100，無法抽出",
        "no_name_even": "沒有具名的選項可供平均分配",
        "confirm_save": "確定要另存為「%(n)s」嗎？", "replace": "已有同名設定，要覆寫嗎？",
        "save_ok": "已儲存", "load_fail": "無法讀取，這不是本程式的設定檔",
        "open_folder": "開啟所在資料夾", "delete": "刪除", "rename": "重新命名", "files": "檔案清單",
        "no_select": "請先選取一個檔案", "ask_del_file": "確定要刪除「%(n)s」嗎？",
        "prob_int": "機率只能輸入整數，小數不予接受", "discard": "放棄目前未儲存的內容？",
        "unsaved_quit": "還有未儲存的內容，確定結束？", "picked": "抽取結果：",
        "replace_many": "載入「%(n)s」將取代目前已填的 %(s)s 列選項，要取代嗎？", "src_prefix": "原始碼：",
    },
"zh-HK": {
        "win_title": "隨機抽選器 1", "file": "檔案", "set": "設定", "help": "說明",
        "new": "新增", "save": "儲存", "save_as": "另存新檔…", "open_ext": "從外部開啟…", "quit": "結束",
        "language": "語言", "follow": "跟隨系統", "manual": "使用說明", "dlg_del": "移除選項", "about": "關於",
        "filename": "檔案名稱：", "untitled": "(未命名)", "col_no": "#", "col_name": "選項名稱", "col_prob": "概率",
        "add": "＋ 新增選項", "even": "平均分配概率", "hint_del": "在編號上按右鍵，或快速雙擊編號，即可刪除該行",
        "total": "總概率 %(s)s", "draw": "抽取", "draw_multi": "抽取多項",
        "ask_del": "確定刪除第 %(s)s 個選項「%(n)s」？", "ask_del_blank": "確定刪除第 %(s)s 個空白選項？",
        "picked_n": "共抽到 %(s)s 項", "again": "再抽一次", "again_n": "再抽 %(s)s 次",
        "close": "關閉", "empty": "(空)",
        "qty_title": "抽取數量", "qty_label": "抽取數量：", "start": "開始抽取", "qty_dedup": "不重複抽取",
        "qty_tip": "常用：", "qty_bad": "數量必須為 1 以上的整數", "qty_over": "不重複上限為 %(s)s 個",
        "no_weight": "沒有可抽取的選項（概率全為 0）", "over100": "總概率超過 100，無法抽取",
        "no_name_even": "沒有具名的選項可平均分配",
        "confirm_save": "確定儲存為「%(n)s」？", "replace": "已有同名設定，要覆蓋嗎？",
        "save_ok": "已儲存", "load_fail": "讀取失敗，這不是本程式的設定檔",
        "open_folder": "開啟所在資料夾", "delete": "刪除", "rename": "重新命名", "files": "檔案清單",
        "no_select": "請先選擇一個檔案", "ask_del_file": "確定刪除「%(n)s」？",
        "prob_int": "概率只可以是整數，不接受小數", "discard": "放棄目前未儲存的內容？",
        "unsaved_quit": "還有未儲存的內容，確定退出？", "picked": "抽取結果：",
        "replace_many": "載入「%(n)s」將取代目前已填的 %(s)s 行選項，要取代嗎？", "src_prefix": "源碼：",
    },
"zh-MO": {
        "win_title": "隨機選擇器 1", "file": "檔案", "set": "設定", "help": "說明",
        "new": "新建", "save": "儲存", "save_as": "另存為…", "open_ext": "從外部開啟…", "quit": "退出",
        "language": "語言", "follow": "跟隨系統", "manual": "使用說明", "dlg_del": "移除選項", "about": "關於",
        "filename": "檔案名稱：", "untitled": "(未命名)", "col_no": "#", "col_name": "選項名稱", "col_prob": "概率",
        "add": "＋ 新增選項", "even": "均分概率", "hint_del": "右鍵點擊編號，或左鍵快速雙擊編號，刪除該行",
        "total": "總概率 %(s)s", "draw": "抽取", "draw_multi": "抽取多項",
        "ask_del": "確定刪除第 %(s)s 個選項「%(n)s」？", "ask_del_blank": "確定刪除第 %(s)s 個空選項？",
        "picked_n": "共抽到 %(s)s 項", "again": "再抽一次", "again_n": "再抽 %(s)s 次",
        "close": "關閉", "empty": "(空)",
        "qty_title": "抽取數量", "qty_label": "抽取數量：", "start": "開始抽取", "qty_dedup": "開啟去重",
        "qty_tip": "常用：", "qty_bad": "數量必須是 1 以上的整數", "qty_over": "去重上限為 %(s)s 個",
        "no_weight": "沒有可抽取的選項（概率均為 0）", "over100": "總概率超過 100，無法抽取",
        "no_name_even": "沒有帶名稱的選項可均分",
        "confirm_save": "確定儲存為「%(n)s」？", "replace": "已存在同名設定，要替換嗎？",
        "save_ok": "已儲存", "load_fail": "無法讀取，這不是本程式的設定檔",
        "open_folder": "開啟所在文件夾", "delete": "刪除", "rename": "重新命名", "files": "檔案列表",
        "no_select": "請先選擇一個檔案", "ask_del_file": "確定刪除「%(n)s」？",
        "prob_int": "概率只能為整數，小數不予接受", "discard": "放棄當前未儲存的內容？",
        "unsaved_quit": "還有沒儲存的內容，確定退出？", "picked": "抽取結果：",
        "replace_many": "載入「%(n)s」將替換當前已填寫的 %(s)s 行選項，是否替換？", "src_prefix": "源碼：",
    },
"ne-KO": {
        "win_title": "随机抽签机 1", "file": "卷宗喵", "set": "调教喵", "help": "救命喵",
        "new": "凭空造物喵", "save": "封印起来喵", "save_as": "换个名字封印喵…", "open_ext": "从异世界拽进来喵…", "quit": "猫猫溜了喵～",
        "language": "喵言喵语", "follow": "跟着系统大人走喵", "manual": "猫猫圣经喵", "dlg_del": "献祭这个选项喵", "about": "关于这只猫猫",
        "filename": "卷宗名叫喵：", "untitled": "(无名之辈喵)", "col_no": "序", "col_name": "选项真名喵", "col_prob": "天命权重喵",
        "add": "＋ 再塞一个选项喵", "even": "众生平等喵", "hint_del": "右键戳编号，或者左键疯狂戳编号，这一行就会被猫猫吃掉喵！",
        "total": "天命总和 %(s)s 喵呜", "draw": "抽一发喵！", "draw_multi": "抽一大把喵！！",
        "ask_del": "主人真的要抹掉第 %(s)s 个选项「%(n)s」喵？！它就要消失了喵……", "ask_del_blank": "主人真的要抹掉第 %(s)s 个空荡荡的选项喵？",
        "picked_n": "一口气抽到 %(s)s 项喵！", "again": "再来一发喵～", "again_n": "再来 %(s)s 发喵～",
        "close": "退下", "empty": "(一片虚无喵…)",
        "qty_title": "要抽几发喵", "qty_label": "抽几发喵：", "start": "开抽喵！", "qty_dedup": "不许重复喵",
        "qty_tip": "顺手就抽喵：", "qty_bad": "数量得是 1 以上的整数喵！小数会炸毛的喵！", "qty_over": "去重的天花板是 %(s)s 个喵～",
        "no_weight": "一个能抽的都没有喵……", "over100": "天命总和破 100 了喵！抽不动了喵呜",
        "no_name_even": "没有带名字的选项可以均分喵……孤零零的喵",
        "confirm_save": "主人确定要把这卷宗封印成「%(n)s」喵？", "replace": "已经有同名卷宗了喵！要把它吞掉吗喵？",
        "save_ok": "封印完毕喵～", "load_fail": "读不出来喵…这根本不是猫猫的卷宗喵QAQ",
        "open_folder": "打开猫窝喵", "delete": "销毁喵", "rename": "赐个新名喵", "files": "卷宗一览喵",
        "no_select": "先挑一卷喵！空着手怎么抽喵", "ask_del_file": "主人确定要销毁「%(n)s」喵？！再也回不来了喵……",
        "prob_int": "权重只能是整数喵！", "meow": "喵喵喵喵喵！", "discard": "主人填好的还没封印就要丢掉喵？",
        "unsaved_quit": "还有没封印的卷宗喵，真的要溜了吗喵？", "picked": "抽到的是……",
        "replace_many": "把「%(n)s」拽进来，主人已填好的 %(s)s 行就要被吃掉喵！真的换掉吗喵？", "src_prefix": "猫窝源头喵：",
    },
"ja-JP": {
        "win_title": "ランダムピッカー 1", "file": "ファイル", "set": "設定", "help": "ヘルプ",
        "new": "新規", "save": "保存", "save_as": "名前を付けて保存…", "open_ext": "外部から開く…", "quit": "終了",
        "language": "言語", "follow": "システムに従う", "manual": "使い方", "dlg_del": "削除の確認", "about": "バージョン情報",
        "filename": "ファイル名：", "untitled": "(無題)", "col_no": "#", "col_name": "選択肢", "col_prob": "確率",
        "add": "＋ 選択肢を追加", "even": "等分する", "hint_del": "番号を右クリック、または素早く2回クリックで削除",
        "total": "合計 %(s)s", "draw": "抽選", "draw_multi": "複数抽選",
        "ask_del": "%(s)s 番目の選択肢「%(n)s」を削除しますか？", "ask_del_blank": "%(s)s 番目の空行を削除しますか？",
        "picked_n": "%(s)s 件当たり", "again": "もう一度", "again_n": "あと %(s)s 回",
        "close": "閉じる", "empty": "(空)",
        "qty_title": "抽選回数", "qty_label": "回数：", "start": "抽選開始", "qty_dedup": "重複なし",
        "qty_tip": "よく使う：", "qty_bad": "回数は 1 以上の整数で", "qty_over": "重複なしの上限は %(s)s 件",
        "no_weight": "抽選できる選択肢がありません", "over100": "合計が 100 を超えています",
        "no_name_even": "名前付きの選択肢がありません",
        "confirm_save": "「%(n)s」として保存しますか？", "replace": "同名の設定があります。上書きしますか？",
        "save_ok": "保存しました", "load_fail": "読み込めません。このプログラムの設定ファイルではありません",
        "open_folder": "フォルダを開く", "delete": "削除", "rename": "名前変更", "files": "ファイル一覧",
        "no_select": "先にファイルを選んでください", "ask_del_file": "「%(n)s」を削除しますか？",
        "prob_int": "整数のみ入力できます", "discard": "未保存の内容を破棄しますか？",
        "unsaved_quit": "未保存の内容があります。終了しますか？", "picked": "抽選結果：",
        "replace_many": "「%(n)s」を読み込むと入力済みの %(s)s 行が置き換わります。よろしいですか？", "src_prefix": "ソース：",
    },
"ko-KR": {
"win_title":"랜덤 피커 1","file":"파일","set":"설정","help":"도움말",
"new":"새로 만들기","save":"저장","save_as":"다른 이름으로 저장…","open_ext":"외부에서 열기…","quit":"끝내기",
"language":"언어","follow":"시스템 설정 따름","manual":"사용 설명서","dlg_del":"삭제 확인", "about":"정보",
"filename":"파일 이름: ","untitled":"(제목 없음)","col_no":"#","col_name":"항목","col_prob":"확률",
"add":"＋ 항목 추가","even":"균등 분배","hint_del":"번호를 우클릭하거나 빠르게 두 번 클릭하면 삭제",
"total":"확률 합계 %(s)s","draw":"추첨","draw_multi":"여러 개 추첨",
"ask_del":"%(s)s번 항목「%(n)s」을(를) 삭제할까요?","ask_del_blank":"%(s)s번 빈 줄을 삭제할까요?",
"picked":"추첨 결과: ","picked_n":"%(s)s개 당첨","again":"다시 뽑기","again_n":"%(s)s번 더",
"close":"닫기","empty":"(빈칸)",
"qty_title":"추첨 횟수","qty_label":"횟수: ","start":"시작","qty_dedup":"중복 없음",
"qty_tip":"자주 쓰는 값: ","qty_bad":"횟수는 1 이상의 정수여야 합니다","qty_over":"중복 없을 때 최대 %(s)s개",
"no_weight":"뽑을 항목이 없습니다","over100":"합계가 100을 넘었습니다",
"no_name_even":"이름이 있는 항목이 없습니다",
"confirm_save":"「%(n)s」(으)로 저장할까요?","replace":"같은 이름이 있습니다. 덮어쓸까요?",
"save_ok":"저장됨","load_fail":"읽을 수 없습니다. 이 프로그램의 설정 파일이 아닙니다",
"open_folder":"폴더 열기","delete":"삭제","rename":"이름 바꾸기","files":"파일 목록",
"no_select":"먼저 파일을 선택하세요","ask_del_file":"「%(n)s」을(를) 삭제할까요?",
"prob_int":"정수만 입력 가능합니다","discard":"저장하지 않은 내용을 버릴까요?","unsaved_quit":"저장하지 않은 내용이 있습니다. 종료할까요?","replace_many":"「%(n)s」을(를) 불러오면 입력한 %(s)s줄이 바뀝니다. 계속할까요?","src_prefix":"소스: ",
},
"es-ES": {
"win_title":"Random Picker 1","file":"Archivo","set":"Ajustes","help":"Ayuda",
"new":"Nuevo","save":"Guardar","save_as":"Guardar como…","open_ext":"Abrir desde archivo…","quit":"Salir",
"language":"Idioma","follow":"Seguir el sistema","manual":"Guía de uso","dlg_del":"Quitar opción", "about":"Acerca de",
"filename":"Archivo: ","untitled":"(sin título)","col_no":"#","col_name":"Opción","col_prob":"Prob.",
"add":"+ Añadir opción","even":"Repartir igual","hint_del":"Clic derecho en el número, o doble clic rápido, para borrar",
"total":"Total %(s)s","draw":"Sortear","draw_multi":"Sortear varios",
"ask_del":"¿Eliminar la opción %(s)s 「%(n)s」?","ask_del_blank":"¿Eliminar la opción vacía %(s)s?",
"picked":"Resultado: ","picked_n":"%(s)s seleccionados","again":"Otra vez","again_n":"%(s)s más",
"close":"Cerrar","empty":"(vacío)",
"qty_title":"Cantidad","qty_label":"Cantidad: ","start":"Empezar","qty_dedup":"Sin repetir",
"qty_tip":"Comunes: ","qty_bad":"La cantidad debe ser un número entero mayor o igual que 1","qty_over":"Máximo %(s)s sin repetir",
"no_weight":"Nada que sortear (todas las probabilidades son 0)","over100":"El total supera 100",
"no_name_even":"No hay opciones con nombre",
"confirm_save":"¿Guardar como 「%(n)s」?","replace":"Ya existe una configuración con ese nombre. ¿Reemplazar?",
"save_ok":"Guardado","load_fail":"No se puede leer. No es un archivo de este programa",
"open_folder":"Abrir carpeta","delete":"Eliminar","rename":"Renombrar","files":"Lista de archivos",
"no_select":"Selecciona un archivo primero","ask_del_file":"¿Eliminar 「%(n)s」?",
"prob_int":"Solo se admiten enteros","discard":"¿Descartar los cambios sin guardar?","unsaved_quit":"Hay cambios sin guardar. ¿Salir igualmente?","replace_many":"Al cargar 「%(n)s」 se reemplazarán %(s)s filas. ¿Continuar?","src_prefix":"Código: ",
},
"pt-BR": {
"win_title":"Random Picker 1","file":"Arquivo","set":"Configurações","help":"Ajuda",
"new":"Novo","save":"Salvar","save_as":"Salvar como…","open_ext":"Abrir de arquivo…","quit":"Sair",
"language":"Idioma","follow":"Seguir o sistema","manual":"Guia de uso","dlg_del":"Remover opção", "about":"Sobre",
"filename":"Arquivo: ","untitled":"(sem título)","col_no":"#","col_name":"Opção","col_prob":"Prob.",
"add":"+ Adicionar opção","even":"Dividir igual","hint_del":"Clique direito no número, ou dois cliques rápidos, para excluir",
"total":"Total %(s)s","draw":"Sortear","draw_multi":"Sortear vários",
"ask_del":"Excluir a opção %(s)s 「%(n)s」?","ask_del_blank":"Excluir a opção vazia %(s)s?",
"picked":"Resultado: ","picked_n":"%(s)s sorteados","again":"De novo","again_n":"Mais %(s)s",
"close":"Fechar","empty":"(vazio)",
"qty_title":"Quantidade","qty_label":"Qtd.: ","start":"Iniciar","qty_dedup":"Sem repetir",
"qty_tip":"Comuns: ","qty_bad":"A quantidade deve ser um número inteiro maior ou igual a 1","qty_over":"Máximo %(s)s sem repetir",
"no_weight":"Nada para sortear (todas as probabilidades são 0)","over100":"O total passa de 100",
"no_name_even":"Não há opções com nome",
"confirm_save":"Salvar como 「%(n)s」?","replace":"Já existe uma configuração com esse nome. Substituir?",
"save_ok":"Salvo","load_fail":"Não foi possível ler. Não é um arquivo deste programa",
"open_folder":"Abrir pasta","delete":"Excluir","rename":"Renomear","files":"Lista de arquivos",
"no_select":"Selecione um arquivo primeiro","ask_del_file":"Excluir 「%(n)s」?",
"prob_int":"Apenas números inteiros","discard":"Descartar as alterações não salvas?","unsaved_quit":"Há alterações não salvas. Sair mesmo assim?","replace_many":"Ao carregar 「%(n)s」, %(s)s linhas preenchidas serão substituídas. Continuar?","src_prefix":"Código: ",
},
"ru-RU": {
"win_title":"Random Picker 1","file":"Файл","set":"Настройки","help":"Справка",
"new":"Создать","save":"Сохранить","save_as":"Сохранить как…","open_ext":"Открыть из файла…","quit":"Выход",
"language":"Язык","follow":"Как в системе","manual":"Руководство","dlg_del":"Удалить вариант", "about":"О программе",
"filename":"Файл: ","untitled":"(без имени)","col_no":"#","col_name":"Вариант","col_prob":"Вер.",
"add":"＋ Добавить вариант","even":"Поровну","hint_del":"Правый клик по номеру или быстрый двойной клик — удалить",
"total":"Сумма вероятностей %(s)s","draw":"Выбрать","draw_multi":"Выбрать несколько",
"ask_del":"Удалить вариант %(s)s 「%(n)s」?","ask_del_blank":"Удалить пустую строку %(s)s?",
"picked":"Результат: ","picked_n":"Выпало вариантов: %(s)s","again":"Ещё раз","again_n":"Ещё %(s)s",
"close":"Закрыть","empty":"(пусто)",
"qty_title":"Сколько раз","qty_label":"Количество: ","start":"Начать","qty_dedup":"Без повторов",
"qty_tip":"Часто: ","qty_bad":"Количество должно быть целым числом не меньше 1","qty_over":"Максимум %(s)s без повторов",
"no_weight":"Нечего выбирать (все вероятности 0)","over100":"Итого больше 100",
"no_name_even":"Нет вариантов с именем",
"confirm_save":"Сохранить как 「%(n)s」?","replace":"Уже есть конфиг с таким именем. Заменить?",
"save_ok":"Сохранено","load_fail":"Не читается. Это не конфиг этой программы",
"open_folder":"Открыть папку","delete":"Удалить","rename":"Переименовать","files":"Список файлов",
"no_select":"Сначала выберите файл","ask_del_file":"Удалить 「%(n)s」?",
"prob_int":"Только целые числа","discard":"Отменить несохранённые изменения?","unsaved_quit":"Есть несохранённые изменения. Всё равно выйти?","replace_many":"При загрузке 「%(n)s」 будет заменено %(s)s заполненных строк. Продолжить?","src_prefix":"Исходник: ",
},
}

def tr(key, lang, **kw):
    d = T.get(lang) or T.get(FALLBACK)
    s = d.get(key)
    if s is None:
        s = T[FALLBACK].get(key, key)
    if not kw:
        return s
    try:
        if re.search(r"%\([A-Za-z_]*\)s", s):
            return s % kw
        vals = [kw[k] for k in sorted(kw)]
        return s % tuple(vals)
    except Exception:
        return s


def win_title(lang):
    return tr("win_title", lang)


# ---------------------------------------------------------------- 系统语言
_LCID = {
    0x0804: "zh-CN", 0x1004: "zh-CN", 0x0404: "zh-TW", 0x0C04: "zh-HK", 0x1404: "zh-MO",
    0x0409: "en-US", 0x0809: "en-US", 0x0C09: "en-US", 0x1009: "en-US", 0x1409: "en-US",
    0x0411: "ja-JP", 0x0412: "ko-KR", 0x0C0A: "es-ES", 0x0416: "pt-BR", 0x0419: "ru-RU",
}
_NAME = {
    "zh_cn": "zh-CN", "zh_hans": "zh-CN", "zh_sg": "zh-CN",
    "zh_tw": "zh-TW", "zh_hant_tw": "zh-TW",
    "zh_hk": "zh-HK", "zh_hant_hk": "zh-HK",
    "zh_mo": "zh-MO", "zh_hant_mo": "zh-MO",
    "ja": "ja-JP", "ko": "ko-KR", "es": "es-ES", "pt_br": "pt-BR", "pt": "pt-BR", "ru": "ru-RU",
}


def _map_name(raw):
    if not raw:
        return None
    s = raw.strip().lower().replace("-", "_").replace(".utf8", "").replace(".utf_8", "")
    s = s.split("@")[0]
    if s in _NAME:
        return _NAME[s]
    parts = s.split("_")
    for i in range(len(parts), 0, -1):
        k = "_".join(parts[:i])
        if k in _NAME:
            return _NAME[k]
    return None


def detect_system_lang():
    global SYS_LANG_DEBUG
    SYS_LANG_DEBUG = []
    cands = []
    if sys.platform == "win32":
        try:
            import ctypes
            k = ctypes.windll.kernel32
            for fn, arg in (("GetThreadUILanguage", None), ("GetUserDefaultUILanguage", None),
                            ("GetSystemDefaultUILanguage", None)):
                try:
                    f = getattr(k, fn)
                    v = f() if arg is None else f(arg)
                    cands.append(str(hex(v & 0xFFFF)))
                    if (v & 0xFFFF) in _LCID:
                        SYS_LANG_DEBUG.append("%s -> %s" % (fn, _LCID[v & 0xFFFF]))
                        return _LCID[v & 0xFFFF]
                except Exception as e:
                    SYS_LANG_DEBUG.append("%s fail %s" % (fn, e))
        except Exception as e:
            SYS_LANG_DEBUG.append("ctypes fail %s" % e)
    for env in ("LC_ALL", "LANGUAGE", "LANG", "LC_MESSAGES"):
        v = os.environ.get(env)
        if v:
            cands.append(v)
            m = _map_name(v)
            if m:
                SYS_LANG_DEBUG.append("%s -> %s" % (env, m))
                return m
    SYS_LANG_DEBUG.append("candidates=%r -> fallback %s" % (cands, FALLBACK))
    return FALLBACK


SYS_LANG = detect_system_lang()


def eff_lang(lang):
    if lang in (None, "", "system"):
        return SYS_LANG
    if lang == BLANK_CODE:
        return BLANK_CODE
    return lang if lang in T else FALLBACK


# ---------------------------------------------------------------- 路径
def data_dir():
    base = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), ".config")
    return os.path.join(base, "fmcn5699", "cq")


DIR = data_dir()
SJ_DIR = os.path.join(DIR, "sj")
FMCN = os.path.join(DIR, "fmcn5699.json")
UI_FILE = os.path.join(DIR, "rp_ui.json")


def ensure_dirs():
    try:
        os.makedirs(SJ_DIR, exist_ok=True)
    except Exception:
        pass


def _fwd(p):
    """路径统一用正斜杠存，JSON 里不出现双反斜杠"""
    try:
        return os.path.abspath(p).replace(os.sep, "/")
    except Exception:
        return str(p).replace("\\", "/")


TS_FORMAT = "%Y-%m-%dT%H:%M:%S"
TS_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$")


def _parse_ts(s):
    """只认标准的 YYYY-MM-DDTHH:MM:SS；任何非标准写法一律判为异常"""
    if not isinstance(s, str) or not TS_PATTERN.match(s.strip()):
        return None
    try:
        return time.strptime(s.strip(), TS_FORMAT)
    except Exception:
        return None


def _valid_m(old_m, t_now, t_struct):
    """m 必须是标准时间格式，且不得晚于 t；否则视为异常"""
    st = _parse_ts(old_m)
    if st is None:
        return False, t_now
    try:
        if st > t_struct:
            return False, t_now
    except Exception:
        return False, t_now
    return True, old_m.strip()


def read_fmcn():
    """读旧记录，读不出来就返回空字典"""
    try:
        with open(FMCN, "r", encoding="utf-8") as f:
            v = json.load(f)
        if isinstance(v, dict):
            return v
    except Exception:
        pass
    return {}


def write_fmcn():
    """本次打开只把 c 加 1（进程内重复调用不再累加）；
    m 若是非标准时间格式或晚于 t，一律重置为当前 t。锁死 5 个键，UTF-8 原子写。"""
    ensure_dirs()
    if getattr(write_fmcn, "_done", False):
        return _fmcn_data()
    write_fmcn._done = True

    old = read_fmcn()
    t_struct = time.localtime()
    now = time.strftime(TS_FORMAT, t_struct)
    try:
        cnt = int(old.get("c", 0)) + 1
    except Exception:
        cnt = 1
    ok_m, m_val = _valid_m(old.get("m"), now, t_struct)
    if not ok_m and old.get("m") not in (None, ""):
        SYS_LANG_DEBUG.append("fmcn m reset: %r -> %s" % (old.get("m"), now))
    data = {
        "t": now,
        "v": APP_EN,
        "s": _fwd(sys.argv[0] if sys.argv else os.path.abspath(__file__)),
        "m": m_val,
        "c": cnt,
    }
    tmp = FMCN + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, FMCN)
    except Exception:
        try:
            with open(FMCN, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
    return data


def _fmcn_data():
    return read_fmcn()


def load_ui():
    try:
        with open(UI_FILE, "r", encoding="utf-8") as f:
            v = json.load(f)
        if isinstance(v, dict):
            return v
    except Exception:
        pass
    return {}


def save_ui(d):
    ensure_dirs()
    tmp = UI_FILE + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
        os.replace(tmp, UI_FILE)
    except Exception:
        pass


# ---------------------------------------------------------------- 配置读写
def cfg_path(name):
    n = os.path.basename(str(name or "")).strip()
    n = n.replace("/", "_").replace("\\", "_")
    if not n:
        n = "untitled"
    if not n.lower().endswith(".json"):
        n += ".json"
    return os.path.join(SJ_DIR, n)


def clean_items(items):
    """概率一律非负整数；空行原样保留；旧版乱七八糟的字段一律不认"""
    out = []
    for it in (items or []):
        if isinstance(it, dict):
            nm = it.get("name")
            p = it.get("prob", it.get("p", 0))
        else:
            nm, p = "", 0
        try:
            p = int(round(float(p)))
        except Exception:
            p = 0
        if p < 0:
            p = 0
        out.append({"name": "" if nm is None else str(nm), "prob": p})
    return out


def save_cfg(name, items, default_name=None):
    ensure_dirs()
    p = cfg_path(name or default_name or "untitled")
    data = {"name": os.path.basename(p)[:-5], "items": clean_items(items)}
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, p)
    return p


def load_cfg(path):
    raw = b""
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except Exception:
        raise ValueError("bad format")
    txt = None
    for enc in ("utf-8-sig", "utf-16", "mbcs"):
        try:
            txt = raw.decode(enc)
            break
        except Exception:
            continue
    if txt is None:
        txt = raw.decode("utf-8", "ignore")
    txt = txt.replace("\r\n", "\n").replace("\r", "\n").strip()
    base = os.path.basename(path)
    if base.lower().endswith(".json"):
        base = base[:-5]
    if not txt:
        return base, [{"name": "", "prob": 0} for _ in range(3)]
    try:
        v = json.loads(txt)
    except Exception:
        v = None
    if isinstance(v, list):
        v = {"items": v}
    if isinstance(v, dict):
        its = None
        for k in ("items", "options", "opts", "list", "data"):
            if isinstance(v.get(k), list):
                its = v[k]
                break
    else:
        its = None
    if its is None:
        return base, [{"name": "", "prob": 0} for _ in range(3)]
    nm = v.get("name") or v.get("title") or v.get("filename") or base
    out = []
    for it in its:
        if isinstance(it, dict):
            out.append({"name": it.get("name", it.get("title", "")), "prob": it.get("prob", it.get("p", 0))})
        elif isinstance(it, (list, tuple)) and it:
            out.append({"name": it[0], "prob": it[1] if len(it) > 1 else 0})
        else:
            out.append({"name": str(it), "prob": 0})
    return str(nm), clean_items(out)
def list_cfgs():
    ensure_dirs()
    try:
        fs = [x for x in os.listdir(SJ_DIR) if x.lower().endswith(".json")]
    except Exception:
        return []
    return sorted(fs, key=lambda s: s.lower())


# ---------------------------------------------------------------- 窗口小工具
def enable_dpi():
    if sys.platform == "win32":
        try:
            import ctypes
            try:
                ctypes.windll.shcore.SetProcessDpiAwareness(1)
            except Exception:
                try:
                    ctypes.windll.user32.SetProcessDPIAware()
                except Exception:
                    pass
        except Exception:
            pass


def center(win, parent, w=None, h=None, pad_parent=True):
    """居中：给了 w/h 就定尺寸；默认挂在父窗正中间"""
    win.update_idletasks()
    if w and h:
        if parent is not None:
            try:
                px, py = parent.winfo_rootx(), parent.winfo_rooty()
                pw, ph = parent.winfo_width(), parent.winfo_height()
                x, y = px + (pw - w) // 2, py + (ph - h) // 2
            except Exception:
                px = py = pw = ph = None
        else:
            px = py = pw = ph = None
        if not (w and h and parent is not None and pw and ph):
            sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
            x, y = (sw - w) // 2, (sh - h) // 2
        x = max(0, min(x, win.winfo_screenwidth() - w))
        y = max(0, min(y, win.winfo_screenheight() - h))
        win.geometry("%dx%d+%d+%d" % (w, h, x, y))
        return
    if parent is not None and pad_parent:
        try:
            px, py = parent.winfo_rootx(), parent.winfo_rooty()
            pw, ph = parent.winfo_width(), parent.winfo_height()
            ww, wh = win.winfo_width(), win.winfo_height()
            win.geometry("+%d+%d" % (px + (pw - ww) // 2, py + (ph - wh) // 2))
            return
        except Exception:
            pass
    sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
    ww, wh = win.winfo_width(), win.winfo_height()
    win.geometry("+%d+%d" % ((sw - ww) // 2, (sh - wh) // 2))


def plain_window(win, parent, w=None, h=None):
    """统一：无图标、不缩放、居中、抢焦点、Esc 关闭"""
    try:
        win.iconbitmap("")
    except Exception:
        pass
    try:
        win.resizable(False, False)
    except Exception:
        pass
    win.transient(parent)
    center(win, parent, w, h)
    win.bind("<Escape>", lambda e: win.destroy())
    for ms in (10, 60, 160):
        try:
            win.after(ms, lambda: _grab(win))
        except Exception:
            pass


def _grab(win):
    try:
        if win.winfo_exists():
            win.lift()
            win.attributes("-topmost", True)
            win.after(50, lambda: win.attributes("-topmost", False))
            win.grab_set()
            win.focus_force()
    except Exception:
        pass


HOVER_DELAY = 250
CLOSE_DELAY = 250
POLL = 120


# ---------------------------------------------------------------- 主程序
class PickerApp:
    def __init__(self, root):
        self.root = root
        ui = load_ui()
        self.lang = ui.get("lang", "system")
        self.multi_count = str(ui.get("multi_count", "10"))
        self.multi_dedup = bool(ui.get("multi_dedup", False))
        self.items = [{"name": "", "prob": 0} for _ in range(3)]
        self.cur_file = None
        self.dirty = False
        self.rows = []
        self._last_click = {}
        self._menu_slots = {}
        self._menu_by_label = {}
        self._hover_after = None
        self._close_after = None
        self._open_menu = None
        self._menubar = None

        try:
            self.root.iconbitmap("")
        except Exception:
            pass
        self.root.title(win_title(self.eff))
        geo = ui.get("geom")
        if geo:
            try:
                self.root.geometry(str(geo))
            except Exception:
                pass
        else:
            center(self.root, None, 520, 620, pad_parent=False)
        self.root.minsize(420, 460)

        self._build_menu()
        self._build_body()
        self._refresh_rows()
        self._mark_dirty(False)

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self._poll_menu_mouse()
        write_fmcn()

    # ------------------------------------------------------------ 语言
    @property
    def eff(self):
        return eff_lang(self.lang)

    def t(self, k, **kw):
        return tr(k, self.eff, **kw)

    def set_lang(self, code):
        self.lang = code
        save_ui({"lang": self.lang, "multi_count": self.multi_count,
                 "multi_dedup": self.multi_dedup, "geom": self.root.geometry()})
        self.root.title(win_title(self.eff))
        self._build_menu()
        self._rebuild_body_text()

    # ------------------------------------------------------------ 菜单
    def _build_menu(self):
        try:
            self._menubar.destroy()
        except Exception:
            pass
        self._menu_by_label = {}
        self._menubar = tk.Menu(self.root)
        self.root.config(menu=self._menubar)
        L = self.eff

        m_file = tk.Menu(self._menubar, tearoff=False)
        self._file_menu = m_file
        self._file_slots = []
        for key, cmd in (("new", self.new_cfg), ("save", self.save_cfg),
                         ("save_as", self.save_as_cfg), ("open_ext", self.open_ext),
                         ("quit", self.on_close)):
            m_file.add_command(label=tr(key, L), command=cmd)
            self._file_slots.append((key, len(self._file_slots)))
        m_file.add_separator()
        m_file.add_command(label=tr("files", L), command=self.open_file_list)
        self._file_slots.append(("files", len(self._file_slots)))

        m_set = tk.Menu(self._menubar, tearoff=False)
        self._set_menu = m_set
        self._lang_menu = tk.Menu(m_set, tearoff=False)
        self._lang_var = tk.StringVar(value=self.lang)
        self._lang_slots = []
        for code, _name in LANGS:
            if code == BLANK_CODE and L not in ("zh-CN", BLANK_CODE):
                continue
            self._lang_menu.add_radiobutton(
                label=self._lang_label(code), variable=self._lang_var,
                value=code, command=lambda c=code: self.set_lang(c))
            self._lang_slots.append(code)
        self._set_slots = []
        m_set.add_cascade(label=tr("language", L), menu=self._lang_menu)
        self._set_slots.append(("language", 0))

        m_help = tk.Menu(self._menubar, tearoff=False)
        self._help_menu = m_help
        self._help_slots = []
        if L == "zh-CN" or L == BLANK_CODE:
            m_help.add_command(label=tr("manual", L), command=self.show_manual)
            self._help_slots.append(("manual", len(self._help_slots)))
        m_help.add_command(label=tr("about", L), command=self.show_about)
        self._help_slots.append(("about", len(self._help_slots)))

        self._top_menus = [m_file, m_set, m_help]
        for idx, (key, menu) in enumerate((("file", m_file), ("set", m_set), ("help", m_help))):
            lbl = tr(key, L)
            self._menubar.add_cascade(label=lbl, menu=menu)
            self._menu_by_label[menu] = lbl
    def _lang_label(self, code):
        if code == "system":
            return "%s (%s)" % (tr("follow", self.eff), SYS_LANG)
        if code == BLANK_CODE:
            return dict(LANGS)[BLANK_CODE]
        return dict(LANGS)[code]

    def _bind_cascade(self, lbl, menu):
        return
    def _mk_hover(self, lbl, menu):
        def _go():
            self._post_menu(lbl, menu)
        return _go

    def _cascade_offset(self, lbl):
        try:
            for i in range(len(getattr(self, "_top_menus", []))):
                if self._menubar.entrycget(i, "label") == lbl:
                    x, y, w, h = self._menubar.entrybbox(i)
                    return x, y + h
        except Exception:
            pass
        return 0, self._menubar.winfo_height()

    def _post_menu(self, lbl, menu):
        self._cancel_close()
        try:
            x, y = self._cascade_offset(lbl)
            menu.post(self._menubar.winfo_rootx() + x, self._menubar.winfo_rooty() + y)
            self._open_menu = menu
        except Exception:
            pass

    def _menubar_motion(self, e):
        try:
            idx = self._menubar.index("@%d" % e.x)
            lbl = self._menubar.entrycget(idx, "label")
            for menu, l in self._menu_slots.items():
                if l == lbl:
                    self._cancel_close()
                    if self._hover_after:
                        try:
                            self.root.after_cancel(self._hover_after)
                        except Exception:
                            pass
                    self._hover_after = self.root.after(HOVER_DELAY, lambda m=menu, l2=lbl: self._post_menu(l2, m))
                    return
        except Exception:
            pass
        self._schedule_close()

    def _menu_opened(self, menu):
        self._open_menu = menu
        self._cancel_close()

    def _menu_closed(self):
        self._open_menu = None

    def _cancel_close(self):
        if self._close_after:
            try:
                self.root.after_cancel(self._close_after)
            except Exception:
                pass
            self._close_after = None

    def _schedule_close(self):
        self._cancel_close()
        self._close_after = self.root.after(CLOSE_DELAY, self._auto_close_menu)

    def _auto_close_menu(self):
        self._close_after = None
        m = self._open_menu
        if m is None:
            return
        try:
            x, y = self.root.winfo_pointerxy()
            mx, my = m.winfo_rootx(), m.winfo_rooty()
            mw, mh = m.winfo_width(), m.winfo_height()
            inside_menu = mx <= x <= mx + mw and my <= y <= my + mh
            bx, by = self._menubar.winfo_rootx(), self._menubar.winfo_rooty()
            inside_bar = bx <= x <= bx + self._menubar.winfo_width() and by <= y <= by + self._menubar.winfo_height() + 4
            if not inside_menu and not inside_bar:
                m.unpost()
                self._open_menu = None
        except Exception:
            try:
                m.unpost()
            except Exception:
                pass
            self._open_menu = None

    def _poll_menu_mouse(self):
        """下拉菜单是系统另开的窗口，Leave 事件经常收不到，这里用坐标兜底"""
        try:
            if self._open_menu is not None:
                x, y = self.root.winfo_pointerxy()
                m = self._open_menu
                mx, my = m.winfo_rootx(), m.winfo_rooty()
                inside = mx <= x <= mx + m.winfo_width() and my <= y <= my + m.winfo_height()
                bx, by = self._menubar.winfo_rootx(), self._menubar.winfo_rooty()
                inbar = bx <= x <= bx + self._menubar.winfo_width() and by <= y <= by + self._menubar.winfo_height() + 4
                if not inside and not inbar:
                    self._schedule_close()
                else:
                    self._cancel_close()
        except Exception:
            pass
        try:
            self.root.after(POLL, self._poll_menu_mouse)
        except Exception:
            pass

    def _rebuild_menu_text(self):
        L = self.eff
        try:
            for key, i in self._file_slots:
                self._file_menu.entryconfigure(i, label=tr(key, L))
            for key, i in self._set_slots:
                self._set_menu.entryconfigure(i, label=tr(key, L))
            for key, i in self._help_slots:
                self._help_menu.entryconfigure(i, label=tr(key, L))
            for idx, code in enumerate(self._lang_slots):
                self._lang_menu.entryconfigure(idx, label=self._lang_label(code))
            for idx, (key, menu) in enumerate((("file", self._file_menu),
                                              ("set", self._set_menu),
                                              ("help", self._help_menu))):
                self._menubar.entryconfigure(idx, label=tr(key, L))
                self._menu_by_label[menu] = tr(key, L)
        except Exception as e:
            SYS_LANG_DEBUG.append("rebuild menu: %s" % e)
    # ------------------------------------------------------------ 主体
    def _build_body(self):
        L = self.eff
        top = ttk.Frame(self.root, padding=(8, 6, 8, 2))
        top.pack(side="top", fill="x")
        ttk.Label(top, text=tr("filename", L)).pack(side="left")
        self.var_file = tk.StringVar(value=(self.cur_file or ""))
        self.lbl_file = tk.Entry(top, textvariable=self.var_file, width=24,
                                 relief="flat", font=("", 10))
        self.lbl_file.pack(side="left", padx=(4, 0))
        self.lbl_file.bind("<Return>", lambda e: self._commit_name())
        self.lbl_file.bind("<FocusOut>", lambda e: self._commit_name())

        mid = ttk.Frame(self.root, padding=(8, 4, 8, 0))
        mid.pack(side="top", fill="both", expand=True)

        self.canvas = tk.Canvas(mid, height=1, highlightthickness=0, bd=0)
        sb = ttk.Scrollbar(mid, orient="vertical", command=self.canvas.yview)
        self.inner = ttk.Frame(self.canvas)
        self._win_id = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=sb.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self.inner.bind("<Configure>", self._on_inner_cfg)
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(self._win_id, width=e.width))
        # 只在主窗里滚，子窗（使用说明等）滚不到这里
        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.canvas.bind(seq, self._on_wheel, add="+")
            self.inner.bind(seq, self._on_wheel, add="+")

        self.hdr = ttk.Frame(self.inner)
        self.hdr.pack(side="top", fill="x")
        self.hdr_no = tk.Label(self.hdr, text=tr("col_no", L), width=4, anchor="center",
                               relief="groove", bd=1)
        self.hdr_no.pack(side="left")
        self.hdr_name = tk.Label(self.hdr, text=tr("col_name", L), anchor="w",
                                 relief="groove", bd=1, padx=8)
        self.hdr_name.pack(side="left", fill="x", expand=True)
        self.hdr_prob = tk.Label(self.hdr, text=tr("col_prob", L), width=8, anchor="e",
                                 relief="groove", bd=1, padx=6)
        self.hdr_prob.pack(side="right")

        self.body = ttk.Frame(self.inner)
        self.body.pack(side="top", fill="x")

        bar = ttk.Frame(self.root, padding=(8, 6, 8, 2))
        bar.pack(side="top", fill="x")
        self.btn_add = ttk.Button(bar, text=tr("add", L), width=12, command=self.add_row)
        self.btn_add.pack(side="left")
        self.btn_even = ttk.Button(bar, text=tr("even", L), width=10, command=self.even_prob)
        self.btn_even.pack(side="left", padx=(6, 0))

        bottom = ttk.Frame(self.root, padding=(8, 2, 8, 8))
        bottom.pack(side="top", fill="x")
        # 总概率在左，抽取按钮在最右、抽取多项紧挨它左边
        self.lbl_total = ttk.Label(bottom, text=tr("total", self.eff, s=0), anchor="w")
        self.lbl_total.pack(side="left")
        self.btn_draw = ttk.Button(bottom, text=tr("draw", L), width=10, command=self.draw_one)
        self.btn_draw.pack(side="right")
        self.btn_multi = ttk.Button(bottom, text=tr("draw_multi", L), width=12, command=self.draw_multi)
        self.btn_multi.pack(side="right", padx=(0, 6))

    def _on_inner_cfg(self, _=None):
        try:
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        except Exception:
            pass

    def _on_wheel(self, e):
        # 只有鼠标真的在主窗列表上才滚；子窗里滚不带动主窗
        try:
            w = e.widget
            top = w.winfo_toplevel()
            if top is not self.root:
                return
            if getattr(e, "num", None) == 4:
                self.canvas.yview_scroll(-1, "units")
            elif getattr(e, "num", None) == 5:
                self.canvas.yview_scroll(1, "units")
            else:
                d = getattr(e, "delta", 0)
                self.canvas.yview_scroll(-1 if d > 0 else 1, "units")
        except Exception:
            pass
        return "break"

    def _rebuild_body_text(self):
        L = self.eff
        try:
            self.hdr_no.config(text=tr("col_no", L))
            self.hdr_name.config(text=tr("col_name", L))
            self.hdr_prob.config(text=tr("col_prob", L))
            self.btn_add.config(text=tr("add", L))
            self.btn_even.config(text=tr("even", L))

            self.btn_draw.config(text=tr("draw", L))
            self.btn_multi.config(text=tr("draw_multi", L))
            self.lbl_total.config(text=tr("total", L, s=self.total()))
            self.var_file.set(self.cur_file or "")
        except Exception:
            pass
        for r in self.rows:
            try:
                r["no"].config(text=str(r["idx"] + 1))
                r["no"].config(tooltip=None)
            except Exception:
                pass

    # ------------------------------------------------------------ 行
    def _refresh_rows(self):
        for r in self.rows:
            r["frame"].destroy()
        self.rows = []
        for i, it in enumerate(self.items):
            self.rows.append(self._build_row(i, it))
        self._renumber()
        self._after_rows()

    def _build_row(self, i, it):
        L = self.eff
        f = ttk.Frame(self.body)
        f.pack(side="top", fill="x")
        no = tk.Label(f, text=str(i + 1), width=4, anchor="center",
                      relief="groove", bd=1, cursor="hand2")
        no.pack(side="left")
        name = tk.Entry(f, relief="groove", bd=1, font=("", 10), justify="left")
        name.insert(0, it["name"])
        name.pack(side="left", fill="x", expand=True, ipady=2, padx=(0, 6))
        prob = tk.Entry(f, width=6, relief="groove", bd=1, font=("", 10), justify="right")
        prob.insert(0, str(it["prob"]))
        prob.pack(side="right", ipady=2)
        self._bind_prob(prob)
        rec = {"frame": f, "no": no, "name": name, "prob": prob, "idx": i,
               "var_proc": None}
        no.bind("<Button-3>", lambda e, idx=i: self.ask_delete(idx))
        no.bind("<Button-1>", lambda e, idx=i: self._no_left(idx))
        self._tip(no, tr("hint_del", L))
        name.bind("<KeyRelease>", lambda e, idx=i: self._on_name_key(idx))
        return rec

    def _bind_prob(self, prob):
        vcmd = (self.root.register(self._prob_validate), "%P")
        try:
            prob.configure(validate="key", validatecommand=vcmd)
        except Exception:
            pass
        prob.bind("<KeyRelease>", lambda e: (self._pull(), self._refresh_total()))
        for seq in ("<<Paste>>", "<<Cut>>", "<Control-v>", "<Control-V>", "<Insert>"):
            prob.bind(seq, self._reject_paste, add="+")

    def _prob_validate(self, P):
        # 只放行非负整数：小数点、负号、字母、全角一律拒收
        return P == "" or P.isdigit()

    def _reject_paste(self, e):
        try:
            txt = self.root.clipboard_get()
        except Exception:
            return "break"
        if any((not c.isdigit()) for c in txt.strip()):
            try:
                self.status(self.t("prob_int"))
            except Exception:
                pass
            return "break"
        return None

    def _tip(self, widget, text):
        state = {"id": None}

        def enter(_=None):
            state["id"] = widget.after(500, lambda: self._show_tip(widget, text))

        def leave(_=None):
            if state["id"]:
                try:
                    widget.after_cancel(state["id"])
                except Exception:
                    pass
                state["id"] = None
            self._hide_tip()

        widget.bind("<Enter>", enter, add="+")
        widget.bind("<Leave>", leave, add="+")

    def _show_tip(self, widget, text):
        try:
            self._hide_tip()
            x, y = widget.winfo_rootx(), widget.winfo_rooty() + widget.winfo_height() + 2
            t = tk.Toplevel(self.root)
            t.overrideredirect(True)
            try:
                t.iconbitmap("")
            except Exception:
                pass
            tk.Label(t, text=text, bg="#ffffe1", bd=1, relief="solid",
                     font=("", 9), padx=4, pady=2).pack()
            t.geometry("+%d+%d" % (x, y))
            self._tipwin = t
        except Exception:
            pass

    def _hide_tip(self):
        try:
            w = getattr(self, "_tipwin", None)
            if w is not None and w.winfo_exists():
                w.destroy()
            self._tipwin = None
        except Exception:
            pass

    def _no_left(self, idx):
        now = time.monotonic()
        last = self._last_click.get(idx, 0)
        self._last_click[idx] = now
        if now - last <= 0.5:
            self._last_click.pop(idx, None)
            self.ask_delete(idx)

    def _on_name_key(self, idx):
        self._pull()
        self._mark_dirty()
        # 只在“最后一行的名称被填了东西”时补一个新空行，绝不抢光标
        if idx == len(self.items) - 1 and self.items[idx]["name"].strip():
            self.items.append({"name": "", "prob": 0})
            f = self._build_row(len(self.items) - 1, self.items[-1])
            self.rows.append(f)
            self._renumber()
            self._after_rows()
            try:
                self.rows[idx]["name"].focus_set()
                self.rows[idx]["name"].icursor("end")
            except Exception:
                pass

    def _renumber(self):
        for i, r in enumerate(self.rows):
            r["idx"] = i
            try:
                r["no"].config(text=str(i + 1))
            except Exception:
                pass

    def _after_rows(self):
        self.root.after_idle(self._on_inner_cfg)
        self._refresh_total()

    def add_row(self):
        self._pull()
        self.items.append({"name": "", "prob": 0})
        r = self._build_row(len(self.items) - 1, self.items[-1])
        self.rows.append(r)
        self._renumber()
        self._after_rows()
        try:
            r["name"].focus_set()
        except Exception:
            pass
        self._mark_dirty()

    def ask_delete(self, idx):
        if idx < 0 or idx >= len(self.items):
            return
        self._pull()
        it = self.items[idx]
        L = self.eff
        if it["name"].strip():
            msg = tr("ask_del", L, s=idx + 1, n=it["name"].strip())
        else:
            msg = tr("ask_del_blank", L, s=idx + 1)
        if not messagebox.askyesno(tr("dlg_del", L) if "dlg_del" in T[L] else tr("hint_del", L).split("，")[0],
                                   msg, parent=self.root):
            return
        self.items.pop(idx)
        self._last_click = {}
        self._refresh_rows()
        self._mark_dirty()

    def even_prob(self):
        self._pull()
        named = [i for i, it in enumerate(self.items) if it["name"].strip()]
        if not named:
            messagebox.showinfo(self.t("even"), self.t("no_name_even"), parent=self.root)
            return
        n = len(named)
        base, extra = divmod(100, n)
        for it in self.items:
            it["prob"] = 0
        for k, i in enumerate(named):
            self.items[i]["prob"] = base + (1 if k < extra else 0)
        self._refresh_rows()
        self._mark_dirty()

    def _pull(self):
        for r in self.rows:
            try:
                self.items[r["idx"]]["name"] = r["name"].get()
                raw = r["prob"].get().strip()
                self.items[r["idx"]]["prob"] = int(raw) if raw.isdigit() else 0
            except Exception:
                self.items[r["idx"]]["prob"] = 0

    def total(self):
        return sum(int(it["prob"]) for it in self.items)

    def _refresh_total(self):
        if not hasattr(self, "lbl_total"):
            return
        try:
            self.lbl_total.config(text=tr("total", self.eff, s=self.total()))
        except Exception:
            pass

    def status(self, _s):
        self._refresh_total()

    def _mark_dirty(self, flag=True):
        self.dirty = flag
        self._refresh_total()

    # ------------------------------------------------------------ 抽取核心
    def _pool(self):
        pool = []
        for i, it in enumerate(self.items):
            p = int(it["prob"])
            if p > 0:
                pool.append((i, it["name"].strip() or self.t("empty"), p))
        return pool

    def _do_draw(self, count, dedup):
        self._pull()
        if self.total() > 100:
            messagebox.showwarning(self.t("draw"), self.t("over100"), parent=self.root)
            return None
        pool = self._pool()
        if not pool:
            messagebox.showinfo(self.t("draw"), self.t("no_weight"), parent=self.root)
            return None
        names = [x[1] for x in pool]
        weights = [x[2] for x in pool]
        limit = len(set(names)) if dedup else 0
        if dedup and count > limit:
            messagebox.showinfo(self.t("draw_multi"), self.t("qty_over", s=limit), parent=self.root)
            return None
        res = []
        used = set()
        guard = 0
        while len(res) < count and guard < count * 400 + 5000:
            guard += 1
            pick = random.choices(pool, weights=weights, k=1)[0][1]
            if dedup:
                if pick in used:
                    continue
                used.add(pick)
            res.append(pick)
        return res

    def draw_one(self):
        r = self._do_draw(1, False)
        if r is None:
            return
        self.show_result(r, 1, False)

    def draw_multi(self):
        self._pull()
        self._ask_qty()

    def _ask_qty(self):
        win = tk.Toplevel(self.root)
        win.title(self.t("qty_title"))
        plain_window(win, self.root, 460, 230)
        f = ttk.Frame(win, padding=(14, 12, 14, 10))
        f.pack(fill="both", expand=True)
        f.columnconfigure(1, weight=1)
        ttk.Label(f, text=self.t("qty_label")).grid(row=0, column=0, sticky="w")
        var = tk.StringVar(value=self.multi_count)
        ent = tk.Entry(f, textvariable=var, width=10, justify="right", font=("", 10))
        ent.grid(row=0, column=1, sticky="w", padx=(8, 0))
        ent.configure(validate="key",
                      validatecommand=(self.root.register(lambda P: P == "" or P.isdigit()), "%P"))
        dd = tk.BooleanVar(value=self.multi_dedup)
        chk = ttk.Checkbutton(f, text=self.t("qty_dedup"), variable=dd)
        chk.grid(row=1, column=0, columnspan=2, sticky="w", pady=(10, 0))

        preset_f = ttk.Frame(f)
        preset_f.grid(row=2, column=0, columnspan=2, sticky="w", pady=(12, 0))
        ttk.Label(preset_f, text=self.t("qty_tip")).pack(side="left")
        PRESETS = [2, 3, 5, 6, 10, 12, 16, 20]
        btns = []

        def quick(v):
            win.destroy()
            r = self._do_draw(v, dd.get())
            if r is not None:
                self.show_result(r, v, dd.get())

        for v in PRESETS:
            b = ttk.Button(preset_f, text=str(v), width=3, command=lambda vv=v: quick(vv))
            btns.append((b, v))

        def reflow():
            lim = len({x[1] for x in self._pool()}) if dd.get() else 10 ** 9
            for b, v in btns:
                if v <= lim and lim > 0:
                    b.pack(side="left", padx=2)
                else:
                    b.pack_forget()

        dd.trace_add("write", lambda *a: reflow())
        reflow()

        def ok():
            s = var.get().strip()
            if not s.isdigit() or int(s) < 1:
                messagebox.showinfo(self.t("qty_title"), self.t("qty_bad"), parent=win)
                return
            n = int(s)
            if dd.get():
                lim = len({x[1] for x in self._pool()})
                if lim == 0:
                    messagebox.showinfo(self.t("qty_title"), self.t("no_weight"), parent=win)
                    return
                if n > lim:
                    messagebox.showinfo(self.t("qty_title"), self.t("qty_over", s=lim), parent=win)
                    return
            self.multi_count = str(n)
            self.multi_dedup = bool(dd.get())
            save_ui({"lang": self.lang, "multi_count": self.multi_count,
                     "multi_dedup": self.multi_dedup, "geom": self.root.geometry()})
            win.destroy()
            r = self._do_draw(n, self.multi_dedup)
            if r is not None:
                self.show_result(r, n, self.multi_dedup)

        bb = ttk.Frame(f)
        bb.grid(row=3, column=0, columnspan=2, sticky="e", pady=(16, 0))
        ttk.Button(bb, text=self.t("start"), width=10, command=ok).pack(side="right")
        ent.focus_set()
        ent.select_range(0, "end")
        win.bind("<Escape>", lambda e: win.destroy())
    def show_result(self, res, count, dedup):
        win = tk.Toplevel(self.root)
        win.title(self.t("picked_n", s=len(res)) if len(res) != 1 else self.t("picked"))
        # 拉长一点：每行 24px，最少 6 行、最多 12 行，再加底部按钮条
        rows_h = max(6, min(len(res), 12))
        h = 44 + rows_h * 24 + 44
        plain_window(win, self.root, 360, h)
        f = ttk.Frame(win, padding=(12, 10, 12, 8))
        f.pack(fill="both", expand=True)
        head = self.t("picked_n", s=len(res)) if len(res) != 1 else self.t("picked")
        ttk.Label(f, text=head, font=("", 11, "bold")).pack(anchor="w")
        box = tk.Text(f, wrap="none", relief="flat", bd=0, height=rows_h,
                      font=("", 10), bg=f.cget("background") if False else "white")
        box.pack(fill="both", expand=True, pady=(6, 6))
        for x in res:
            box.insert("end", "· %s\n" % x)
        box.configure(state="disabled")
        bottom = ttk.Frame(f)
        bottom.pack(side="bottom", fill="x")
        again_txt = self.t("again") if count == 1 else self.t("again_n", s=count)
        b_again = ttk.Button(bottom, text=again_txt,
                             command=lambda: self._again(win, count, dedup))
        b_again.pack(side="left")
        ttk.Button(bottom, text=self.t("close"), command=win.destroy).pack(side="right")
        b_again.focus_set()
        win.bind("<Return>", lambda e: self._again(win, count, dedup))
        for ms in (10, 60):
            win.after(ms, lambda: (b_again.focus_set(), _grab(win)))

    def _again(self, win, count, dedup):
        try:
            win.destroy()
        except Exception:
            pass
        r = self._do_draw(count, dedup)
        if r is not None:
            self.show_result(r, count, dedup)

    # ------------------------------------------------------------ 文件操作
    def _commit_name(self):
        self._pull()
        s = (self.var_file.get() if hasattr(self, "var_file") else (self.cur_file or "")).strip()
        s = s.replace("/", "_").replace("\\", "_").strip(".")
        if s:
            self.cur_file = s
            try:
                self.var_file.set(s)
            except Exception:
                pass
            self._mark_dirty(True)
        return self.cur_file

    def _set_cur_file(self, nm):
        self.cur_file = nm or None
        try:
            self.var_file.set(self.cur_file or "")
        except Exception:
            pass

    def new_cfg(self):
        self._pull()
        if self.dirty and any(it["name"].strip() or it["prob"] for it in self.items):
            if not messagebox.askyesno(self.t("new"), self.t("discard"), parent=self.root):
                return
        self.items = [{"name": "", "prob": 0} for _ in range(3)]
        self._set_cur_file(None)
        self._refresh_rows()
        self._mark_dirty(False)

    def save_cfg(self):
        self._pull()
        name = self._commit_name()
        if not name:
            name = self.t("untitled")          # 仍为空 → 用当前语言的「未命名」
            self.cur_file = name
        p = save_cfg(name, self.items, default_name=self.t("untitled"))
        self._set_cur_file(os.path.basename(p)[:-5])
        if not name:
            self._mark_dirty(False)
        self._mark_dirty(False)
        self.status(self.t("save_ok"))
        return p

    def save_as_cfg(self):
        self._pull()
        ensure_dirs()
        p = filedialog.asksaveasfilename(parent=self.root, initialdir=SJ_DIR,
                                         defaultextension=".json",
                                         filetypes=[("JSON", "*.json")])
        if not p:
            return
        if os.path.exists(p):
            if not messagebox.askyesno(self.t("save_as"), self.t("replace"), parent=self.root):
                return
        try:
            save_cfg(p, self.items)
        except Exception as e:
            messagebox.showerror(self.t("save_as"), str(e), parent=self.root)
            return
        self._set_cur_file(os.path.basename(p)[:-5])
        self._mark_dirty(False)
        self.status(self.t("save_ok"))
        return p

    def open_ext(self):
        ensure_dirs()
        p = filedialog.askopenfilename(parent=self.root, initialdir=SJ_DIR,
                                       filetypes=[("JSON", "*.json")])
        if not p:
            return
        try:
            nm, items = load_cfg(p)
        except Exception:
            messagebox.showerror(self.t("open_ext"), self.t("load_fail") + "\n" + p, parent=self.root)
            return
        self._apply_loaded(nm, items)

    def _apply_loaded(self, nm, items):
        filled = sum(1 for it in self.items if str(it.get("name", "")).strip())
        if filled > 2:
            if not messagebox.askyesno(self.t("open_ext"),
                                       self.t("replace_many", n=nm, s=filled), parent=self.root):
                return False
        items = clean_items(items)
        self.items = items + [{"name": "", "prob": 0} for _ in range(max(3 - len(items), 0))]
        self._set_cur_file(nm)
        self._refresh_rows()
        self._mark_dirty(False)
        return True

    def load_named(self, fn):
        fn = fn if fn.lower().endswith(".json") else fn + ".json"
        p = os.path.join(SJ_DIR, fn)
        try:
            nm, items = load_cfg(p)
        except Exception:
            messagebox.showerror(self.t("open_ext"), self.t("load_fail") + "\n" + p, parent=self.root)
            return False
        return self._apply_loaded(nm, items)
    def open_file_list(self):
        win = tk.Toplevel(self.root)
        win.title(self.t("files"))
        plain_window(win, self.root, 520, 340)
        f = ttk.Frame(win, padding=(10, 10, 10, 8))
        f.pack(fill="both", expand=True)
        lb = tk.Listbox(f, height=10, activestyle="dotbox")
        lb.pack(side="top", fill="both", expand=True)
        for fn in list_cfgs():
            lb.insert("end", fn[:-5] if fn.lower().endswith(".json") else fn)
        bar = ttk.Frame(f)
        bar.pack(side="bottom", fill="x", pady=(8, 0))

        def cur():
            s = lb.get(lb.curselection()) if lb.curselection() else ""
            return s

        def open_it():
            s = cur()
            if not s:
                messagebox.showinfo(self.t("files"), self.t("no_select"), parent=win)
                return
            self.load_named(s)
            win.destroy()

        def folder():
            s = cur()
            target = os.path.join(SJ_DIR, s + ".json") if s else SJ_DIR
            try:
                if s and os.path.exists(target):
                    os.startfile(target) if False else None  # 不打开文件本身
                    import subprocess
                    subprocess.Popen(["explorer", "/select,", os.path.normpath(target)])
                else:
                    os.startfile(SJ_DIR)
            except Exception:
                try:
                    os.startfile(SJ_DIR if not s else os.path.dirname(target))
                except Exception:
                    pass

        def del_it():
            s = cur()
            if not s:
                messagebox.showinfo(self.t("files"), self.t("no_select"), parent=win)
                return
            if messagebox.askyesno(self.t("delete"), self.t("ask_del_file", n=s), parent=win):
                try:
                    os.remove(os.path.join(SJ_DIR, s + ".json"))
                except Exception:
                    pass
                lb.delete(lb.curselection())

        ttk.Button(bar, text=self.t("open_folder"), command=folder).pack(side="left")
        ttk.Button(bar, text=self.t("delete"), command=del_it).pack(side="left", padx=6)
        ttk.Button(bar, text=self.t("open_ext"), command=open_it).pack(side="right")
        lb.bind("<Double-Button-1>", lambda e: open_it())
        for ms in (10, 60):
            win.after(ms, lambda: _grab(win))

    # ------------------------------------------------------------ 说明 / 关于
    def show_manual(self):
        L = self.eff
        win = tk.Toplevel(self.root)
        win.title(self.t("manual"))
        try:
            win.iconbitmap("")
        except Exception:
            pass
        win.resizable(True, True)
        win.transient(self.root)
        center(win, self.root, 420, 360)
        win.bind("<Escape>", lambda e: win.destroy())
        meow = (L == BLANK_CODE)
        txt = (
            "喵喵使用说明喵——（猫猫亲笔）\n"
            "1. 一行塞一个选项真名喵，右边写它的天命权重（只能 0~100 的整数，小数会炸毛喵）。\n"
            "2. 天命总和不够 100 喵，差的那点会变成「(一片虚无喵…)」一起参与抽签喵；凑满 100 就看不到虚无了喵～\n"
            "3. 总和破 100 也能存喵，但按「抽一发喵！」会被猫猫拦下来喵呜。\n"
            "4. 「众生平等喵」只把 100 分给有名字的行喵，空名字的行还是 0 喵。\n"
            "5. 最后一行一旦填了字喵，下面自动冒出新空行喵，光标还留在原来那行喵；空行猫猫不删，原样封印喵。\n"
            "6. 删除选项喵：右键戳编号，或者 0.5 秒内左键连戳两下同一个编号，就被猫猫吃掉喵！\n"
            "7. 「抽一发喵！」按权重抽 1 个喵；「抽一大把喵！！」先填几发喵，2/3/5/6/10/12/16/20 是顺手档位喵，\n"
            "    点档位直接开抽喵（不记进自动填充）；手填数量点「开抽喵！」才会记住下回喵。\n"
            "8. 勾上「不许重复喵」后，最多只能抽到有名字且权重非 0 的选项个数喵；不勾就随便抽喵。\n"
            "9. 结果窗左下「再来一发喵～」照同样的数量和去重再来一轮喵，Esc 能关掉任意小窗喵。\n"
            "10. 文件 → 封印起来喵：只弹一个确认框喵，存进 %%APPDATA%%\\fmcn5699\\cq\\sj\\；\n"
            "    「换个名字封印喵…」才弹选路径框喵；「从异世界拽进来喵…」只管加载喵。\n"
            "11. 调教喵 → 喵言喵语：跟着系统大人走 / 简体 / English / 臺灣正體 / 香港繁體 / 澳門繁體 /\n"
            "    日本語 / 한국어 / Español / Português (BR) / Русский / МЕОШ（就是猫猫我喵！）\n"
            "12. 猫猫的运行记录写在 cq\\fmcn5699.json（只改数值不改格式喵），界面小秘密存 cq\\rp_ui.json 喵～\n"
        ) if meow else (
            "1. 每行填一个选项名称，右侧填它的概率（只能是 0~100 的整数，小数敲不进去）。\n"
            "2. 概率总和不足 100 时，差值会补成一个「(空)」参与抽取；凑满 100 就不会出现空。\n"
            "3. 总概率超过 100 可以照存，但点「抽取」时会拦下来。\n"
            "4. 「均分概率」只把 100 分给有名称的行，空名字的行保持 0。\n"
            "5. 最后一行的名称一旦填了字，下面会自动冒出一个新空行，光标仍留在你正在填的那行。\n"
            "    程序不会自动删除任何空行，空行保存时原样保留。\n"
            "6. 删除选项：右键点编号，或在 0.5 秒内用左键连点两下同一个编号。\n"
            "7. 「抽取」按权重抽 1 个；「抽取多项」先填数量，2/3/5/6/10/12/16/20 是常用档位，\n"
            "    点档位立即开抽（不记进自动填充）；手填数量点「开始抽取」才会记住下次。\n"
            "8. 勾「开启去重」后，最大抽取数量被限制为有名称且概率非 0 的选项个数；\n"
            "    不勾去重则不限数量。去重开关也会被记住。\n"
            "9. 结果窗左下「再抽一次」按同样的数量和去重设置再来一轮，Esc 可关闭任意弹窗。\n"
            "10. 文件 → 保存：只弹一个确认框，存到 %%APPDATA%%\\fmcn5699\\cq\\sj\\；\n"
            "    「另存为…」才弹选路径框；「从外部打开…」只负责加载。\n"
            "11. 设置 → 语言：跟随系统 / 简体 / English / 臺灣正體 / 香港繁體 / 澳門繁體 /\n"
            "    日本語 / 한국어 / Español / Português (BR) / Русский，最后一项留空给你自己填。\n"
            "12. 运行记录写在 cq\\fmcn5699.json（只更新数值，不改格式）；界面数据另存 cq\\rp_ui.json。\n"
        )
        t = tk.Text(win, wrap="word", relief="flat", bd=0, font=("", 10), padx=12, pady=10)
        t.pack(fill="both", expand=True)
        t.insert("1.0", txt)
        t.configure(state="disabled")
        for ms in (10, 60):
            win.after(ms, lambda: _grab(win))

    def show_about(self):
        win = tk.Toplevel(self.root)
        win.title(self.t("about"))
        plain_window(win, self.root, 560, 150)
        f = ttk.Frame(win, padding=(14, 12, 14, 10))
        f.pack(fill="both", expand=True)
        ttk.Label(f, text=APP_EN, font=("", 13, "bold")).pack(anchor="w")
        line = ttk.Frame(f)
        line.pack(anchor="w", pady=(8, 0), fill="x")
        ttk.Label(line, text=self.t("src_prefix")).pack(side="left")
        link = tk.Label(line, text=REPO, cursor="hand2", font=("", 10, "underline"),
                        fg="#0645ad", anchor="w")
        link.pack(side="left")

        def _open(_=None):
            import webbrowser
            try:
                webbrowser.open(REPO)
            except Exception:
                pass
        link.bind("<Button-1>", _open)
        ttk.Label(f, text="数据目录：" + _fwd(DIR) + os.sep, font=("", 9),
                  anchor="w").pack(anchor="w", pady=(6, 0), fill="x")
    # ------------------------------------------------------------ 关闭
    def on_close(self):
        self._pull()
        save_ui({"lang": self.lang, "multi_count": self.multi_count,
                 "multi_dedup": self.multi_dedup, "geom": self.root.geometry()})
        try:
            write_fmcn()      # 进程内幂等，关闭时不会再把 c 加一次
        except Exception:
            pass
        if self.dirty and any(it["name"].strip() or it["prob"] for it in self.items):
            if not messagebox.askokcancel(self.t("quit"), "还有没保存的内容，确定退出？", parent=self.root):
                return
        try:
            self.root.destroy()
        except Exception:
            pass


def main():
    enable_dpi()
    ensure_dirs()
    root = tk.Tk()
    try:
        root.iconbitmap("")
    except Exception:
        pass
    try:
        tk.call("tk", "scaling", 96.0 / 72.0)
    except Exception:
        pass
    PickerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
