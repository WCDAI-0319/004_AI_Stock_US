# QQQ／SPY 歷史行情驗收

原工單 `us-etf-data-admission-20261106` 由 `C_AIStock_11` 在指定 Codex 聊天受理，沿用 [固定 INPUT](../../CENTRAL/CODEX_INPUT.md) 與富邦複委託 USD 100,000 口徑。行情准入狀態為 `BLOCKED`，卡在第一組樣本。

## 已核對的 2025 樣本條件

Nasdaq 與 NYSE 官方日曆均支持美東 2025-09-18、09-19、09-22、09-23 為正常交易日，09-20、09-21 為週末。[四日驗收檔](SESSIONS.txt) 可直接交給現有行情驗收器。[Nasdaq 2025 日曆](https://www.nasdaqtrader.com/content/technicalsupport/2025tradingcalendar.pdf) · [NYSE 2025 日曆](https://www.nyse.com/publicdocs/ICE_NYSE_2025_Yearly_Trading_Calendar.pdf)

| 美國掛牌 ETF | 除息日 | 股東名冊基準日 | 美國發行人付款日 | 每股稅前分配 USD | 富邦實際入帳日及淨額 |
|---|---|---|---|---:|---|
| QQQ | 2025-09-22 | 2025-09-22 | 2025-10-31 | 0.69395 | UNKNOWN |
| SPY | 2025-09-19 | 2025-09-19 | 2025-10-31 | 1.831114 | UNKNOWN |

QQQ 的美國日期取自 Invesco 美國配息表。2025-09-21 發行人公告交叉核對每股金額與美國 DTC 付款日。SPY 取自 State Street 美國工作簿 `dividend!B9195:G9195`，CUSIP `78462F103`，由主 Writer 重新讀取並核對。2025-09-19 ASX 公告交叉核對每股金額與美國付款日。兩份境外公告的當地時程排除於美國樣本。股利按除息資格分列，發行人付款與富邦實收各自留欄。後續用原始未調整價格搭配獨立股利帳務，避免重複計入。[Invesco 美國配息表](https://www.invesco.com/us/en/financial-products/etfs/invesco-qqq-trust-series-1.html) · [Invesco 2025-09-21 公告](https://www.invesco.com/content/dam/invesco/hk/en/pdf/third-quarter-distribution-announcement-20250921-EN.pdf) · [State Street 美國配息工作簿](https://www.ssga.com/library-content/products/fund-data/etfs/us/spdr-etf-historical-distributions.xlsx) · [State Street 2025-09-19 公告](https://announcements.asx.com.au/asxpdf/20250919/pdf/06pdrwkmn05pd7.pdf)

2025 日曆與單期公告是公開查核文件，原件保存在 Git 忽略的 `DATA/local/us-etf-data-admission-20261106/`。State Street 多期工作簿僅在記憶體核對指定 2025 列，沒有保留全期工作簿。下表為來源回應 SHA-256，取得時間為 UTC，HTTP 均為 200。

| 來源及定位 | 取得時間 | SHA-256 |
|---|---|---|
| Nasdaq 2025 日曆，九月，`NASDAQ_2025.pdf` | 2026-11-05 17:36:45 | `fb761082d449ef76461d2ca8448ccebb79862a0acd124fad2e914469c9086037` |
| NYSE 2025 日曆，九月，`NYSE_2025.pdf` | 2026-11-05 17:36:44 | `3e8b540ad74474bc12a0aba473dbca28f37e0a5c1795cf66701b9a506a34226e` |
| Invesco 2025-09-21 公告，第 1 頁，`INVESCO_QQQ_20250921.pdf` | 2026-11-05 17:36:44 | `fad275e46134649258ade6a5f95a98f5c3e2805b302f167843fe3dea768fecd9` |
| State Street 2025-09-19 公告，第 1 頁，`STATE_STREET_SPY_20250919.pdf` | 2026-11-05 17:36:44 | `85e2e34c5e03588a46b9df8794e329828199fa16853b2d5b12b17f7b9815fab6` |
| State Street 美國配息工作簿，`dividend!B9195:G9195` | 2026-11-05 17:37:13 | `4add18439e505ba6c114bea5d352ac68b1ea5420bc99abdf2e21500dd6f1faa2` |

## 行情來源與准入結果

004 專案在受理時的 `DATA/local/` 無行情匯出，也未找到本輪盤點的供應商認證環境變數。僅查名稱。前輪的 Alpaca HTTP 401、Stooq HTML 回應與 SEC 文件 HTTP 403 保留為[前輪證據](../us-cost-data-baseline-20261106/REPORT.md)，本輪無新條件可重試。

| 路徑 | 本輪查核與結果 |
|---|---|
| Tiingo EOD | 官方資料文件分開列原始及調整後 OHLCV，支援起迄日。Starter 價目列 USD 0、30 年以上歷史及內部使用，API 需有效 token。現有專案未有該入口的授權，兩檔及各日期的實際回傳待驗。[EOD 欄位與認證](https://www.tiingo.com/documentation/end-of-day) · [Starter 價目](https://www.tiingo.com/pricing) |
| HistoricalData.net、FirstRate Data | 前者免費樣本為 2022 年 7–12 月且含 SPY、無 QQQ。後者目前免註冊樣本的官方期間在 2026，與本單範圍不符。均未下載行情。[HistoricalData.net 樣本](https://historicaldata.net/stocks.html?direct=1) · [FirstRate 樣本期間](https://firstratedata.com/free-intraday-data) |
| Market History、MarketParquet、EODHD | Market History 免帳戶的歷史資料為 1 小時頻率，日線須付費。MarketParquet 免費日線約一年且需要帳戶，QQQ 欄位標為拆股調整。EODHD 公開 demo 清單無 QQQ／SPY，需自備合格權限。[Market History 免費入口](https://getmarkethistory.com/docs/quickstart) · [MarketParquet QQQ](https://marketparquet.com/data/etfs/qqq) · [EODHD 文件](https://eodhd.com/financial-apis/api-for-historical-data-and-volumes) |
| Nasdaq 公開網頁、Stock Analysis | Nasdaq 網頁條款限制擷取內容作資料分析軟體，Stock Analysis 表明授權僅及網站顯示，不提供其行情 API。網頁顯示不足以作本單的研究匯出。[Nasdaq 網頁條款](https://www.nasdaq.com/legal) · [Stock Analysis 資料權限](https://stockanalysis.com/help/faq/api-access/) |

第一關尚缺 2 檔 × 4 個交易日共 8 筆、依美東交易日標記的未經股利或拆股調整日線 `symbol,date,open,high,low,close,volume`，以及資料源、交易時段／市場涵蓋、欄位語義及研究使用權證據。行情原檔、取得時間、原檔 SHA-256 和可用範圍均為 UNKNOWN。這輪沒有價量輸入可執行行情樣本驗收器，研究資料 manifest 仍為 0 筆。

2017 首個交易日的日曆已另行定位為 2017-01-03，01-02 元旦補休。2017 起始行情、策略實際所需的 2016 暖機、2017–2025 全期價量與權益事件仍待後續逐關驗收。富邦 USD 100,000 基準未執行，報酬、CAGR 與回撤均為 UNKNOWN。2026 未進研究、測試或回測。[Nasdaq 2017 元旦公告](https://www.nasdaqtrader.com/TraderNews.aspx?id=ETA2016-331) · [NYSE 2017 日曆公告](https://ir.theice.com/press/news-details/2016/NYSE-Group-Announces-2017-Holiday-and-Early-Closings-Calendar/default.aspx)

## 接球

最低需求是上述八筆的合法原始匯出，附供應商原始欄位／授權說明，放 `DATA/local/us-etf-data-admission-20261106/`。若可提供已授權的唯讀日線入口，則由 C_AIStock_11 使用正常通道做同一取樣。樣本通過後依原工單續驗起始端與全期，再進富邦公開牌告情境的 QQQ／SPY 基準。富邦實收以適用的券商證據另行核對。
