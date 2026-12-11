---
name: datazen-post
description: 把一篇文章、新聞、報告、政策、MPF 制度或一個念頭，做成 Data Zen 品牌圖卡（IG 輪播或客戶懶人包，支援 4:5 貼文、9:16 限動及 16:9 PPT 版面），一套視覺語言兩個出口。內建 8 款版型（封面／宣言／數字／明細／清單／對照／收尾／懶人包）、三層翻譯法、流量層（8 式 Hook、13 個爆款元素、IG 七段完播結構、留言關鍵字 CTA）、8 類懶人包題材、圖片生成與角色場景指引、六支檢查（版面溢出、孤字、對比度、來源、合規、流量）同出 PNG／PDF。當用戶說「出 IG 貼文」「做個 carousel」「變成 IG 圖」「做插畫輪播」「出懶人包」「發俾客人」「講下 MPF」「把呢篇文章變成圖」時使用。**流程第一步一律先確認模式（IG／懶人包）。**
agent_created: true
---

# Data Zen 圖卡 · 一套視覺，兩個出口

> 北極星：**以極客邏輯抽乾水份，以沉靜內在安頓人心。**
> 視覺定位：**綠底禪意**——底色是深林綠 `#1B2A1D`，相片做底紋，film 壓成品牌色，刻度與細線做量度。

兩個模式共用同一套 tokens、film 層、字體、檢查腳本，只差內容規則與是否需要來源：

| 模式 | 張數 | 受眾 | 目的 | 額外要求 |
|---|---|---|---|---|
| **A · `ig`** | 6–9 | 陌生人 | 停手、收藏、轉發 | 封面 + 收尾 |
| **B · `pack`** | 1 或 3 | 已認識的客戶 | 開一場對話 | 每張卡都要 `.src` 來源＋免責 |

---

## 第 0 步：確認版本同模式

GitHub `Lester8-l/datazen-post` 的 `master` 係主版本。用 Windows 專案副本時，先核對 `SKILL.md`、模板、編輯器同檢查腳本屬於同一次更新。偵測到本機有單獨修改，就先比較差異再同步。

「出一張圖」不是足夠清楚的指令。IG 與懶人包的**內容規則、合規強度、版型、
配文寫法全部不同**，寫錯就整份重做。

用戶一提出要求，先判斷：

- 講明「IG」「carousel」「貼文」「輪播」→ 模式 A，不用問。
- 講明「俾客人」「WhatsApp」「懶人包」「分享呢單新聞」→ 模式 B，不用問。
- **兩者都沒講** → 用目前環境的提問工具問一次，確認這是給陌生人看的（IG），還是發給特定客戶的（懶人包）。
- 模式 B 但沒講題材 → 再問一題：哪一類？（見 `references/types-library.md` 的 8 類）

其餘分叉（結尾軟性／引導、素材來源）一次問完，不要逐個問。

**人群唔使問**：用戶冇講就按題材庫嘅目標客戶揀一個，寫喺文字稿「流量設定」嗰行等佢確認。
對所有人講＝冇人覺得關自己事（`references/traffic.md` 元素 2）。

---

## 流量層（兩個模式都要跑）

排版只決定「睇唔睇得清」，流量由**封面停手力 → 中段完播 → 收尾動作**決定。
每篇出圖前都要定三樣，寫喺文字稿「流量設定」，並填入 HTML 嘅 `DZ_TRAFFIC`：

| 項目 | 揀法 | 細則 |
|---|---|---|
| **Hook** | 八式揀一 | 見 [`references/traffic.md`](references/traffic.md) 第三節。模式 B 只用提問／數字／如果那麼／事前檢查／快速價值五式 |
| **爆款元素** | 2–3 個 | 見第四節。模式 B 唔用爭議、情緒、揭秘類 |
| **CTA** | IG：留言關鍵字；B：生活場景問題 | 送嘅必須係公開資料或自查表，唔可以承諾個人建議 |

**Hook 必備三選一**（`check-hook.py` 會量）：封面 `.first`＋`.second`＋`.cover-promise` 要有**數字**、**人群或「你」**、**問號或反轉詞**其中至少一樣。
三樣都冇＝陳述句，讀者唔會停手。

