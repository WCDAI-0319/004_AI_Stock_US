# Stooq 美股日線整包與免費替代資料

2026-11-07 在本機 Edge 開啟 Stooq 官方頁，確認美股日線整包及個人使用條件。下載需要圖形驗證碼，本機尚未收到 Stooq ZIP。另實際下載並驗證一份含 ETF、拆股與退市案例的免費樣本。全市場正式資料仍缺。

## Stooq 官方下載與目前缺口

- 台北時間約 08:37 開啟下載頁，正常瀏覽器載入成功。表格的 **U.S. → Daily → ASCII** 標示 **598 MB**，連結參數為 `b=d_us_txt`。頁腳明示資料僅供個人使用、禁止商業用途。按下該連結後，頁面要求輸入圖形中的大寫字母及數字並按 **Approve**。 [Stooq 官方歷史下載頁](https://stooq.com/db/h/)
- 最短人工步驟是在同一官方頁點 **U.S. → Daily → ASCII（598 MB）**，親自輸入驗證碼，等瀏覽器下載完成並把 ZIP 留在預設下載資料夾。收到通知後，從下載資料夾複製至本 repo 的忽略區，保留原下載。這次未提交驗證碼，沒有 Stooq 原始 ZIP、SHA-256、實際列數或調價確認。
- 取得 ZIP 後先保留原始位元、來源、時間、大小、SHA-256 與檔案清單。再用 ZIP 串流檢查欄位和重複證券日，先用日期隔離 2016 暖機及 2017–2025，僅解析區間內 OHLCV。若檔案包含 2026，整包留本機且不把 2026 報價載入研究。樣本先對 QQQ、SPY、QQQM、SGOV、TSLA 拆股、TWTR／ATVI 併購、SBNY 停牌和 FB → META 改碼，檢查價量口徑與事件。涵蓋率按可驗歷史截面分市場與證券類型計算，分母缺失的市場維持 UNKNOWN。 [META 改碼申報](https://www.sec.gov/Archives/edgar/data/1326801/000132680122000070/may312022-exhibit991.htm) · [004 封存政策](../../DATA/2026_SEAL_POLICY.md)

## 已下載並核對的免費樣本

從 HistoricalData.net 官方樣本入口，於 2026-11-07 00:39:13 UTC 取得 `stocks_sample_2022H2.zip`，HTTP 200、8,307,171 bytes。ZIP 可讀，CRC 及內附 manifest 的 8 個資料檔 SHA-256 均相符。內附 `LICENSE.txt` 第 1 節明示免費樣本可下載和評估，第 3 節限制再散布。整包與驗證結果留本機，僅用於資料口徑與帳務輸入評估。SHA-256 為 `3640e34b8de32d86a3e1fd83e68e99013e5c130f72ed3a93287a2b651b24f843`。 [官方樣本及說明](https://historicaldata.net/samples.html) · [原始 ZIP](https://historicaldata.net/file/stocks_sample_2022H2.zip)

| 證券 | 日線起訖 | 日線列數 | 核對結果 |
|---|---|---:|---|
| TSLA | 2022-07-01 至 2022-12-30 | 127 | 2022-08-25 有 3 比 1 拆股欄位，前後原始／調整收盤比率符合。 |
| KO | 2022-07-01 至 2022-12-30 | 127 | 兩筆股息欄位，原始股量為整數，調整股量有小數。 |
| SPY | 2022-07-01 至 2022-12-30 | 127 | 兩筆除息日及稅前金額與既有發行人資料逐筆一致。 |
| TWTR | 2022-07-01 至 2022-10-27 | 83 | 末筆為 10 月 27 日。NYSE 申報 10 月 28 日開盤前停牌，正式移除另有日期。 |

共 **464 筆**日線，全數通過預期交易日、日期唯一、原始與調整 OHLC 價序及正數成交量檢查。原始成交股數整數，調整後成交量可有小數。供應商用正常時段計 OHLC，但成交量包含延長時段及場外申報，不可當作正常時段成交量。與前案 SPY 日線在相同日期有收盤差異，詳細分布留在本機 `sample-validation.txt`。TWTR 併購有現金對價，報價末日、停牌日、法定下市日和現金權利分開保存。 [供應商口徑](https://historicaldata.net/methodology.html) · [Tesla 拆股申報](https://www.sec.gov/Archives/edgar/data/1318605/000156459022028207/tsla-ex991_6.htm) · [NYSE 的 TWTR 通知](https://www.sec.gov/Archives/edgar/data/876661/000087666122000890/ruleprovisionnotice.htm)

本機驗證從 repo 根目錄執行 `python DATA/local/us-stooq-bulk-free-20261107/verify_free_sample.py`。本機回執分列為 `download-receipts.json`、`iex-index-receipts.json`、`iex-head-receipts.json`。

## 全期整包與歷史名單

| 路徑 | 已核證據 | 可用邊界 |
|---|---|---|
| [IEX HIST](https://iextrading.com/trading/market-data/) | 2016-12-12、2017-01-03、2020-01-02、2025-12-31 的官方日檔索引均回 HTTP 200。2017 與 2025 指定 TOPS 檔的 HEAD 亦回 200，分別為 703,468,559 和 6,062,676,480 bytes。未下載或解析 PCAP。 | 免費無須以逐代號 API 取用，可作單一交易場地對照。IEX 條款確認僅反映該場地，無全市場官方收盤或完整 2016 暖機證據。 [IEX 歷史資料條款](https://www.iex.io/legal/hist-data-terms) |
| [HistoricalData.net](https://historicaldata.net/faq.html) | 實際下載上述 2022H2。供應商完整日線另需購買。 | 四檔半年的驗證用途，無全期免費交付。 |
| [ROIC.ai](https://www.roic.ai/api/docs/bulk) | 官方每月 CSV.GZ 目錄的整包下載需要 Professional 或 Enterprise。免費單檔日線 API 只提供兩年歷史。 | 不符合全期免費條件。 [日線方案](https://www.roic.ai/api/docs/stock-prices/historical) |
| [HF Data Library](https://hfdatalibrary.com/pages/download) | 提供免費批次下載，但作者記載行情始於 2022-03-07、由 IEX 單市場產生，代號名單未按歷史重建。未下載含 2026 的套件。 | 可供單場地研究，缺 2016–2021 及全市場 PIT。 [資料口徑](https://hfdatalibrary.com/pages/docs) · [用途條款](https://hfdatalibrary.com/pages/terms) |
| [Johnbrick123/sp500-data](https://github.com/Johnbrick123/sp500-data) | 核對前案的公開 Release 回執與目前 README。資料以歷年 S&P 500 加部分 ETF 為主，README 指明 CRSP、Yahoo、Tiingo 混合，部分列以先前收盤代替無交易日。 | 上游轉授權仍無證據，只保留公開中繼資料。不同來源的 `close` 調整方式也不同。 [CRSP 原廠授權說明](https://www.crsp.org/crsp_pdf/crsp-us-stock-database-release-notes-2025-6-quarterly/) · [Tiingo 使用範圍](https://www.tiingo.com/account/billing/pricing) |
| [AmirTrader/YahooFinance](https://huggingface.co/datasets/AmirTrader/YahooFinance) | 再用無憑證 CLI 查得公開、無 gate，revision `5da45301909d3eb38756a711a558ec482fc03827`。資料卡 MIT 標記仍未附 Yahoo 原始行情轉授權。 | 保留中繼資料，未下載行情。歷史上市、退市及 ETF 完整度未驗。 [Yahoo API 條款](https://legal.yahoo.com/us/en/yahoo/terms/product-atos/apitnc/index.html) |
| [SEC 13(f) 歷史清冊](https://www.sec.gov/rules-regulations/staff-guidance/official-list-section-13f-securities) | 在官方索引核到 2017、2020、2025 第三季。公開網頁可檢視，三個指定檔直接本機下載皆回 HTTP 403，無本機原檔。2017 PDF 說明以 9 月 15 日為資料時點，於 10 月 10 日生成，涵蓋選擇權等非普通股。 | 可作季度申報資格、CUSIP 與身分抽查，無日級上市狀態或全市場分母。SEC 公開檔含第三方 CUSIP，清冊有再散布限制。 [2017 PDF](https://www.sec.gov/divisions/investment/13f/13flist2017q3.pdf) · [2020 TXT](https://www.sec.gov/files/investment/13flist2020q3.txt) · [2025 TXT](https://www.sec.gov/files/investment/13flist2025q3-txt.txt) |
| [Nasdaq Daily List](https://nasdaqtrader.com/Trader.aspx?id=DailyListPD) 與 [NYSE 公司行動](https://www.nyse.com/market-data/corporate-actions) | Nasdaq 官方列 1999 起歷史上／下市、改碼與部分權益，屬月訂閱。NYSE 有集團市場事件及掛牌公告。 | 可逐案用交易所公開公告與 SEC 原件補證，未驗得全期免費整包。 |

## 驗收結果

`BLOCKED`。主要缺口為 **Stooq 需要本人完成一次驗證碼**，以及尚未驗到涵蓋歷史股票、ETF、退市、改碼與權益的完整逐日證券主檔。取得 Stooq 檔後，優先核實價量口徑及歷史覆蓋，再用既有 CTA 快照、交易所及 SEC 事件、發行人資料交叉對照。正式全市場行情與 PIT 覆蓋未准入，未重跑前案代理基準，未使用 2026 行情。
