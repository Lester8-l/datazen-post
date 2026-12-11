#!/usr/bin/env python3
"""
流量守門員：封面有冇停手力、爆款元素夠唔夠、收尾有冇動作。

Usage:
    python check-hook.py deck.html
    python check-hook.py deck.html --strict        # 連 WARN 也視為失敗
    python check-hook.py deck.html --no-browser    # 跳過字級量測（唔開 Chrome）

為什麼要這支：
    排版工具（check-fit／check-orphans）只管「裝唔裝得落」，
    合規工具只管「講唔講得」。冇一支管「有冇人會停手」。
    呢支機械化三件事：
      1. 封面 hook 有冇中「數字／人群／問號反轉」三選一
      2. 爆款元素有冇宣告 2–3 個（讀 DZ_TRAFFIC）
      3. IG 收尾有冇留言關鍵字
    順便用 headless Chrome 量封面大字實際字級——
    漏咗 card 上嘅 `cover` class 會令 135px／94px 縮成細字，
    而 check-fit 唔會報錯。

退出碼：有 ERROR → 1；只有 WARN → 0（除非 --strict）；乾淨 → 0。
"""
import argparse
import html as html_mod
import json
import pathlib
import re
import shutil
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _serve  # noqa: E402

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
]

HOOKS = ["提問式", "數字量化", "如果那麼", "痛點式", "機制拆解", "事前檢查", "反轉式", "快速價值"]
# 模式 B 保守版：唔用帶爭議或情緒嘅 hook
HOOKS_PACK = ["提問式", "數字量化", "如果那麼", "事前檢查", "快速價值"]

ELEMENTS = [
    "成本", "特定群體", "奇怪", "差評避坑", "反向", "爽感", "盲盒",
    "驗證解密", "意外", "懷舊", "情感", "頭牌", "男女",
]

# Hook 三選一
HAS_NUMBER = re.compile(r"\d")
HAS_AUDIENCE = re.compile(r"你|供樓|新手爸媽|孤兒單|單身|打工仔|夫妻|老公|老婆|阿爸|阿媽|父母")
HAS_TWIST = re.compile(r"[？?]|本想|本以為|結果|你以為|其實|反而|竟然")

CARD_OPEN = re.compile(r'<div(?=[^>]*class="card)[^>]*data-filename="[^"]*"[^>]*>')

PROBE = r"""
(function(){
  function finish(p){ var e=document.createElement('pre'); e.id='__hook'; e.textContent=JSON.stringify(p); e.style.display='none'; document.body.appendChild(e); }
  function run(){
    var rows=[];
    document.querySelectorAll('.card').forEach(function(c){
      var f=c.querySelector('.headline .first'), s=c.querySelector('.headline .second');
      var p=c.querySelector('.cover-promise');
      rows.push({
        f: c.dataset.filename || 'card',
        type: c.dataset.type || '',
        coverClass: c.classList.contains('cover'),
        first: f ? Math.round(parseFloat(getComputedStyle(f).fontSize)) : null,
        second: s ? Math.round(parseFloat(getComputedStyle(s).fontSize)) : null,
        promise: p ? Math.round(parseFloat(getComputedStyle(p).fontSize)) : null
      });
    });
    finish(rows);
  }
  if(document.fonts&&document.fonts.ready){ document.fonts.ready.then(function(){setTimeout(run,1400);}); }
  else { setTimeout(run,2800); }
})();
"""


def strip_tags(s: str) -> str:
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", "", html_mod.unescape(s))


def cards_of(raw: str):
    """回傳 [(filename, type, card_html)]"""
    opens = list(CARD_OPEN.finditer(raw))
    out = []
    for i, m in enumerate(opens):
        tag = m.group(0)
        stop = opens[i + 1].start() if i + 1 < len(opens) else len(raw)
        name = re.search(r'data-filename="([^"]+)"', tag)
        typ = re.search(r'data-type="([^"]+)"', tag)
        out.append((
            name.group(1) if name else f"card{i + 1}",
            typ.group(1) if typ else "",
            raw[m.end():stop],
        ))
    return out


def block_body(card_html: str, cls: str):
    """抽出一個 class 區塊嘅內部 HTML。逐個同名 tag 計深度，唔會被巢狀 span 截斷。"""
    m = re.search(r'<(div|h2|p|span)\b[^>]*class="[^"]*\b' + cls + r'\b[^"]*"[^>]*>', card_html)
    if not m:
        return None
    tag, pos, depth = m.group(1), m.end(), 1
    open_re = re.compile(r"<" + tag + r"\b[^>]*>", re.I)
    close_re = re.compile(r"</" + tag + r"\s*>", re.I)
    while depth:
        nxt_o = open_re.search(card_html, pos)
        nxt_c = close_re.search(card_html, pos)
        if nxt_c is None:
            return None
        if nxt_o and nxt_o.start() < nxt_c.start():
            depth, pos = depth + 1, nxt_o.end()
        else:
            depth -= 1
            if depth == 0:
                return card_html[m.end():nxt_c.start()]
            pos = nxt_c.end()
    return None