**流量心法有四招唔用得**（已改寫成合規版）：揭秘→機制拆解、千萬不要→事前檢查、極限詞頭牌→有名有姓背書、貶低同業→只吐槽機制同自己嘅組合。
禁詞表、來源、免責**唔會因為流量而放寬**。

---

## 先定畫布

「版型」同內容模式分開揀。IG 貼文用 4:5（1080×1350），限動用 9:16（1080×1920），PPT 用 16:9（1920×1080）。按 [版型指引](references/layouts.md) 調整閱讀順序、文字同角色位置。模板頂部可以切換，下載修改版會保留所選比例。

## 工作流程（兩段式）

> **預設先交文字稿同 A／B／C 三個畫面方案，由用戶揀、混搭同拍板。**
> 用戶敲定方向後先做正式出圖。佢已指定方向或明確要求直接出圖時，按佢嘅決定開工。

### 第一段：文字稿

1. **讀輸入**。模式 B 要抽出可核實的事實並標明來源與日期；
   來源不明的（「據悉／消息指／網上流傳」）**當場刪掉**，不要留給他抓。
   只給題目 → 先查（WebSearch／WebFetch），把來源列出來讓他確認。
2. **跑框架**：模式 B 用三層翻譯（發生咩事 → 點解關你事 → 你可以點做），
   見 `references/content-framework.md`；模式 A 用「一句立場 + 一個數字 + 一個動作」。
   **再跑流量層**：按 [`references/traffic.md`](references/traffic.md) 揀 Hook 八式其一、2–3 個爆款元素、人群同 CTA。
   模式 A 跟七段完播結構（封面停手 → 認同 → 反轉 → 證據 → 拆解 → 行動 → 收尾）。
3. **提 A／B／C 畫面方案**。按 [圖片指引](references/images.md) 提出三個切合題材嘅方向，每個交代封面重點、圖片形式、背景同資訊頁點排。Data Zen IG 優先安排 Lester 同銀灰貓喺封面自然同框，尾頁可用另一個動作呼應。講明每個方向兩個角色喺邊頁出場、做緊咩。定角色特徵先讀 [品牌第六節](references/brand.md)。選版型見 `references/layouts.md`。
   **三個方向要用唔同 Hook**（例如 A 提問式、B 數字量化、C 反轉式），先至有得比較停手力。封面動作要有情緒：皺眉、指住文件、貓望住鏡頭——內頁先回復從容。
4. **交文字稿同方案俾用戶定稿**。文字稿按下節格式，配一份易比較嘅 A／B／C 概念。等用戶敲定邊個方向或點混合，再做正式圖同 HTML。有圖嘅卡喺分鏡上寫低 `[畫面]`、圖片嘅作用同文字留白。
5. **順手自檢**：對照「合規與來源」掃一次，有禁詞或來源不全就當場改。

### 第二段：確認後開工

6. **選擇及準備圖片**。見 [`references/images.md`](references/images.md)。新場景、人物新動作、角色互動或滿版敘事插畫，呼叫圖片生成工具。有合適嘅既有素材或以資訊為主嘅卡，直接排版。角色出場時把固定參考圖交畀圖片工具，續頁可加已確認嘅無字封面底圖。先做封面樣稿適用於用戶想先睇方向嘅情況。方向已確認就接住完成餘頁。
7. **以模板生成 HTML**。複製 `assets/template.html` 的完整結構與 `<style>`，
   按選中的卡**逐塊保留**（沒選中的整塊刪掉，連 `.card-wrap` 一起）。
   轉換規則：
   - 交付比例設喺 `<html data-dz-format="feed">`（`feed`／`story`／`slide`）。多比例交付時逐版核對斷行、配圖裁切同安全區。
   - 文字稿的 `｜` → `<br>`
   - 每卡第一行的「版型：cover」→ 對應 `data-type="cover"`
   - 設定區的帳號 → `DZ_CONFIG.handle`、關鍵字 → `keywords`
   - 流量設定 → `DZ_TRAFFIC`（`hook`／`elements`／`cta`），`check-hook.py` 靠佢檢查
   - 按已確認方案變化圖片、背景同配圖。用色、字體、資訊層級延續品牌。卡片 class 決定 film 配方：`card photo cover`（封面）／`card photo end-shot`（收尾）／`card info`（資訊卡）／`card info pack`（懶人包）。冇相片就留空 `.scene`，乾淨綠底已經夠。
   - 底圖放喺 `.scene`（`<div>` 背景），用 `background-size:cover` ＋ `background-position`，路徑用 server root 絕對路徑（`/green-cover.png`）。
   - 將核對過嘅底圖嵌入 HTML，確保預覽及匯出可載入。標題、數字、圖表、來源及免責用排版層製作，保留精確文字同刻度。
   - `.stepscale` 嘅 `<i>` 數量要等於總卡數，`.on` 標示目前頁。
