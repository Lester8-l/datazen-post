# 版型菜單（7 款 + 1 個懶人包版型）

一個 `data-type` 對應一個版型。全部沿用 `assets/template.html` 嘅骨架：

```
.card-wrap > .card（class 決定 film 配方）
  .scene（相片底紋，可留空）
  .film  .grain  .gridlayer
  .frame
    .top          brand ｜ 欄目名 + 頁碼
    .main.blk     內容（flex:0 0 auto，置中靠 margin:auto）
    .final-foot   .bottom-note? + .ruler + .meta（或 .src）
```

## 同一稿嘅三個畫布

| 用途 | 像素 | 排版重點 |
|---|---|---|
| IG 貼文 | 1080×1350 | 封面文字靠左。內頁用一個重點帶讀者向下睇。 |
| IG 限動 | 1080×1920 | 預留上下手機介面安全區。本模板上留 240px、下留 272px。對照改為上下兩組，文字、來源同 CTA 放入安全區。 |
| PPT 插圖 | 1920×1080 | 眉題、大標、表格、清單同對照橫跨兩欄；承諾句、導言、結論同 CTA 左右配對。內容垂直置中，頁尾貼底。 |

同一份 HTML 切換版型可以睇到重排。用圖片嘅卡按該畫布另定焦點及留白，同時檢查正文、來源同 CTA。輸出比例由已保存嘅版型設定決定。

## 字數預算（35px 正文 ≈ 手機 12.6px）

| 位置 | 每行上限 |
|---|---|
| 封面 `.headline .second`（135px） | 6 字 |
| 封面 `.headline .first`（94px） | 9 字 |
| 內容卡 `.headline`（83px） | 11 字 |
| 懶人包 `.headline`（70px） | 13 字 |
| 中層標題（`.row-copy h3`、`.branch h3`、`.cover-promise`） | 19 字 |
| 正文、表格、清單說明 | 23 字 |
| 說明句（`.limit-note`、`.privacy`） | 32 字 |

超了就換行或減字，不要降字級——降字級等於退回手機看不清的老問題。

## 選版規則

- **開場**：`cover`。**收尾**：`end`。
- 中間 4–6 張從 `statement` / `number` / `table` / `compare` / `rules` 挑，**同款不連續**。
- 一張卡只講一件事。兩個重點就拆兩張。
- **每三張要有一張「有數據」的**（`number` 或 `table`），否則整條 feed 會變成語錄。
- 節奏：文字重的（`table`、`pack`）之間插留白多的（`statement`、`cover`）。
- **IG 模式跟七段完播結構**（見 [`traffic.md`](traffic.md) 第五節）：封面停手 → 認同 → 反轉 → 證據 → 拆解 → 行動 → 收尾。

## 卡片 class 對照

| class | 用途 | film |
|---|---|---|
| `card photo cover` | 封面 | `.photo`：相片做主角 |
| `card photo end-shot` | 收尾 | `.end-shot`：左欄壓深放 DM |
| `card info` | 資訊卡 | `.info`：scene 退到 .84，綠色做主角 |
| `card info pack` | 懶人包 | 同 `.info`，字級整體收細一級 |

**`cover` class 唔可以漏**——`.card.cover .headline .first/.second` 靠佢生效，
漏咗 94px／135px 會跌到 83px，而 `check-fit` 唔會報錯（`check-hook.py` 會捉）。

---

## C1 · `cover` 封面

```
頂欄 → kicker（保單重複審視 2026.10）→ .headline .first（94px）→ .second（135px 淺赭）
     → .cover-promise（49px）→ .hero-sub（左邊細線）→ .bottom-note → 刻度 → metadata
```

- `.first` 交代情境，`.second` 負責**停手**，`.cover-promise` 交代睇完得到咩。三行唔可以講同一件事。
- `.hero-sub` 用 `border-left` 細線掛一句補充，例如 `三份保單，47 條條款。｜邊 11 條重複？`
- `.bottom-note.en` 寫 `Swipe left to audit →`（mono，拉丁字距）。
- metadata 用三個真實數字：`3 POLICIES · 47 CLAUSES · 11 DUPLICATED`。
- **主標要中 Hook 三選一**：數字、人群或「你」、問號或反轉詞。八式句型見 [`traffic.md`](traffic.md) 第三節。
- 字數硬預算：`.first` ≤ 9 字、`.second` ≤ 6 字、`.cover-promise` ≤ 14 字。停手力同字數成反比。

**適合**：每篇第一張，永遠。
**不要**：在封面放表格；寫陳述句做 hook；用「平靜帶笑」做封面表情。

---

## C2 · `statement` 宣言

```
頂欄 → kicker → .headline .first + .second（83px）→ .lead（36px）→ .hand-note（38px 手寫）
```

- 一句核心主張，不超過兩行。第二行就是轉折。
- `.hand-note` 是「補一刀」，不是重複大標。全卡只有呢一句用手寫體。

**適合**：立場、價值觀、反潮流觀察。
**不要**：連續兩張宣言。

---

## C3 · `number` 數字

```
頂欄 → .headline（83px，<br> 斷行）→ .lead → .date-threshold（160px 數字 + 25px 標籤）→ .limit-note
```

