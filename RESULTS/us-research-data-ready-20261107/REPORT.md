# 004 美股資料開研驗收

2026-11-07，**BLOCKED**。在 NT$0、可在本機研究及 2016–2025 的要求下，尚未驗收任何單一完整行情來源，也未取得逐日歷史證券主檔。保留 Nasdaq、NYSE 普通股和合格 ADR，以及主要交易所 ETF 的原範圍。前案來源及本機證據庫續用作交叉核對。

## Alpaca 優先查核

- Basic 官方資料文件列 2016 起的歷史股票及 ETF 資料，FAQ 說可免費查早於 15 分鐘的 SIP，Paper Only 文件卻說此類帳戶僅享 IEX 使用權。一般條款允許個人非商業用途，另有交易所資料條款。須核對適用帳戶的歷史 SIP 及本機保留權。IEX 單一場地量會改變成交額過濾結果。 [方案](https://docs.alpaca.markets/us/docs/about-market-data-api) · [SIP FAQ](https://docs.alpaca.markets/us/docs/market-data-faq) · [Paper Only](https://docs.alpaca.markets/us/docs/paper-trading) · [條款](https://alpaca.markets/disclosures)
- 現有瀏覽器沒有登入，官網註冊畫面要求姓名、稅務居住地、信箱和密碼。本機環境沒有 Alpaca 憑證。以 `feed=sip&adjustment=raw&asof=-` 匿名查 2016-01-04 的 AAPL／SPY，實測 HTTP 401。沒有完成身份驗證，故 2017–2025 行情覆蓋、退市資料和本機留存權限仍未判定。 [Alpaca 註冊入口](https://app.alpaca.markets/signup) · [歷史日線規格](https://docs.alpaca.markets/us/reference/stockbars)
- 已建 `python -m tools.probe_alpaca_history`。取得合法免費授權及憑證後，用 `--local-use-authorized` 查 13 個歷史日期。涵蓋 ROKU 上市、AAPL 拆股、QQQM 上市、FB／META、SIVB／SBNY 與 Fiserv 改碼轉板。回執分列預期有列卻未回傳、預期無列卻回傳，拒絕 2026、異日資料及分頁不完整的樣本。此程式只驗收樣本。Alpaca Assets 目前無歷史日期參數，歷史日線的 `asof` 為代號對應功能。公司行動 API 亦不保證建立時間。 [Assets 規格](https://docs.alpaca.markets/us/reference/get-v2-assets-1) · [公司行動規格](https://docs.alpaca.markets/us/reference/corporateactions-1)

## 免費替代來源

| 來源 | 已核條款或實測 | 判定 |
|---|---|---|
| Twelve Data Basic | 官方文件列免費次日美股綜合日線，`adjust=none` 可要求不調整。公開試用 AAPL 實得 2016-01-04 至 2025-12-31 共 2,514 個唯一日期，與既有 SPY 交易日代理逐日一致，正量 OHLC 結構全數通過。AAPL 2020-08-28 同日改用 `adjust=splits`，價格約為原價四分之一，量為四倍。2023-03-08 至 03-09 的 SIVB 用同一試用金鑰查詢回 HTTP 401，明示 demo 限初步熟悉。 | 免費正式帳戶的退市股、全部 ADR／ETF、長期本機儲存及非展示運算仍未驗證。AAPL 的期間與拆股測試無法獨立確認完整市場的成交量口徑。 [美股範圍](https://support.twelvedata.com/en/articles/9935903-us-equities-market-data) · [日線參數](https://twelvedata.com/docs/markets/market-state) · [官方試用說明](https://support.twelvedata.com/en/articles/5335783-trial) · [條款](https://twelvedata.com/terms) |
| Tiingo Starter | 每月 500 個不同代號。官方代號規格明列 EOD 退市價量支援尚未被重新使用的代號，部分舊代號沒有價格。前案匿名價量回 HTTP 403。 | 跨月下載可處理額度，無法補足官方已列的歷史代號缺口。 [方案](https://app.tiingo.com/pricing/) · [代號規格](https://www.tiingo.com/documentation/appendix/symbology) |
| Databento | 股票產品標示 2018 起，較新的 EQUS.MINI 從 2023-03-28 開始，2018 前美股回填仍列於路線圖。新戶額度 US$125。 | 公開涵蓋範圍缺 2016 暖機與 2017。 [股票產品](https://databento.com/stocks) · [EQUS.MINI](https://databento.tech/blog/databento-us-equities-mini-now-available) · [回填計畫](https://roadmap.databento.com/b/n0o5prm6/feature-ideas/backfill-us-equities-history-before-2018) |
| QuantConnect | 歷史證券主檔可在雲端免費使用。本機全量日線及主檔官方標價分別為 US$2,136／年及 US$600／年，另有組織方案。 | 雲端使用權未提供本案的零成本本機整包。 [雲端主檔](https://www.quantconnect.com/data/quantconnect-us-equity-security-master) · [本機價目](https://www.quantconnect.com/docs/v2/lean-cli/datasets/quantconnect/us-equity) |

另以官方文件重核，Massive Stocks Basic 日線為滾動兩年，FMP 免費股價歷史最多五年，Alpha Vantage 免費未調整日線最多最近 100 筆且沒有歷史日期查詢參數。三者均無法在免費方案取得指定全期。 [Massive 歷史範圍](https://massive.com/knowledge-base/article/how-much-historical-stock-data-does-massive-have) · [FMP 免費範圍](https://site.financialmodelingprep.com/how-to/how-to-create-a-financial-modeling-prep-account) · [Alpha Vantage 日線](https://www.alphavantage.co/documentation/#daily)

Twelve Data 試用原始回應僅在記憶體驗證。各日期、HTTP 狀態、回應 SHA-256 和摘要留在 Git 忽略的 `DATA/local/us-research-data-ready-20261107/`。全期 AAPL 回應 SHA-256 為 `397823ec1cc9b1b72463ad3ad3e089636b5e131aff4a080946ddeb26961db16c`。本輪未建立正式來源 manifest。查核排除了數條不合格路徑，Alpaca 與 Twelve Data 的免費授權帳戶仍待驗，無法據此斷言不存在合格免費方案。

## 四個歷史年份的獨立查核

下表的 CTA 為當日正成交量代號，未按本案股票池資格篩選。Nasdaq 以各原件標記或名稱代理分類，2017 的普通股與 ADS 為名稱代理。不同日期的 Nasdaq 與 CTA 欄分別保留。

| 年份 | Nasdaq 參考名單日期 | 普通股或普通股代理／ADS／ETF | CTA 正量日期及代號數 |
|---|---|---:|---:|
| 2017 | 09-12 | 2,395／101／331 | 01-03，4,472 |
| 2020 | 01-30 | 2,561／161／398 | 01-02，4,685 |
| 2023 | 未取得可用逐日截面 | UNKNOWN | 03-13，5,343 |
| 2025 | 11-28 | 3,168／192／1,065 | 11-28，6,213 |

- 2017-09-12 實查 AAPL、BIDU、QQQ 有列，ROKU 未列。Roku 的 Class A 普通股 09-28 才開始公開交易。 [Roku 年報](https://www.sec.gov/Archives/edgar/data/1428439/000156459018004134/roku-10k_20171231.htm)
- 2020-01-30 的盤前資料有 QQQ、未列 QQQM。發行人公告 QQQM 於 10-13 上市。 [Invesco 公告](https://www.invesco.com/us-rest/contentdetail?contentId=e9082eca3dad2610VgnVCM1000006e36b50aRCRD)
- 2023-03-09 的 Alpha Vantage 歷史名單漏掉 SIVB 和 SBNY 普通股，仍採上一輪核對的交易所停牌與退市時點。2023 的 Tape C 名錄與可交易狀態未能全量核對。 [前案事件證據](../us-complete-market-data-20261107/REPORT.md#全期-sec-退市申報索引)
- 2025-11-28 的 Nasdaq 盤前名單有 FISV 及 QQQM，沒有 NYSE 舊代號 FI。Fiserv 於 10-29 公告 Class A 普通股轉至 Nasdaq、預計自 11-11 用 FISV 交易，公告另列轉板債券，須按股別分開。 [Fiserv 公告](https://investors.fiserv.com/news-releases/news-release-details/fiserv-announces-transfer-stock-exchange-listing-nasdaq)
- 四個 CTA 日期都有 SPY 正量。2020、2023、2025 原件直接列 NYSE Arca 或 ARCA，2017 摘要僅標示 Network B，無法以當日該欄確認交易所。各截面無法推出完整 ETF 名單。

CAT 官方免費 Symbol Master 只公布當前交易日盤前、盤中、盤後版本，公開文件未列歷史下載。外部網頁典藏介面三個歷史日期的請求均回 HTTP 429，未取得原件，不能據此判定無典藏。Nasdaq Daily List 有全期歷史，官方目前列為訂閱及安全存取。2026-11-05 公告中的部分免費資料屬未來遷移計畫。NYSE 集團的歷史主檔及公司行動有正式產品，現有免費樣本不足以重建逐日母體。 [CAT 參考檔](https://www.catnmsplan.com/reference-data) · [Nasdaq Daily List](https://www.nasdaqtrader.com/Trader.aspx?id=DailyListPD) · [Nasdaq 遷移公告](https://www.nasdaqtrader.com/TraderNews.aspx?id=DTN2026-26) · [NYSE Security Master](https://www.nyse.com/data-products/catalog/nyse-group-security-master)

## 尚未執行的最終驗收

全期覆蓋率的正確分母須由逐日有證據的上市、證券類別及可交易狀態形成。仍缺合格來源、連續逐日身分、完整歷史價量及公司行動，無法輸出真實排序。取得資料後，以盤前所知資格和上一完整交易日的未調整收盤判斷股價門檻。20 日平均成交額須使用同一交易範圍的實際成交金額或可對帳的等價欄位。動能和均線用當時可知的公司行動作價格銜接，再以固定的 20／60／120／252 日窗口驗證。門檻敏感度先固定股價 USD 3／5／10 和平均成交額 USD 500 萬／1,000 萬／2,000 萬，九組只作資料讀取與名單敏感度對照。研究參數未定版。2026 行情未讀取。

## 續查 Twelve Data 退市目錄與 SEC MIDAS

Twelve Data 的官方公開 `demo` 可實測 `/stocks` 與 `/etf` 目錄的 `include_delisted=true&show_plan=true`。SIVB、SBNY、TWTR、SPY 及已清算 ETF VFLQ 均有一筆精確代號列且標 Basic。SIVB 的對照請求將 `include_delisted` 設為 `false` 即回空列。舊代號 FB 及已關閉的 ETF CTRU 的相同查詢皆為 HTTP 200、零列。SIVB 和 VFLQ 回應帶交易所和識別欄位，沒有上市、退市或代號有效日期。目錄用於找到待驗標的，日期資格仍需獨立證據，計畫標籤亦需以實際日線回應驗證。兩份本機回執為 `twelve-reference-demo-receipt.json` 與 `twelve-reference-controls-receipt.json`。 [Twelve Data 目錄規格](https://twelvedata.com/docs/markets/market-state) · [VFLQ 清算原件](https://personal1.vanguard.com/pdf/form-8937-us-liquidity-factor-etf.pdf) · [CTRU 關閉公告](https://www.ark-funds.com/articles/etf/q3-2022-commentary-from-arks-cio)

官方 Basic 方案頁明載免費、內部非展示使用、每日 800 額度。仍需確認適用資料的留存期。註冊畫面要求姓名、信箱和密碼，建立帳戶會使服務條款生效。已確認入口，沒有可用帳戶或已授權金鑰。可先由使用者完成 Basic 首次註冊或登入，接續驗 SIVB、SBNY、TWTR、VFLQ、CTRU 退市前的未調整日線、FB／META 歷史別名和本機留存權。 [Basic 方案](https://twelvedata.com/pricing) · [註冊](https://twelvedata.com/register) · [條款與留存](https://twelvedata.com/terms)

SEC MIDAS 提供歷史逐檔每日活動統計。官方樣本按月使用 CRSP 的普通股及 ETP 分類，名單有三至四週延遲，交易觀測從 09:35 開始並排除部分特殊與 IPO 停牌交易。欄位含排名及股數，未列 OHLCV 所需價格及盤前證券資格。2023 Q1 官方 ZIP 的程式請求回 HTTP 403，另經官網正常點擊但未確認本機原件。可用於部分歷史成交覆蓋核對，未能補齊逐日股票池。 [SEC 個別證券統計](https://www.sec.gov/data-research/sec-markets-data/marketstructuredata-security) · [SEC 統計方法](https://www.sec.gov/featured-topics/market-structure-analytics/market-activity-report-methodology)

## 優先驗證 QuantConnect 免費雲端

同工單續辦將 QuantConnect Cloud 列為首選。免費組織官方提供各一個回測與研究節點。AlgoSeek US Equities 文件列 1998 年起的歷史 SIP，涵蓋已下市與仍上市的普通股、ADR、ETF 等。QuantConnect Coarse Universe 官方列免費雲端、每日價格及量和 06:00 ET 的交付時間。行情可用標的、Coarse 回呼成員、盤前可交易資格及證券類別須分別實測。Morningstar 基本面股票池明文排除 ADR 和 ETF，ETF Constituents 是成分股資料。 [免費方案](https://www.quantconnect.com/docs/v2/cloud-platform/organizations/tier-features) · [AlgoSeek 歷史行情](https://www.quantconnect.com/data/algoseek-us-equities) · [Coarse Universe](https://www.quantconnect.com/data/quantconnect-us-coarse-universe-constituents) · [基本面範圍](https://www.quantconnect.com/docs/v2/writing-algorithms/universes/equity/fundamental-universes) · [ETF 成分資料](https://www.quantconnect.com/data/quantconnect-us-etf-constituents)

實機 Algorithm Lab 對當前瀏覽器顯示登入或免費註冊，註冊表單要求姓名、信箱及密碼，也提供 Google 登入。尚無已登入帳戶或現成的 QuantConnect 憑證。未建立雲端專案、未送出雲端計算，故節點實際容量、證券分類、全期完整度及真實排序皆待驗。續作的第一個外部條件是使用者完成一次免費登入或註冊。 [登入入口](https://www.quantconnect.com/login) · [使用條款](https://www.quantconnect.com/terms/)

已備 [雲端驗收程式](../../CODE/quantconnect_universe_probe.py)。登入後在 Free 組織的 Python 專案，以該檔作 `main.py`。在 Project 的 Parameters 依次設定 `audit-year` 為 2017、2020、2023、2025 並使用回測入口。2023 預設涵蓋兩家銀行停牌前後，其他窗口涵蓋 ROKU IPO、QQQM 上市與 Fiserv 轉板。記錄每日觀察與決策時間、穩定 ID 數、指定普通股／ADR／ETF 是否出現、未調整 SPY 日線的結構通過數。程式僅通過本機 Python 語法檢查。四組窗口的結果到位後，再驗同平台的完整股別分類、上市生命週期及 252 日訊號讀取與門檻敏感度。 [建立專案與參數](https://www.quantconnect.com/docs/v2/cloud-platform/projects/getting-started) · [執行雲端回測](https://www.quantconnect.com/docs/v2/cloud-platform/backtesting/getting-started)

## 固定小名單的日線與訊號驗證

依使用者縮小研究範圍的指示，另用固定小名單做探索。原全市場驗收獨立記錄。使用既有 Stooq 日線候選資料，2016 暖機、2017–2025 驗證，以 SPY 日線日期作交易日代理。2026 行情欄位未進入運算。

八檔在各自的有效起點至 2025-12-31 均與日曆對齊，每檔均通過唯一日期及正量 OHLC 結構檢查。兩檔 ETF 缺上市首日，探索從來源首筆可用日線起算。兩檔的首日日期已由交易所文件確認，其中一檔的最高、最低、收盤及成交量跨來源一致，開盤仍為 UNKNOWN。另一檔 ETF 缺 91 日，官方日終檔抽核六日均有成交。2025 年抽查三日的最高及最低一致，收盤及成交量皆不一致，未拼接。該 ETF 的 2020–2024 日線連續，可作獨立對照。另有一檔於研究區間無資料，未納入本輪。

| 決策日 | 使用的最後完整交易日 | 可計算 252 日動能的標的數 |
|---|---|---:|
| 2017-12-29 | 2017-12-28 | 4 |
| 2020-12-31 | 2020-12-30 | 5 |
| 2023-12-29 | 2023-12-28 | 8 |
| 2025-12-31 | 2025-12-30 | 8 |

各截面實際按 252 日調整價動能排序，並輸出 20／60／120／252 日均線及成交量對 20 日均量比。僅使用決策日前的資料。個別標的仍須按當時公布的財報驗證基本面資格。小名單通過訊號讀取，可用於探索；固定現今名單存在事後選樣偏差，結果不作歷史全市場選股或策略績效認證。

來源及本機驗證檔 SHA-256 如下。名單、逐檔結果及原始行情依保存政策留在本機。

- Stooq 原始壓縮檔：`cebc2bab22fdda0149cbaa83b019eb1e0c4adb4bdf46694b92f8372ce14930b8`
- 小名單訊號驗證：`307c86ac26c850aba47477db4c110296ff122d912524a932c327a4808c1b585d`
- 官方來源回執：`33674b25616461b5757cbb79e00421ffc13ab0a8b2266d2e20d4c4eb361c7da3`
- 價量交叉核對：`71d979c7f954c46cf7463851099e865a1ec9c966fd33eb8d1b0fb18d64826834`