8. **打包可改字 HTML**。執行字型打包腳本，讓預覽同匯出共用完整字型。保留模板嘅 `dz-editor-runtime`，交付前試改一個原稿未出現嘅字、貼上帶格式文字，下載修改版 HTML 後重新開啟並匯出修改後嘅卡片。
   ```bash
   python scripts/build-embed-fonts.py <deck.html>
   ```
9. **用以下腳本逐項檢查同出圖**。
   ```bash
   python scripts/check-fit.py      <deck.html>              # 溢出裁切（模式 B 加 --require-src）
   python scripts/check-orphans.py  <deck.html>              # 孤字 + 結構破損
   python scripts/check-compliance.py <deck.html>            # 禁詞、警示、免責
   python scripts/check-source.py   <deck.html>              # 只看模式 B：逐張核對來源欄
   python scripts/check-hook.py     <deck.html>              # Hook 強度、爆款元素、CTA、封面字級
   python scripts/export-png.py     <deck.html> --out out/   # 每版使用獨立輸出目錄
   python scripts/check-contrast.py out/                     # 標準深霧底
   python scripts/check-contrast.py out/ --regions contrast.json  # 照片／淺底用字框量
   ```
   按成品逐張核對來源同風險提示。來源腳本檢查欄位格式，機構、原文同日期要對返資料。照片或有亮位嘅卡按 [playbook](references/playbook.md) 建立字框清單，優先核對細字、頁腳同 CTA。
   修正所有檢查發現嘅問題。瀏覽器匯出受環境限制時，可用同一份資料和字型重現版面，核對成品嘅字框、對比、尺寸及內容，並如實交代驗證結果。
10. **檢視原尺寸同手機縮圖**。逐張核對斷行、裁切、角色比例同局部對比。數字同單位要對齊，圖表嘅長度、零點及刻度要同試算一致。
    **做縮圖測試**：縮到約 335px 闊，主標第一眼要讀到，封面只有一個視覺焦點（見 [`references/traffic.md`](references/traffic.md) 第七節）。
11. **交付可開啟嘅 HTML 同 PNG，俾用戶最後定稿**。HTML 用於預覽同改字，模式 B 另出 4:5 存檔版同 A4 打印版 PDF。
    ```bash
    python scripts/export-pdf.py <deck.html> --out out/pack.pdf           # 4:5 存檔
    python scripts/export-pdf.py <deck.html> --a4 --out out/pack-A4.pdf   # 打印
    ```
    附一句「發圖前建議口頭再講一次重點，圖是輔助不是代替對話。」

---

## 文字稿格式

````markdown
# 圖卡文字稿

## 基本設定
- 模式：A IG ／ B 客戶懶人包
- 主題：保單重複保障
- 帳號：lesterleung_07
- 關鍵字：重複, 冗餘, 減法
- 日期：2026.10

## 來源（模式 B 必填）
- 機構：【待補：原文出處】
- 日期：2026.10

## 流量設定（兩個模式都要）
- Hook：提問式
- 元素：成本 · 特定群體
- 人群：供樓族
- CTA：留言「審視」拎自查清單（模式 B 留空）

---
## 卡 01 · 版型 cover
- [top-r] POLICY AUDIT · 01 / 08
- [kick] 保單重複審視 2026.10
- [first] 你份保單有
- [second] 11 條重複
- [cover-promise] 同一個風險，保咗兩次
- [hero-sub] 三份保單，47 條條款。｜邊 11 條重複？
- [bottom-note] Swipe left to audit →
- [meta] 3 POLICIES · 47 CLAUSES · 11 DUPLICATED

