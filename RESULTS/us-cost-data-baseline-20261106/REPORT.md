# 富邦複委託費用、ETF 資料驗收與合成帳務

2026-11-06（台北）｜`us-cost-data-baseline-20261106`｜固定 INPUT `9939f62519d9bf5ba1d1cf3396feb78de77c8e0e`

已核實現行富邦一般網路單、2017–2025 SEC Section 31 分段表、FINRA TAF 會員費率及富邦 2024 年入帳時程。合成帳務已實作。QQQ／SPY 原始行情及權益資料尚無可驗收的輸入，兩個基準的終值、CAGR、逐年績效、回撤、換手與容量維持 UNKNOWN。

## R0 費用

- 富邦一般網路單現行佣金為成交額 0.25%，免低收，佣金四捨五入至美分，賣出交易所費向上進位至美分。相同成交額各 USD 10,000，以富邦現行公開費率計，買佣 USD 25、賣佣 USD 25、賣出交易所費 USD 0.21。25 bps 不代表使用者議價費率，也不證明歷史期間一律同率。2024 年另有電子單免低消活動延長公告。部分成交如何合併、實收、優惠、歷史佣金仍待核。 [富邦現行表](https://www.fbs.com.tw/OverseasStocks/OverseasStocks) · [2024 免低收公告](https://www.fbs.com.tw/wcm/new_web/trade/trade_20231124_795541.html)
- SEC 的 10 個費率區間及逐列原文保存在 [Section 31 CSV](../../DATA/SEC_SECTION31_2017_2025.csv)，單位是每 USD 100 萬 covered sales 的美元數。符合指定清算條件時按市場交割日找 charge date，其餘普通 covered sales 按交易日。這是 SRO 對 SEC 的費率。富邦 2024-05-20 交易、05-22 市場交割的公告證實富邦當次轉收變更與交割日對應。按 USD 10,000 賣出，該事件前後的交易所費為 USD 0.08 → 0.28。SEC 2025-05-14 起為零，富邦 2025 年當次生效的公告未取得，現行富邦公告僅證明 2026 年調升前為零。 [SEC Rule 31](https://www.sec.gov/files/rules/final/34-49928.htm) · [SEC 轉收說明](https://www.sec.gov/rules-regulations/fee-rate-advisories/section-31-transaction-fees-basic-information-firms) · [富邦 2024 費率公告](https://www.fbs.com.tw/wcm/new_web/trade/trade_20240430_444907.html)
- FINRA 股票賣出 TAF 會員費依交易日分段。2017–2021 每股 USD 0.000119、每筆上限 USD 5.95。2022 為 0.000130／6.49，2023 為 0.000145／7.27，2024–2025 為 0.000166／8.30。富邦向客戶轉收 TAF 尚無證據，牌告情境不額外扣。 [FINRA 2012](https://www.finra.org/sites/default/files/NoticeDocument/p127210.pdf) · [FINRA 2022–2024](https://www.finra.org/sites/default/files/2020-10/SR-FINRA-2020-032.pdf) · [FINRA 2025](https://www.sec.gov/files/rules/sro/finra/2024/34-101696.pdf)
- 市場交割、富邦客戶扣款／撥款與實際買力是不同時間。富邦自 2024-05-28 買進扣款仍為 T+1、賣出撥款由 T+3 改 T+2。其公告顯示 2024-05-24 成交的買進在 05-27 扣款（美股休市），賣出 05-30 撥款，市場則在 05-29 交割。歷史富邦日曆與可否先用賣出款，仍需券商或帳戶證據。 [富邦交割公告](https://www.fbs.com.tw/wcm/new_web/trade/trade_20240430_465785.html) · [DTCC 轉換日](https://www.dtcc.com/-/media/Files/PDFs/T2/T1-Conversion-Document-March-2024.pdf)

現行牌告套歷史是固定佣金的反事實情境，實收另立。價差與滑價需有對應時段的報價、委託型態和成交價。只有日線時可做明示假設的價格路徑比較，無法校準價差或市場衝擊。歷史逐期佣金、個人條款及滑價未核，沒有設定總 bps。

## R1 小切片與准入

| 來源 | 本次證據 | 可用範圍與缺口 |
|---|---|---|
| 基金 2025 年度申報 | 截至 2025-09-30 的會計年度，每單位淨投資收入分配為 QQQ USD 2.84、SPY USD 7.25。以瀏覽讀取 Financial Highlights。工作區對兩份原件下載各一次均回 HTTP 403，未取本地原件及 SHA | 可作基金身分與財年股息總額的交叉校驗。財年合計和 NAV 無法提供日 OHLCV、逐筆股利或富邦入帳。 [QQQ 年報](https://www.sec.gov/Archives/edgar/data/1067839/000119312525249697/d29525dn30b2.htm) · [SPY 年報](https://www.sec.gov/Archives/edgar/data/884394/000119312525297563/d18808dn30d.htm) |
| Invesco 分配公告 | 歷史列 QQQ 2025-09-22 除息／記錄、10-31 支付，USD 0.69395／股。僅作歷史文件抽查 | 發行人支付日與富邦實收日分開。持倉資格、實收與完整事件表尚未驗收。 [Invesco QQQ](https://www.invesco.com/us/en/financial-products/etfs/invesco-qqq-trust-series-1.html) |
| Alpaca 歷史 SIP | 文件列 Basic 自 2016 年可查歷史。原始值需指定 `adjustment=raw`，全市場聚合需 `feed=sip`。對 QQQ／SPY 2025-09-18 至 09-23、`asof=2025-09-23` 的無憑證探查回 HTTP 401、172 bytes，沒有可解析的日線。此環境未配置已授權的憑證對 | 有合法授權後可測的免費候選。請用已授權匯出或本機資料權限，實測範圍與條款仍待核。 [方案](https://docs.alpaca.markets/us/docs/about-market-data-api) · [SIP 歷史權限](https://docs.alpaca.markets/us/docs/market-data-faq) · [API 欄位](https://docs.alpaca.markets/us/reference/stockbars) |
| Stooq 及其他公開頁 | Stooq QQQ 2025-09-22 至 09-26 一次請求 HTTP 200，796 bytes HTML，無目標日期日線列。Nasdaq 公開站條款限制資料抽取供資料分析軟體。Alpha Vantage 完整 raw 日線需付費 key，免費 compact 只有近期 100 筆 | Stooq 未取得資料和授權；Nasdaq 公開頁不匯入；Alpha Vantage 免費路徑不能覆蓋期間。 [Stooq 試取頁](https://stooq.com/q/d/?s=qqq.us&c=0&d1=20250922&d2=20250926&i=d) · [Nasdaq 條款](https://www.nasdaq.com/legal) · [Alpha Vantage](https://www.alphavantage.co/documentation/) |
| A 家族 PIT | SEC EDGAR 可做按 accession、受理時間與版本的財報來源。Massive 免費 bars 只追溯約兩年。Norgate 有退市及歷史指數成分的付費層級，歷史產業分類無涵蓋 | 需要歷史可交易池、ticker/lifecycle、實際退市處置和完整權益，再做 PIT 財務。沒有採用今日成分、產業分類或現有持股回填。 [SEC EDGAR](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) · [Massive 覆蓋](https://massive.com/knowledge-base/article/how-much-historical-stock-data-does-massive-have) · [Norgate 限制](https://norgatedata.com/data-package-faq.php) |

資料 manifest 仍為 `NO_ADMITTED_DATA`，本輪只有文件交叉核對與失敗回執。短債 ETF 未接入。日曆先核兩次制度切換的雙交割樣本，沒有認證 2017–2025 全期交易／清算／富邦客戶日曆。研究輸入截止 2025-12-31，2026 行情未取得或用於候選評價。2025 權益若次年才入帳，年末列應收，不視為 2025 可買資金。

## R2 合成帳務驗證

[現金帳務](../../CODE/cash_ledger.py)使用 Decimal、整股與已確認現金。成交當日記經濟股數和應收付，買進先保留本金與費用，賣出款及股利在提供的現金日才可使用。市場交割依日期與清算日曆，富邦現金日由已核資料逐票帶入。帳務按期初股數計普通除息，帳內拒絕重複成交、重複配息及倒退或重入日期。

獨立手算例為 USD 101 起始，買一股 100 加費用 1 後可動用 0、NAV 100。賣 110 扣 1 後應收 109，撥款前不可回補，撥款後重買 100 加費用 1，最後現金 8、持股一。驗證 2017-09-01 和 09-05 同於 09-07 交割、2024-05-24 和 05-28 同於 05-29 交割，以及 2024-05-24 賣出依富邦公告在 05-30 才列可動用。年末案例以 2025 應收驗算，拒絕推進 2026 帳戶日期。 [DTCC 2017](https://www.sec.gov/comments/s7-22-16/s72216-15.pdf) · [DTCC 2024](https://www.dtcc.com/-/media/Files/PDFs/T2/T1-Conversion-Document-March-2024.pdf)

[切片驗收器](../../tools/check_etf_slice.py)校驗 2016 暖機至 2025 的輸入日期、兩檔日期一致、正數 OHLCV、區間合理性及重複，輸出正規化檔 SHA。它需要獨立已核交易日序列，不能靠價格檔自己聲稱完整，也不從欄名推斷 unadjusted。帳務仍缺真實資料介接、券商可賣股數、分割／合併等事件處理、可持久化恢復及實際成交模型，本次不以合成結果代替 R3。

## 第一個決策點

建議先採**已授權的免費歷史 SIP 匯出**，用 QQQ／SPY 2025-09-18 至 09-23 小切片核對原始 OHLCV、股息日期和欄位，再擴到 2017–2025。可提供既有來源名稱與可讀本機檔案，保留原始匯出及授權範圍。切片需 `date,symbol,open,high,low,close,volume`、美東 session、`raw` 及 feed 說明。個人化費用並行補一買一賣的去識別欄位：交易日、交割／入帳日、幣別、股數、成交金額、佣金、賣出費與其他費用。可用數值或去識別匯出，不需要帳號、憑證或整份持倉。

若沒有可授權的免費匯出，才比較付費方案的歷史覆蓋、事件與授權代價。若使用者只要公開牌告情境，可在行情准入後先重算標明限制的 QQQ／SPY 帳戶。前者解資料權利與覆蓋，後者只解成本假設；兩項缺口要分開。Writer 為 C_AIStock_11，待上述實質輸入後由同一研究線接續。