- 數字必須有出處（寫在 metadata 的 `SOURCE · 保單原文 2026.03`）。
- `.date-threshold` 用 `align-items:end` 令數字同標籤貼同一條底線，下面有一條 `--hair` 橫線收尾。
- 單位用 `<small>`（`.date small` 半字級），數字同單位之間留 2px。
- 說明句用「你嘅⋯⋯有三成四係重複嘅」的口語，不要寫成報告語氣。

**適合**：比例、增幅、差距。**這是最能建立「數據人」人設的一版。**

---

## C4 · `table` 明細

```
頂欄 → kicker → .headline .first + .second → .right-table（表頭 + 3–4 行）
```

- **一定要有 `.headline` 領句**。表格本身撐不起一張卡，上半空了就會變成「小字浮在大空間」。
  領句寫表格的結論，不是描述：`三份保單，｜兩份重複。`
- 最多 4 行（含合計）。第 5 行開始客戶不會讀。
- 三欄固定 `1.05fr 1fr .8fr`：`.rowname`（40px 襯線 + `small` 27px 副行）／`.what`（26px 楷體）／`.state`（40px 襯線）。
- 問題格用 `.state.hit`（淺赭），只在「重複」那一欄用。
- 最後一行放合計或結論（`合計 ｜ 有效保障 ｜ 66%`），讓表格自己收尾。

**適合**：保單盤點、費用拆解、選項對比。
**不要**：把表格當成內容本身——它要支撐一句結論。

---

## C5 · `rules` 清單／行動

```
頂欄 → kicker → .headline .first + .second → .editorial-list（3 條 .entry）
```

- 三條，每條：`.index`（47px Cormorant，淺赭）＋ `.row-copy h3`（43px 襯線）＋ `p`（35px 楷體）。
- `.entry` 係 `97px 1fr` 兩欄 grid，編號同文字對齊頂線，唔好置中。
- 第三條最好帶一個可計算的結果（`減走重複，保費落返 34%`）。

**適合**：方法論收束、框架、checklist。

---

## C6 · `compare` 對照

```
頂欄 → .headline（<br> 斷行）→ .branches（兩欄）→ .limit-note
```

- 左欄 `.branch-muted`（主張色降一級），右欄 `.branch`（`.verdict` 用淺赭），形成「被糾正」的視覺。
- 每欄：`.branch h3`（49px 襯線）→ `.verdict`（27px，`〔 〕` 包住）→ `.branch-text`（35px）。
- 兩欄之間用 `border-left` 細線分隔，唔好用色塊。
- `.limit-note` 結論行：兩欄下面一句 29px，上面有一條 `--hair-soft` 橫線。
- 對照的是**認知**，不是產品。左邊寫客戶的誤解，右邊寫實際機制。

**適合**：破除迷思、認知落差。
**不要**：拿同業產品做對照（合規風險）。

---

## C7 · `end` 收尾

```
頂欄 → kicker（每週 3 個深度審視名額）→ .headline .first（73px）+ .second（96px 淺赭）
     → .invite（35px）→ .dm（49px，左邊淺赭細線）→ .privacy（29px）
```

- `.dm` 是**一行字加一條細線**，不是按鈕：`DM「審視」`。
- `.privacy` 補一句降低壓力的話：`我會先問你三個問題，唔會一開口就講產品。`
- 邊界感就是這樣做出來的：不催、不逼、給名額。
- **IG 模式要寫留言關鍵字**：`DZ_TRAFFIC.cta` 嘅字眼必須出現喺收尾卡上（`check-hook.py` 會驗），並講明送咩——送嘅必須係公開資料或自查表。
- **模式 B 唔用留言關鍵字**，改用一句生活場景問題。

**適合**：每篇最後一張。
**不要**：放 WhatsApp 號碼大字、放價格、放「立即報名」、只寫「DM 我傾」而冇誘因。

---

## P1 · `pack` 客戶懶人包（單張）

```
頂欄（懶人包 · 主題）→ kicker（3 分鐘讀完）→ .headline（70px，<br> 斷行）→ .lead（33px）
→ .editorial-list（3 條，字級收細）→ .sowhat（同你有咩關係）→ .take（一句講完）
→ 刻度 → .src（來源 + 免責）
```

- 事實**只有三條**，每條：`.index`（38px）＋ `.row-copy h3`（37px）＋ `p`（32px）。
- `.sowhat` 用左邊淺赭細線掛一句「同你有咩關係」；`.take` 用橫線分隔，寫一句講完。
- `.src` 是**執照**：`資料來源：〈機構全名〉｜YYYY.MM`（`.src-t`）＋ 帳號（`.src-h`）＋ `.disc` 免責句。沒有就不准交付。
- 客戶姓名、保單號一律不可出現——圖會被轉發給家人。

**適合**：新聞解讀、政策、MPF、醫療、稅務。
**不要**：超過三條事實；客戶不會讀第四條。

---

## 輪播三頁結構（懶人包 3 張版）

`cover`（相片封面，大字）+ `pack` 或 `table`（重點）+ `end`（結論，軟性或引導）。

三頁都要有 `.src`——封面也會被單獨截圖轉發。
出懶人包時把 `DZ_CONFIG.mode` 改成 `'pack'` 再跑全部檢查（`check-source.py` 只在 pack 模式生效）。