## 卡 02 · 版型 number
- [top-r] 重複率 · 02 / 08
- [headline] 你嘅保額｜有幾多重複？
- [lead] 三份保單加埋一齊睇
- [date] 34%
- [date-local] 保額重複
- [limit-note] 刪走重複，嗰份保費唔使再交。
- [meta] SOURCE · 保單原文 2026.03
````

規則：
- **一行一顆 `-`**，方括號內是 class 或位置提示。
- **`｜` = 換行**。用戶在該處加／刪就能控制斷行，不必理解 HTML。
- 每張卡第一行寫 **`- 版型：xxx`**，他能直接換版型。
- **寫稿時就對照字數預算**（`references/brand.md` 第七節），超出的行他改稿時看不到問題。
- 模式 B 的事實每條 ≤ 30 字，標題 ≤ 20 字。
- **封面三行有硬預算**：`.first` ≤ 9 字、`.second` ≤ 6 字、`.cover-promise` ≤ 14 字。Hook 寫長咗就唔會停手。
- **流量設定要同文字稿對得上**：`DZ_TRAFFIC` 的 hook／elements／cta 係由呢三行照抄過去。

---

## 合規與來源（交付前必守）

### 來源（模式 B，`check-source.py` exit 1）
- 每一張卡都要有 `.src`，**包括封面**——圖會被單獨截圖轉發。
- 格式：`資料來源：〈機構全名〉｜YYYY.MM`。連結放配文，不印在圖上。
- 一律攔截：`據悉／據了解／消息指／網上流傳／聽講／朋友講／傳聞`。
- 不得改寫數字。

### 用字（兩個模式都適用，`check-compliance.py` exit 1）
- **按語境檢查**：攔截收益或理賠承諾、絕對化比較同誤導用語，例如穩賺、一定賺、包賠、全港第一。序數、本身帶「非保證」嘅表述同有來源支持嘅條款名稱按實際意思審閱。
- **非保證利益**：出現「預期／潛在」收益 → 同卡須有「非保證」。
- **過往績效**：出現回報率／年化 → 同句須標「過往表現不代表將來」。
- **投資題材**：同卡須有「投資涉及風險」。
- **醫療題材**：同卡須有「不構成醫療建議」。
- **每張懶人包卡都要有免責**。
- **不得出現客戶姓名、身份證號、保單號、完整地址**（兩個模式都不行）。

題材禁區見 `references/content-framework.md` 第五節。

### 流量 × 合規（兩個模式都適用）
- 流量心法有四招已經改寫成合規版（揭秘→機制拆解、千萬不要→事前檢查、極限詞→有名有姓背書、貶低同業→只吐槽機制），對照表見 [`references/traffic.md`](references/traffic.md) 第二節。
- 封面 hook 唔可以用恐嚇、揭秘、極限詞。禁詞表唔會因為要流量而放寬。
- 留言關鍵字送嘅必須係公開資料或自查表，唔可以承諾個人建議。

---

## 交付後：俾用戶自己改字

| 入口 | 點用 |
|---|---|
| **編輯文字** | 按掣後點選卡片上要改嘅字句。輸入欄用純文字，套用時沿用原有字型、大小、顏色同強調樣式。 |
| **帳號／關鍵字欄位** | 改帳號或主動更新關鍵字顏色。 |
| **版型** | 切換 4:5 IG、9:16 限動或 16:9 PPT，畫面按用途重排。 |
| **下載修改版 HTML** | 下載可重開嘅副本，保留字句、版型、帳號、關鍵字同已內嵌嘅素材。 |
| **匯出 PNG** | 將改好嘅卡片一次匯出。原稿用過嘅字走精簡字型，新增有收錄嘅字自動用完整字型。 |

保留卡片嘅固定排版結構。逐句改文字節點，貼上內容一律用純文字。字句會擠出版面或字型欠字時，提示用戶喺輸入欄調整。交付一份內嵌完整字型同編輯器嘅 HTML，讓瀏覽器開啟後可直接改字。換字型或改模板後再打包。PNG 同 PDF 腳本會讀 HTML 嘅已選比例，舊稿未設定時沿用 1080×1350。

