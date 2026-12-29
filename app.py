"""Python 教學目錄查詢器。"""

import re
import tkinter as tk
from tkinter.scrolledtext import ScrolledText
import webbrowser

from bs4 import BeautifulSoup
import requests

URL = "https://docs.python.org/zh-tw/3.12/tutorial/index.html"
DEFAULT_COUNT = 5
REQUEST_TIMEOUT = 5


def fetch_html(url: str) -> str:
    """下載指定網址的 HTML 內容並回傳文字。"""
    response = requests.get(url, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    # 先把編碼設成 UTF-8，中文才不會變亂碼
    response.encoding = "utf-8"
    return response.text


def parse_chapters(html: str, limit: int) -> list[str]:
    """從 HTML 抓出指定數量的主章節清單。"""
    soup = BeautifulSoup(html, "lxml")
    section = soup.find("section", id="the-python-tutorial")
    # 找不到目錄區塊就直接回傳空清單
    if section is None:
        return []

    items = section.find_all("li", class_="toctree-l1")
    chapters: list[str] = []

    for item in items:
        # 已經抓夠想要的筆數就可以先停了，不用繼續往下跑
        if len(chapters) >= limit:
            break

        link = item.find("a")
        # 沒有連結標籤就跳過這一筆
        if link is None:
            continue

        href = link.get("href")
        # href 沒東西或只有空白也跳過
        if not isinstance(href, str) or not href.strip():
            continue

        title_text = link.get_text(strip=True)
        # 用正規表示式把前面的章節數字和後面的名稱拆開
        match = re.search(r"^(\d+)\.\s+(.+)$", title_text)
        # 格式對不上的標題也先略過
        if match is None:
            continue

        chapter_num = match.group(1)
        chapter_title = match.group(2)
        formatted = f"第 {chapter_num} 章\u3000{chapter_title}｜{href}"
        chapters.append(formatted)

    return chapters


def parse_count(raw_text: str) -> int:
    """檢查輸入的章節數量，留白就用預設值 5。"""
    text = raw_text.strip()
    # 留白或只打空白，照題目要求用預設的 5 筆
    if text == "":
        return DEFAULT_COUNT

    count = int(text)
    # 0 或負數不能拿來查詢，丟出 ValueError 一起處理
    if count <= 0:
        raise ValueError("章節數量必須大於 0")

    return count


def open_webpage() -> None:
    """用預設瀏覽器打開 Python 教學網頁。"""
    webbrowser.open(URL)


def load_chapters() -> None:
    """檢查輸入後抓網頁，並把章節顯示在結果區。"""
    # 先檢查數量合不合理，沒問題才清空舊結果，免得打錯字把原本資料清掉
    try:
        count = parse_count(count_entry.get())
    except ValueError:
        status_label.config(text="請輸入大於 0 的整數。")
        return

    result_text.delete("1.0", "end")

    # 連線失敗、逾時或 HTTP 錯誤都統一在這裡擋下來
    try:
        html = fetch_html(URL)
    except requests.exceptions.RequestException:
        status_label.config(text="無法讀取網頁，請確認網路和網址。")
        return

    chapters = parse_chapters(html, count)
    if not chapters:
        status_label.config(text="找不到章節資料。")
        return

    # 照網頁順序一筆一筆塞進結果區
    for chapter in chapters:
        result_text.insert("end", chapter + "\n")

    status_label.config(text=f"已讀取 {len(chapters)} 筆章節。")


def reset_fields() -> None:
    """把數量改回 5、清空結果區，並重設狀態文字。"""
    count_entry.delete(0, "end")
    count_entry.insert(0, str(DEFAULT_COUNT))
    result_text.delete("1.0", "end")
    status_label.config(text="尚未讀取。")


# 建立主視窗，用 grid 排成上、中、下三排，高度比例 1 : 4 : 1
root = tk.Tk()
root.title("Python 教學目錄查詢器")
root.geometry("540x360")
root.minsize(420, 280)

root.columnconfigure(0, weight=1)
root.rowconfigure(0, weight=1, uniform="row")
root.rowconfigure(1, weight=4, uniform="row")
root.rowconfigure(2, weight=1, uniform="row")

# 上方操作區：放標籤、輸入框和三顆按鈕
top_frame = tk.Frame(root)
top_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=(10, 4))
top_frame.rowconfigure(0, weight=1)
# 三顆按鈕放在同一個群組給一樣的權重，拉寬視窗時才會等寬
top_frame.columnconfigure(2, weight=1, uniform="btn")
top_frame.columnconfigure(3, weight=1, uniform="btn")
top_frame.columnconfigure(4, weight=1, uniform="btn")

count_label = tk.Label(top_frame, text="章節數量")
count_label.grid(row=0, column=0, padx=(0, 6))

count_entry = tk.Entry(top_frame, width=8)
count_entry.insert(0, str(DEFAULT_COUNT))
count_entry.grid(row=0, column=1, padx=(0, 8))

# 按鈕配色照題目給的參考值設定
open_button = tk.Button(
    top_frame,
    text="開啟網頁",
    bg="#E0F2FE",
    command=open_webpage,
)
open_button.grid(row=0, column=2, sticky="ew", padx=3)

load_button = tk.Button(
    top_frame,
    text="讀取章節",
    bg="#1D4ED8",
    fg="white",
    command=load_chapters,
)
load_button.grid(row=0, column=3, sticky="ew", padx=3)

reset_button = tk.Button(
    top_frame,
    text="重設",
    bg="#FFEDD5",
    command=reset_fields,
)
reset_button.grid(row=0, column=4, sticky="ew", padx=(3, 0))

# 中間結果區：右側有捲動條，字太長會自動折行
result_text = ScrolledText(root, wrap="word")
result_text.grid(row=1, column=0, sticky="nsew", padx=10, pady=4)

# 下方狀態區：顯示目前的讀取狀態
status_label = tk.Label(root, text="尚未讀取。", anchor="w")
status_label.grid(row=2, column=0, sticky="nsew", padx=10, pady=(4, 10))

if __name__ == "__main__":
    root.mainloop()