def block_lines(card_html: str, cls: str):
    """抽 .cover-promise 嘅文字，按 <br> 分行。"""
    body = block_body(card_html, cls)
    if body is None:
        return []
    return [strip_tags(p) for p in re.split(r"<br\s*/?>", body) if strip_tags(p)]


def span_line(card_html: str, cls: str):
    """抽 .headline 內 .first / .second 嘅單行文字。"""
    body = block_body(card_html, cls)
    return strip_tags(body) if body is not None else ""


def read_traffic(raw: str):
    m = re.search(r"DZ_TRAFFIC\s*=\s*\{(.*?)\}\s*;", raw, re.S)
    if not m:
        return None
    body = m.group(1)
    hook = re.search(r"hook\s*:\s*['\"]([^'\"]*)['\"]", body)
    cta = re.search(r"cta\s*:\s*['\"]([^'\"]*)['\"]", body)
    elems = re.search(r"elements\s*:\s*\[(.*?)\]", body, re.S)
    return {
        "hook": hook.group(1) if hook else "",
        "cta": cta.group(1) if cta else "",
        "elements": re.findall(r"['\"]([^'\"]+)['\"]", elems.group(1)) if elems else [],
    }


def find_browser(explicit=None):
    if explicit:
        return explicit
    for p in CHROME_CANDIDATES:
        if pathlib.Path(p).exists():
            return p
    for name in ("chrome", "google-chrome", "chromium", "msedge"):
        f = shutil.which(name)
        if f:
            return f
    raise SystemExit("找不到 Chrome / Edge，請用 --chrome <path> 指定，或加 --no-browser。")


