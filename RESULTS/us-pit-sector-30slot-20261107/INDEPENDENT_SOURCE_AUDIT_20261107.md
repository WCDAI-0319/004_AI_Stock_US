# 004｜歷史上市名單免費來源獨立交叉查核（2026-11-07）

> 性質：本主對話獨立公開資料查核，供原 `C_AIStock_11` 既有工單接續參考；不是原 Codex executor 的原生回執，不取代 `REPORT.md`／`CODEX_JOB_STATE.md`，不更動主工單、研究 scope、2026 封存或正式驗收。

## 結論

找到了不用付費、可提供多年歷史 S&P 500 股票池的公開資料，但**不能直接把後來重建的成分表當作歷史當日真正可知的 ticker 與產業分類**。三個公開來源在 2017 年的名單有材料性不一致，而且其中一份把 2022 年才生效的 `META` 代碼寫進 2017 年月度歷史名單。現階段可用於「標示代理的狹窄大盤股探索」，不能宣稱正式 `PIT_TOP5_30SLOT_CANDIDATE_TABLES_READY`。

## 已實際讀檔的公開來源

1. [lawcal/sp500-components-history](https://github.com/lawcal/sp500-components-history/blob/main/data/components_history.csv)：有效日期、ticker、CIK、產業、`created_at`，Git Blob SHA `a7149abb932fbcd2bb27b2e76885dd6f7486c2ee`；1006 筆資料列。其時間區間、回填的歷史 ticker 和 `created_at` 必須二次驗證。
2. [epicycloids/sp500-tickers](https://github.com/epicycloids/sp500-tickers/blob/master/S%26P%20500%20Historical%20Components%20%26%20Changes%2808-17-2024%29.csv)：1996–2024 歷史事件快照，Git Blob SHA `78941f4d98db776c9f7e0cf30d7a2e6b61aae137`；最後事件日期 2024-07-08，**不能延用其 2024Q3 名單來代表 2025**。
3. [pierrebrunelle/sp500-historical-constituents](https://github.com/pierrebrunelle/sp500-historical-constituents)：提供 2016–2026 月度重建快照；已實讀 `data/spy201701` SHA `69755747c6f477dd89a654e02aabd0a6fb870940`、`spy202001` SHA `54106a12437805f4c46854658dba36ed546ee362`、`spy202301` SHA `420c141cf0efff21e0b59560579d516a4c77ac67`、`spy202501` SHA `2774fe5993773f53af942095d42c7403b726c9de`。不是原生交換所逐日目錄。
4. [Alpha Vantage 官方文件](https://www.alphavantage.co/documentation/)：`LISTING_STATUS` 能按 2010-01-01 後指定 `date` 及 `active/delisted` 查詢歷史股票／ETF 名單；需免費 API key，**沒有提供完整 CIK、歷史換碼與產業身分證據**。需先按授權、額度與真實欄位做小規模驗收，不自行假定已獲授權或取得資料。

## 三來源交叉檢查結果

對每個比較日期，lawcal 以 `date_added <= asof < date_removed`（空缺 `date_removed` 視仍在表中）重建；移除日期欄的 `*` 以測試用字串移除，故僅為診斷而非有效時點認證。epicycloids 選 `asof` 前最近一筆事件快照。pierrebrunelle 直接取該月提供的快照。數字代表「來源記錄筆數」，**不代表已真實確認當日可交易的正式名單**。

| asof | lawcal | epicycloids | pierrebrunelle | lawcal vs epi. 交集 | lawcal 事後新增(`created_at > asof`) |
|---|---:|---:|---:|---:|---:|
| 2017-01-01 | 538 | 506 | 509 | 497 | 37 |
| 2020-01-01 | 529 | 505 | 506 | 504 | 24 |
| 2023-01-01 | 515 | 503 | 503 | 503 | 12 |

2017 年第一季 lawcal 與 epicycloids 有 **41 筆 lawcal-only、9 筆 epicycloids-only**，不能挑一個來源自動補滿或以交集直接當作全市場分母；交集也可能漏正確標的。

**具體前視錯誤**：`pierrebrunelle/data/spy201701` 有 `META` 而沒有 `FB`。Nasdaq [2022-06-03 正式公告](https://www.nasdaqtrader.com/TraderNews.aspx?id=ECA2022-125) 說明 Facebook `FB` 要到 **2022-06-09** 才變為 `META`。2017 使用 `META` 當代碼是後見回填。lawcal 2017 時點也出現例如 `FI` 等需要另核歷史公司／股別的名稱。單個漂亮的 500 檔表並不能證明「2017 可買這些 ticker」。

## 對現行任務的可操作處理

- **不要覆蓋原 36 季正式驗收**：前述名單僅是 `PROXY_UNIVERSE`，不標 `PIT_VERIFIED`。2016 暖機、2017–2025 研究、2026 封存及 USD100000 帳務規則原樣保留。
- **優先不用付費的狹窄探索**：以歷史 S&P 500 成分候選（另列 ETF 真正成立日）作可追溯子池，對每季個股先用 `CIK` 身分連接原 SEC filing-time SIC + Form 3/4/5，並在已取得的四個市場截面做舊碼／現碼交叉驗證。原始來源缺口一律 `UNKNOWN`；在缺身分證據時不賦予可交易資格。
- **錯誤護欄**：`symbol_asof` 必須有決策日以前的交易所/SEC/基金正式日期證據；事後名稱標 `FUTURE_ALIAS_QUARANTINE`。`sector_asof` 亦須當時可見；現存 GICS/今日主題不可倒填2017。Ticker 同名異 CIK、公司合併和 ETF 不互相誤連。
- **交付順序**：先做四日期的可用比例、重命名/退市負例及各類別缺失分母；若真正可核足夠才擴為36季度的代理排序／30 Slots，明確分開已驗與代理的名單及每季缺漏。不要回頭重跑已完成24組固定小名單時機情境。
- **正式阻塞仍在**：未取得可重播的36季度當期上市身分、ETF分類、產業財務時間及完整價量/帳務，則維持 `PIT_UNIVERSE_SOURCE_GAP`。若免費來源不足，僅阻擋正式通過／定版，不阻擋可合法標註限制的探索。不要申請付費、修改券商或觸發實盤。

## 本次能力邊界

此獨立查核**確實讀取公開 GitHub 文件及檔案**，並核對上述筆數與名稱。但本 ChatGPT 回合無法呼叫原 Codex 的 `followup_task`，也無法讀取原 `DATA/local` 巨型 ZIP；此檔為新增之來源稽核，非原生 Codex 已接續或跑完36季度的宣稱。原任務 STATE/REPORT/執行緒未改。