---

## 常見坑

### 1. 字型（最陰險的一個）
**`file://` 下 `@font-face` 是 CORS 受限資源，Chrome 會靜默拒絕載入。**
結果：Iansui（8.2MB）與霞鶩文楷（13MB）根本沒載入，出圖用系統字，
但畫面「看起來正常」——手寫體整批消失，而沒有人會發現。

所以 `export-png.py`／`export-pdf.py`／`check-fit.py`／`check-orphans.py`
**一律起一個臨時 http server**（`scripts/_serve.py`），把 `/fonts/` alias 到
`assets/fonts/`。改這幾支腳本時不要退回 `file://`。

### 2. 對比度
綠底本身好深，白字實測 14.8–16.5:1；問題出在 film 太淺、相片透出嚟。
`check-contrast.py` 量的是排除文字（近白＋近淺赭）後的底色分佈：
**中位 < 4.5:1 就 fail**。修法是加重 `.film` 的 alpha，
**不是**加粗、不是描邊、不是加陰影。

### 3. `flex:1` 會毀掉溢出檢測
`.blk` 加了 `flex:1` 會被撐滿，`check-fit.py` 永遠量到溢出 0，內容爆了也測不到。
要垂直居中用 `margin:auto` 或 `justify-content:center`。

### 4. 孤字
斷行時某行剛好超出，會有一個字被擠到下一行。此時溢出是 0、留白也正常，
只有 `check-orphans.py` 抓得到。兩支都要跑。

### 5. 中文寬字距
`.12em` 以上的字距在中文細字上等於毀掉可讀性。寬字距只留給拉丁字母的 mono label。

### 6. 強調色濫用
淺赭 `#F2C4A6` 係綠底上唯一強調色，只標「重複／冗餘／問題」同主標第二行。一張卡最多兩處。
**硃紅 `#C2553B` 已退役**——綠底上用紅會變成「報警」，同禪意相反。

### 7. 關鍵字上色範圍
`applyKeywords()` 會跳過 `.top / .meta / .src / .disc / .ruler / .headline / .cover-promise` 等。
新增版型時如果有「不該被上色」的區塊，記得加進 `skip` 那行。

### 8. 匯出按鈕出系統字
預覽或匯出發現字形變咗，檢查成品有冇透過 `build-embed-fonts.py` 內嵌完整字型，以及新增字符係咪由卡片使用嘅字型支援。精簡字型用嚟加快匯出，新增字符由完整字型接管。

### 9. PDF 檔案大小
`.grain`（SVG 顆粒）在 `--print-to-pdf` 下會被光柵化成巨大點陣圖：
實測 8 頁 **225MB**。`@media print` 已把它關掉，降到 **9MB**。
改模板時不要把那行刪掉。

### 10. 文案語氣
粵語口語（「你嘅」「唔係」「係」）。不要寫成書面報告。
手寫體只放一句話（`.hand-note`）；整段用手寫會顯得隨便，也傷可讀性。

### 11. 封面漏 `cover` class（`check-fit` 捉唔到）
`.card.cover .headline .first/.second` 靠 **card 元素上嘅 `cover` class** 生效。
漏咗會令 94px／135px 大字縮成 83px，而 `check-fit` 唔會報錯。
`check-hook.py` 會量實際 computed font-size 而捉到佢，但**每次出圖仍然要做縮圖總覽目視一次**。

### 12. 關鍵字被 inline 拆行
自動上色嘅 `<em class="hl kw">` 會斷成「受／益人」孤字。
加 `em.hl.kw{white-space:nowrap}` 一勞永逸。

### 13. 多版型輪播嘅置中
`.blk{flex:0 0 auto; margin:auto}` ＋ `.final-foot{margin-top:auto}`，
先可以又置中、又畀 `check-fit` 量到真實溢出。

### 14. `.card-wrap{zoom:1}` 唔可以改
參考設計用 `zoom:.5` 做預覽縮放。抄過嚟會令 `export-png.py` 出 540×675 而唔係 1080×1350。
出圖後確認尺寸，唔啱就係呢一行。