def measure(src: pathlib.Path, browser: str, wait: int):
    html = src.read_text(encoding="utf-8").replace("</body>", "<script>" + PROBE + "</script></body>", 1)
    tmp = src.parent / "_hook_probe.html"
    tmp.write_text(html, encoding="utf-8")
    try:
        with _serve.serve(src.parent) as base:
            r = subprocess.run([
                browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                "--window-size=1200,2200", f"--virtual-time-budget={wait}",
                "--dump-dom", _serve.url(base, tmp, src.parent),
            ], capture_output=True, text=True)
            dom = r.stdout or ""
    finally:
        tmp.unlink(missing_ok=True)
    m = re.search(r'<pre id="__hook"[^>]*>(.*?)</pre>', dom, re.S)
    if not m:
        return None
    return json.loads(html_mod.unescape(m.group(1)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("--mode", choices=["auto", "ig", "pack"], default="auto")
    ap.add_argument("--chrome", default=None)
    ap.add_argument("--wait", type=int, default=18000)
    ap.add_argument("--no-browser", action="store_true", help="跳過字級量測")
    ap.add_argument("--strict", action="store_true", help="把 WARN 也視為失敗")
    args = ap.parse_args()

    path = pathlib.Path(args.html).resolve()
    if not path.exists():
        raise SystemExit(f"檔案不存在：{path}")
    raw = path.read_text(encoding="utf-8")

    mode = args.mode
    if mode == "auto":
        m = re.search(r"mode\s*:\s*['\"](ig|pack)['\"]", raw)
        mode = m.group(1) if m else "ig"

    cards = cards_of(raw)
    if not cards:
        raise SystemExit("⚠ 找不到 .card 結構，請確認這是本 skill 產出的 HTML。")

    errors, warns = [], []
    cover = next((c for c in cards if c[1] == "cover"), cards[0])
    end = next((c for c in reversed(cards) if c[1] == "end"), cards[-1])

    print(f"掃描 {path.name}　共 {len(cards)} 張卡　模式：{mode}\n")

    # ── 1. 封面 hook ────────────────────────────────────────────
    first = span_line(cover[2], "first")
    second = span_line(cover[2], "second")
    promise = block_lines(cover[2], "cover-promise")
    if not (first or second):
        errors.append((cover[0], "封面沒有 .headline（.first / .second）", "停手力靠呢兩行，唔可以省"))
    if not promise:
        errors.append((cover[0], "封面沒有 .cover-promise 承諾句", "讀者要知睇完得到咩"))

    for label, line, limit in (
        (".headline .first", first, 9),
        (".headline .second", second, 7),
        (".cover-promise", "".join(promise), 14),
    ):
        if len(line) > limit:
            warns.append((cover[0], f"{label} {len(line)} 字，超過 {limit} 字預算", line))

    hook_text = first + second + "".join(promise)
    hits = [n for n, p in (("數字", HAS_NUMBER), ("人群／你", HAS_AUDIENCE), ("問號／反轉", HAS_TWIST))
            if p.search(hook_text)]
    if hook_text and not hits:
        errors.append((cover[0], "封面 hook 三選一全冇中", "加數字、點名人群，或改成問句／反轉句"))
    if hook_text and "？" not in hook_text and "?" not in hook_text and second.endswith("。"):
        warns.append((cover[0], "主標係純陳述句", "停手力弱，考慮改成問句或反轉句"))

    # ── 2. 爆款元素 ─────────────────────────────────────────────
    traffic = read_traffic(raw)
    if traffic is None:
        warns.append(("（整份文件）", "未宣告 DZ_TRAFFIC", "流量元素同留言關鍵字未檢查"))
    else:
        allowed = HOOKS_PACK if mode == "pack" else HOOKS
        if traffic["hook"] not in HOOKS:
            errors.append(("（整份文件）", f"DZ_TRAFFIC.hook「{traffic['hook']}」唔喺八式之內", "／".join(HOOKS)))
        elif traffic["hook"] not in allowed:
            errors.append(("（整份文件）", f"模式 {mode} 唔可以用「{traffic['hook']}」", "模式 B 只用：" + "／".join(HOOKS_PACK)))
        els = traffic["elements"]
        unknown = [e for e in els if e not in ELEMENTS]
        if unknown:
            errors.append(("（整份文件）", f"未知爆款元素：{unknown}", "／".join(ELEMENTS)))
        if len(els) < 2:
            errors.append(("（整份文件）", f"只宣告咗 {len(els)} 個爆款元素", "每篇 2–3 個"))
        elif len(els) > 4:
            warns.append(("（整份文件）", f"宣告咗 {len(els)} 個爆款元素", "超過 4 個會變成四不像"))

        # ── 3. 收尾 CTA ─────────────────────────────────────────
        end_text = strip_tags(end[2])
        if mode == "ig":
            cta = traffic["cta"]
            if not cta:
                errors.append((end[0], "IG 模式未設定 DZ_TRAFFIC.cta 留言關鍵字", "收尾冇動作就冇互動"))
            elif cta not in end_text:
                errors.append((end[0], f"收尾卡冇出現留言關鍵字「{cta}」", "關鍵字要寫喺收尾卡上，唔係淨係配文"))
        else:
            if "？" not in end_text and "?" not in end_text:
                warns.append((end[0], "模式 B 收尾冇生活場景問題", "配文或收尾最好問一句佢願意答嘅生活問題"))

    # ── 4. 封面字級（瀏覽器量測）────────────────────────────────
    measured = None
    if not args.no_browser:
        rows = measure(path, find_browser(args.chrome), args.wait)
        if rows is None:
            warns.append(("（整份文件）", "取不到字級量測結果", "頁面可能沒載入完，可重跑一次"))
        else:
            measured = rows
            row = next((r for r in rows if r["f"] == cover[0]), None)
            if row:
                if not row["coverClass"]:
                    errors.append((cover[0], "card 元素漏咗 cover class", "封面大字會縮成細字，check-fit 捉唔到"))
                if row["first"] is not None and row["first"] < 84:
                    errors.append((cover[0], f".headline .first 實際只有 {row['first']}px（應為 94px）", "檢查 cover class 同 CSS"))
                if row["second"] is not None and row["second"] < 130:
                    errors.append((cover[0], f".headline .second 實際只有 {row['second']}px（應為 135px）", "檢查 cover class 同 CSS"))
                if row["promise"] is not None and row["promise"] < 44:
                    errors.append((cover[0], f".cover-promise 實際只有 {row['promise']}px（應為 49px）", "檢查 cover class 同 CSS"))

    def dump(title_, rows_, mark):
        if not rows_:
            return
        print(f"{mark} {title_}（{len(rows_)}）")
        for name, msg, ctx in rows_:
            print(f"   [{name}] {msg}")
            print(f"        ↳ {ctx}")
        print()

    dump("必須修正", errors, "✗")
    dump("建議檢查", warns, "△")

    if hits:
        print(f"  封面 hook 命中：{' / '.join(hits)}")
    if traffic:
        print(f"  Hook：{traffic['hook'] or '—'}　元素：{'、'.join(traffic['elements']) or '—'}　CTA：{traffic['cta'] or '—'}")
    if measured:
        row = next((r for r in measured if r["f"] == cover[0]), None)
        if row:
            print(f"  封面字級：.first {row['first']}px　.second {row['second']}px　.cover-promise {row['promise']}px")
    print()

    if errors:
        print(f"✗ 流量檢查不通過（{len(errors)} 項）。呢份 deck 唔好出街。")
        print("  修法：換 Hook 八式、補爆款元素到 2–3 個、收尾加留言關鍵字。")
        sys.exit(1)
    if warns and args.strict:
        print(f"✗ --strict 模式下 {len(warns)} 項提醒視為失敗。")
        sys.exit(1)
    print("✓ 流量檢查通過。")
    if warns:
        print("  提醒：上面 △ 項目仍值得人工確認一次。")
    print("  最後做一次縮圖測試（335px 闊）：主標第一眼要讀到，封面只有一個視覺焦點。")


if __name__ == "__main__":
    main()
