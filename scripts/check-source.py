#!/usr/bin/env python3
"""
懶人包來源守門員：每一張卡都必須標明**可核實的來源與日期**。

Usage:
    python check-source.py pack.html
    python check-source.py pack.html --strict

為什麼這支腳本比排版檢查更重要：
    懶人包的本質是「幫客戶讀完原文、只留重點」。
    一旦省略來源，卡片就由「資訊摘要」變成「個人觀點」——
    客戶轉發出去，出事的是你的專業信譽；若內容牽涉理賠、投資、醫療，
    更可能構成不當陳述。所以來源不是裝飾，是這類內容的執照。

    同時攔截「據悉／消息指／網上流傳」這類**不可核實來源**：
    貼上這類字樣等於承認自己沒有查證，寧可不發。

檢查項目（每張卡都要有）：
    1. 存在 .src 來源區塊（不是隨便在正文寫「來源」兩個字就算）
    2. 來源區塊寫明機構／媒體名稱
    3. 來源區塊標明日期（年 + 月，或完整年月日）
    4. 沒有「據悉／消息指／網上流傳」等不可核實字樣

退出碼：有 ERROR → 1；只有 WARN → 0（除非 --strict）；乾淨 → 0。
"""
import argparse
import pathlib
import re
import sys

from _cards import read_cards

# 來源關鍵字
SRC_KEY = re.compile(r'(資料來源|數據來源|來源|出處|Source|资料来源|数据来源|来源|出处)', re.I)

# 日期：2026.10.08 / 2026-10-08 / 2026年10月8日 / 2026年10月
DATE = re.compile(r'20\d{2}\s*[年.\-/]\s*(?:0?[1-9]|1[0-2])(?!\d)(?:\s*[月.\-/]\s*(?:0?[1-9]|[12]\d|3[01])(?!\d)\s*日?)?')
PLACEHOLDER = re.compile(r"出圖前|待補|待填|未填|TBD|TODO", re.I)

# 不可核實的來源字樣（一律擋）
UNVERIFIABLE = [
    (r'據悉|據了解|據報導指|消息指|網上流傳|網絡流傳|聽講|朋友講|有人話|傳聞|據傳'
     r'|据悉|据了解|据报导指|消息指|网上流传|网络流传|听讲|朋友讲|有人话|传闻|据传',
     '來源不可核實（「據悉／消息指／網上流傳」）。請找出原始出處，或不要發。'),
]

# 建議檢查（不阻斷）
WARNINGS = [
    (r'(來源|来源)\s*[：:]\s*(?![^｜|\n]{4,})',
     '來源似乎沒有寫明機構／媒體名稱，客戶無法核實。'),
    (r'(轉載|原文|詳見)\s*(?!https?://)',
     '提到原文但沒有附連結，建議在 WhatsApp 配文補上連結而非印在圖上。'),
    (r'研究(顯示|指出|發現)|調查(顯示|發現)|數據(顯示|指出)|研究(显示|指出|发现)|调查(显示|发现)|数据(显示|指出)',
     '出現「研究／調查／數據顯示」，請確認同一張卡有寫明來源機構與年份。'),
]


def context(text: str, m: re.Match, span: int = 16) -> str:
    a = max(0, m.start() - span)
    b = min(len(text), m.end() + span)
    return ("…" if a else "") + text[a:b] + ("…" if b < len(text) else "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("--strict", action="store_true", help="把 WARN 也視為失敗")
    args = ap.parse_args()

    path = pathlib.Path(args.html).resolve()
    if not path.exists():
        raise SystemExit(f"檔案不存在：{path}")
    raw = path.read_text(encoding="utf-8")

    # IG 模式不需要每張卡有來源（那條規則只屬於客戶懶人包）。
    # 自動偵測 DZ_CONFIG.mode，避免在 IG deck 上誤報。
    m_mode = re.search(r"mode\s*:\s*['\"](ig|pack)['\"]", raw)
    if m_mode and m_mode.group(1) == "ig":
        print(f"{path.name}：IG 模式，不需要 .src 來源區塊，跳過。")
        return
    try:
        cards = read_cards(raw)
    except ValueError as problem:
        raise SystemExit(str(problem)) from None

    print(f"掃描 {path.name}　共 {len(cards)} 張卡\n")
    errors, warns = [], []

    for index, card in enumerate(cards, 1):
        name = card.filename or f"第 {index} 張"
        text = card.visible_text()
        sources = card.source_texts()
        if not sources:
            errors.append((name, "缺少來源區塊（.src）。每張卡都要有，包括輪播的封面頁。", "（整張卡）"))
        else:
            labelled = [(source, key) for source in sources if (key := SRC_KEY.search(source))]
            if not labelled:
                errors.append((name, "來源區塊沒有寫「來源」字樣。", "（來源區塊）"))
            else:
                dated = [(source, key, date) for source, key in labelled
                         if (date := DATE.search(source, key.end()))]
                if not dated:
                    errors.append((name, "請喺來源區塊標明日期（例如 2026.10）。", "（來源區塊）"))
                elif not any((institution := source[key.end():date.start()].strip(" ：:〈〉｜|"))
                             and not PLACEHOLDER.search(institution)
                             for source, key, date in dated):
                    errors.append((name, "來源區塊未填機構名稱。", "（來源區塊）"))
        # 4) 不可核實來源
        for pat, msg in UNVERIFIABLE:
            if msg is None:
                continue
            for m in re.finditer(pat, text):
                errors.append((name, msg, context(text, m)))
        # 5) 建議改進
        for pat, msg in WARNINGS:
            for m in re.finditer(pat, text):
                warns.append((name, msg, context(text, m)))

    def dump(title, rows, mark):
        if not rows:
            return
        print(f"{mark} {title}（{len(rows)}）")
        for name, msg, ctx in rows:
            print(f"   [{name}] {msg}")
            print(f"        ↳ {ctx}")
        print()

    dump("必須修正", errors, "✗")
    dump("建議檢查", warns, "△")

    if errors:
        print(f"✗ 來源檢查不通過（{len(errors)} 項）。這份懶人包不可交付。")
        print("  修法：補上「資料來源：<機構／媒體>｜<日期>」；不可核實的內容請刪掉。")
        sys.exit(1)
    if warns and args.strict:
        print(f"✗ --strict 模式下 {len(warns)} 項提醒視為失敗。")
        sys.exit(1)
    print("✓ 每張卡嘅來源區塊都有機構名稱同日期。")
    if warns:
        print("  提醒：上面 △ 項目仍值得人工確認一次。")


if __name__ == "__main__":
    main()