### 15. 底圖要用 2:3，唔好 4:5
卡片係 4:5，用 4:5 底圖配 `cover` 會完全填滿，`background-position` 冇位移空間。
生成 1024×1536（2:3），再用 `background-position:50% 0%` 控制取景。

### 16. 底圖路徑要用絕對路徑
`export-png.py` 把臨時頁寫入 `<deck_dir>/.dz_tmp/`，再以 `<deck_dir>` 做 root 起 server。
寫 `green-cover.png` 會解析錯，要寫 `/green-cover.png`。

### 17. 封面寫成結論（流量最大殺手）
「保單唔係買得多，係重複越少越好」係立場唔係鉤子——冇人被問、冇人被點名、冇損失。
封面三行要中 Hook 三選一：**數字／人群或「你」／問號或反轉詞**。
`check-hook.py` 會擋，但寫稿時就應該揀好，唔好等腳本話你知。

### 18. 爆款元素揀太多
13 個元素揀 5–6 個，等於冇揀。每篇 2–3 個，寫喺 `DZ_TRAFFIC.elements`。
「成本」幾乎必揀——冇成本就冇「關我事」。

### 19. 收尾冇動作
IG 收尾冇留言關鍵字，睇完就滑走。送嘅必須係公開資料或自查表，唔可以承諾個人建議。
模式 B 唔用留言關鍵字，改用一句生活場景問題。

> 更多實戰伏位（附量到嘅數字同修復前後對照）見 **`references/playbook.md`**。

---

## 檔案

- `assets/template.html` — **主模板，每次出圖都複製呢份**：8 款版型（card photo cover / info ×5 / photo end-shot / info pack）+ 綠底四層（scene／film／grain／gridlayer）+ 進度刻度尺 + 設定區 + 編輯模式 + 列印 CSS。
- `assets/fonts/` — Iansui、霞鶩文楷（本地檔，出圖靠它們）。
- `assets/characters/` — 固定角色參考圖嘅預設位置，使用規則見 `references/brand.md` 第六節。
- `scripts/_serve.py` — 臨時 http server ＋ `/fonts/` alias。**所有要開瀏覽器的腳本都經它。**
- `scripts/check-fit.py` — 溢出與留白（`--require-src` 給模式 B）。
- `scripts/check-orphans.py` — 孤字與結構破損。
- `scripts/check-contrast.py` — 整卡霧底掃描或按實際字框檢查（`--regions`，見 playbook）。
- `scripts/build-embed-fonts.py` — 把完整字型、原稿嘅精簡字型同編輯器內嵌入 HTML。要加入其他完整字型用 `--face FAMILY WEIGHT FONT_FILE FACE_INDEX`。
- `assets/text-editor.js` — 純文字改字、版面檢查同 PNG 匯出。
- `scripts/check-compliance.py` — 禁詞、非保證標示、投資／醫療警示、免責。
- `scripts/check-source.py` — 來源與日期（模式 B 專屬）。
- `scripts/check-hook.py` — Hook 強度、爆款元素、CTA、封面字級（會捉漏 `cover` class）。
- `scripts/export-png.py` — headless Chrome 出 1080×1350 PNG。
- `scripts/export-pdf.py` — 多頁 PDF；`--a4` 轉打印版。
- `references/traffic.md` — **流量層：8 式 Hook、13 個爆款元素、IG 七段完播結構、CTA、縮圖測試。寫稿前先讀。**
- `references/brand.md` — **品牌與視覺規則。改設計前先讀。**
- `references/playbook.md` — **實操手冊：真實出圖中過嘅伏、修復數字、模板維護與合規原則。**
- `references/layouts.md` — 8 款版型與選版規則。
- `references/images.md` — 出圖時機、固定角色參考、圖文留白，以及 MPF 同醫療保費儲備輪播分鏡。
- `references/content-framework.md` — 三層翻譯法、標題公式、來源規範、題材禁區。
- `references/types-library.md` — 8 類懶人包的角度、合規注意、建議來源。
- `references/topic-library.md` — 10 個常見題材的切入角度。
