# 004 美股全市場研究資料建置

**全市場研究資料尚未就緒。** 已建立可重播的本機證據庫，驗證交易所名錄、證券身分、成交摘要及停復牌資料的讀取。全期逐日名單、證券生命週期及具授權的未調整成交價量仍缺。2016 只作暖機，沒有讀取 2026 價量作研究。

## 本機資料庫與交易日覆蓋

沿用前案 Stooq ZIP 及 827 筆差集。新增本機 SQLite 包含 **391,199 筆名錄觀測、76,736 筆 CTA 日終綜合摘要與 78 則 UTP 停復牌訊息**。名錄共 59 份來源檔，另有 14 份 CTA 成交摘要。每份入庫原檔按 SHA-256 檢查。名錄觀測、正量及證券身分分欄，既不以成交推定上市，也不把無成交列填零。

| 年 | SPY 日曆代理 | CTA 日終摘要已列檔 | CTA 證券名錄已列檔 | 已入庫 CTA 摘要日 | 已入庫名錄日期 |
|---|---:|---:|---:|---:|---:|
| 2016 暖機 | 252 | 252 | 0 | 1 | 0 |
| 2017 | 251 | 251 | 0 | 1 | 2 |
| 2018 | 251 | 251 | 0 | 1 | 0 |
| 2019 | 252 | 252 | 0 | 0 | 2 |
| 2020 | 253 | 254 | 0 | 1 | 1 |
| 2021 | 252 | 254 | 0 | 0 | 1 |
| 2022 | 251 | 251 | 0 | 2 | 4 |
| 2023 | 250 | 250 | 0 | 0 | 0 |
| 2024 | 252 | 252 | 0 | 4 | 4 |
| 2025 | 250 | 250 | 167 | 4 | 45 |

公開 CTA 摘要索引含 SPY 代理日曆全部 2,262 個研究期交易日，另列 2020-08-22、2021-03-20、2021-04-10 三個週六。2016–2025 列檔合計 68.47 GB，尚未整批取得。摘要屬 Tape A/B，綜合價量含高、低、末筆收盤欄及總量，無綜合開盤。證券名錄自 2025-05-05 起列出 167 日，實得 42 日，加前案 1 日共 43 日。其餘 124 筆下載回 HTTP 503，另以一般瀏覽器開啟一份，瀏覽器回報 `ERR_BLOCKED_BY_CLIENT`。其他公開來源已另行處理。 [CTA 原始檔規格](https://www.ctaplan.com/files) · [CTA 摘要索引](https://ftp.nyse.com/cts_summary_files/) · [CTA 證券名錄索引](https://ftp.nyse.com/cta_symbol_files/)

Tape C 納入 Nasdaq ITCH 公開樣本、2017 歷史目錄、NYSE Group 盤前主檔和 2022-03-15 官方 UTP 管理資料。最後一份已核 3,821,400 則原檔訊息與尾列，保留 5,623 個 A/B 類型的 Issue Symbol Directory 代號，以及 30 檔的 78 則 A/H 跨市場交易狀態訊息（22 停牌、27 暫停、1 恢復報價、28 恢復交易）。這裡的 A/B 是訊息代碼，證券屬 Tape C。UTP 檔中可得的是名錄代號與狀態，未承接證券類別、穩定識別或綜合價量。各來源合計 Tape A/B 有 51 個名錄日期、Tape C 有 12 個名錄日期，來源可以重疊。 [Nasdaq ITCH 樣本](https://emi.nasdaq.com/ITCH/Nasdaq%20ITCH/) · [UTP 規格](https://www.utpplan.com/DOC/utdfspecification.pdf) · [NYSE Daily TAQ 樣本](https://ftp.nyse.com/Historical%20Data%20Samples/DAILY%20TAQ/)

另外用 Nasdaq 免費歷史停牌 RSS 實測 2023-03-13，回傳該日 249 筆，含 SBNY 暫停紀錄。日後可按網站規定每分鐘最多一次補更多日期。RSS 以首次停牌日查詢，多日停牌要連同復牌欄與退市公告核對。SBNY 的 2023-03-28 欄顯示 00:00:01，而 Nasdaq 公告當日起下市暫停交易，此欄不能單獨作恢復正常交易證據。回執與原件另存本機。 [歷史 RSS](https://www.nasdaqtrader.com/rss.aspx?feed=tradehalts&haltdate=03132023) · [查詢規格](https://nasdaqtrader.com/snippets/tradehaltaccordion.html) · [Nasdaq 下市公告](https://ir.nasdaq.com/news-releases/news-release-details/delisting-securities-pingtan-marine-enterprise-ltd-srax-inc-svb)

### 盤前身分與當日成交對照

NYSE Group Security Master 四份盤前樣本有 **45,628 筆**可用來源內的 Stock Number 識別，保留各日期的原證券類型及上市地。在非測試樣本裡，617 個 Stock Number 對應多個代號，34 個代號對應多個 Stock Number。這兩種情況分別可能包括改碼、交易所內部識別變更或代號重新使用。識別碼只在來源證據支持的日期使用，不跨樣本外推。Nasdaq、Cboe 的 NYSE 主檔 `ETF` 分類可能把其他 ETP 暫列進來。 [NYSE 主檔規格](https://www.nyse.com/publicdocs/nyse/data/NYSE_Group_Security_Master_Client_Specification_v4.0.8.pdf) · [官方主檔樣本](https://ftp.nyse.com/Reference%20Data%20Samples/NYSE%20GROUP%20SECURITY%20MASTER/)

下表只計樣本中非測試、來源類型為普通股、普通股 ADR、ETF 或單一證券 ETF 的名錄列。A/B 欄為「CTA 同日正量精確代號／該來源盤前參考列」。Nasdaq 欄僅列參考名錄數，沒有同日 Tape C 綜合價量可以核對。

| 日期 | NYSE | NYSE American | NYSE Arca | Nasdaq 參考列 |
|---|---:|---:|---:|---:|
| 2022-09-27 | 2,178／2,225 | 219／220 | 1,728／1,789 | 4,297 |
| 2024-03-28 | 1,974／2,008 | 241／241 | 1,961／1,991 | 4,024 |
| 2024-12-02 | 1,961／1,991 | 235／235 | 2,077／2,105 | 4,057 |
| 2024-12-03 | 1,960／1,989 | 235／235 | 2,083／2,106 | 4,063 |

上述是同日名錄與正量核對。無匹配的列可能沒有成交、存在格式或身分差異，或超出 CTA 摘要簡單代號範圍，不能直接算為缺 K 線。2017–2025 逐年各市場各類型完整可投資證券日、缺價日、IPO／退市／停牌分母和排名偏差均仍為 UNKNOWN。

## 免費日線候選的實測

DoltHub `post-no-preference/stocks` 發布者附有 CC BY-SA 4.0。以 SQL `AS OF` 固定版本 `3r2gjf1opc4o1110locovrbbnh6eql33`，八批查詢前案 827 檔同日差集，回傳 796 檔。其中 739 檔為結構有效正量、57 檔零量。763 檔確認缺列中，734 檔（96.20%）找到正量樣本，尚有 29 檔未補。739 筆正量的收盤與成交量全部與 CTA 摘要一致，738 筆高低收量逐欄相同。FRGE 最低價差 USD 0.000045，與小數精度差異相容。CTA 摘要不能獨立核 Dolt 開盤價。 [DoltHub 資料庫](https://www.dolthub.com/repositories/post-no-preference/stocks) · [DoltHub API](https://www.dolthub.com/docs/products/dolthub/api/) · [CC BY-SA 4.0 條款](https://creativecommons.org/licenses/by-sa/4.0/legalcode)

較早另取 177 筆指定代號、日期的樣本，能和三個日期的 CTA 摘要對上的 17 筆收盤與成交量均吻合。AAPL 跨 2020-08-31 拆股的價位由拆股前約 USD 499 至拆股後約 USD 129，符合原價尺度。TWTR 與 ATVI 有退市前最後一個交易日的日線，最後現金權利仍需另帳。SBNY 在 Nasdaq 暫停後仍有報價列。Dolt 日線鍵是日期＋代號，證券表只以代號為鍵，同一代號如 2022 年 FB 和 2025 年 FB 不能用此結構自動視為同一證券。 [Apple 拆股](https://investor.apple.com/dividend-history/default.aspx) · [Nasdaq FB 改碼公告](https://www.nasdaqtrader.com/TraderNews.aspx?id=ECA2022-125) · [Nasdaq SBNY 停牌公告](https://ir.nasdaq.com/news-releases/news-release-details/nasdaq-halts-signature-bank)

在已讀發布者文件中仍無法核定上游價量來源、發布者可授權的上游權利、逐年成交場地和調整規則。候選樣本只保留作覆蓋及口徑抽核，正式入庫仍是 0。沒有用零量列推定上市、停牌或可成交。 [DoltHub 對資料庫的說明](https://www.dolthub.com/blog/2024-09-27-dolt-post-no-preference/)

## 尚需補齊的來源

- **盤前可投資名單和公司行動。** NYSE Group 主檔公開樣本只有部分日期，完整主檔及差異檔屬授權資料。Nasdaq Daily List 的歷史上市、退市和改碼檔為訂閱品。SEC 個別提交 API 可達，但歷史季度索引抽試回 403；SEC 申報亦缺全市場盤前名錄和連續交易狀態。Alpha Vantage 官方文件描述可查歷史名單，demo 對 2017 樣本僅回空內容，未取得可核正式來源。 [NYSE 主檔產品](https://www.nyse.com/data-products/catalog/nyse-group-security-master) · [Nasdaq Daily List](https://nasdaqtrader.com/Trader.aspx?id=DailyListPD) · [SEC EDGAR API](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) · [Alpha Vantage 名單端點](https://www.alphavantage.co/documentation/#listing-status)
- **Tape C 綜合價量及全市場原始開盤。** 免費 UTP／ITCH 樣本無全期連續資料，ITCH 單一交易所成交也不能當 SIP 全市場量。已查免費方案的年度或本機權限不夠用，Massive Basic 只有兩年，QuantConnect 本機整批下載要求資料訂閱。 [Massive 歷史範圍](https://massive.com/knowledge-base/article/how-much-historical-stock-data-does-massive-have) · [QuantConnect 本機資料權限](https://www.quantconnect.com/docs/v2/lean-cli/datasets/quantconnect/us-equity)

要解除缺口，最小外部輸入是可合法在本機研究的 2016–2025 逐日證券主檔或起點名錄加連續增刪事件，以及同期間帶穩定證券對照的 A/B/C 未調整日線和權益事件。驗收前先核開盤定義、成交量場地範圍、退市和來源權利。本工單保留原身份，先前成果仍可重播。

## 重播與核對

在 repo 根目錄執行 `python -m tools.build_market_evidence`。輸入回執與原始樣本保留在 Git 忽略的 `DATA/local/us-complete-market-data-20261107/`。新檔案回執包括 `download-receipts.json`、`additional-receipts.json`、`nyse-reference-receipts.json`、`master-joins-receipts.json`、`taq-utp-full-receipt.json` 和 `dolt-sql-asof-receipts.json`。公開 repo 只保存程式、測試和彙總。

| 本機輸出 | SHA-256 |
|---|---|
| `market-evidence.sqlite` | `2261077cd1bb74dd234a5d260718514d4db9af3e44c6396c034d15b2cf23ac6c` |
| `evidence-coverage.json` | `144f41a5c324b81c057ada8857a23af0c35f0b25c289a75cace88d113da13b72` |

```sql
SELECT market, instrument_class, count(*) AS reference_rows
FROM directory_observation
WHERE session = '20241202' AND observation_window = 'START_OF_DAY_SAMPLE'
  AND test_flag = 'N'
GROUP BY market, instrument_class;
```

已核 SQLite 完整性、外鍵、四天同日對照、候選比對及日期截止。22 項本機測試與治理檢查通過。工作狀態與 CI 見 [同工單](TASK.md)。

## 全期授權入口

Massive 股票 Advanced 的公開方案提供 20 年以上歷史行情。以 All Tickers 的歷史日期名錄與同日未調整市場摘要分別抓取，再對照本案的 CTA、NYSE 與 Nasdaq 紀錄。Massive 的歷史名錄反映有效日期，較早期證券分類、上市交易所或 FIGI 可能有空值，且目前的歷史資料會修訂。價格、證券分類、停復牌與公司行動需分別驗收。個人方案資料使用及本機留存依實際權利，方案授權終止後須按供應商條款處理資料。 [方案](https://massive.com/pricing) · [歷史名錄](https://massive.com/knowledge-base/article/does-massive-have-a-downloadable-security-master) · [日線摘要](https://massive.com/docs/rest/stocks/aggregates/daily-market-summary) · [資料條款](https://massive.com/legal/market-data-terms-of-service)

已建 `python -m tools.probe_massive_history`，覆蓋 2016 暖機、2017 起始、AAPL 拆股、FB／META 改碼、SBNY 停退市與 2025 端點。入口先查實際行情授權，再抓取歷史名錄的全部頁面。保存來源回執及逐日期缺欄統計於 Git 忽略的本機資料夾，拒絕 2026 日期與第三方分頁網址。模擬回應驗證了未調整口徑、跨頁計數、缺列保留與日期截止。

實機瀏覽器轉至 Massive 註冊頁，未發現可用的已登入授權。本機未配置 Massive／Polygon 憑證，2017-01-03 的匿名行情請求回 HTTP 401。歷史資料須由有效帳戶與方案開通，完成後才能實測來源口徑與全期覆蓋。既有 004 證據庫繼續用作交叉核對。

## 免費來源實測

本次依免費條件查驗。樣本、原始回執及計數保存在 Git 忽略的 `DATA/local/us-complete-market-data-20261107/free-sources/`。日期上限為 2025-12-31，研究未使用供應商回溯調整的收盤欄。

| 來源 | 已實測結果 | 可採用範圍 |
|---|---|---|
| EODHD 官方 demo | AAPL、AMZN、TSLA、VTI 各取得 2016–2025 的 2,514 筆日線，共 10,056 筆。日期逐一符合現有交易日代理，OHLC 結構與正量檢查通過 | 四檔價格與交易日的交叉核對。OHLC 為未調整值，成交量已依拆股換算 |
| OpenFIGI 免金鑰 | 用兩份歷史 NYSE 主檔中的 ISIN 查 6 個標的，6 個均回唯一美國市場對應。包含已退市 SBNY，以及 FISV／FI 的同股別對照 | 有歷史識別碼時可補身分對照。查回的代號依查詢時版本，當日上市名單及歷史代號須由 dated 原件確立 |
| Tiingo 公開代號清單 | ZIP 解壓及 CRC 通過，109,230 列。按 USD、價格覆蓋起訖及六個主要市場標籤，與 CTA 827 差集重疊 711 個代號 | 可找補源候選。清單含預留代號，起訖是價格資料範圍，且交易所欄可能反映後來轉板。匿名歷史價量實測 HTTP 403 |
| Alpha Vantage 官方 demo | 文件指定的 2014-07-10 退市查詢回 430 筆，其中股票 424 筆、ETF 6 筆。2017-01-03 的 demo 歷史名單前次實測回空內容 | 歷史名單接口可用於驗證，研究期仍待個人免費金鑰實測。樣本欄位無穩定證券識別碼 |
| MarketParquet | 2025-12-31 匿名檔案回 HTTP 401 | 免費帳號歷史約一年，價格為拆股調整口徑 |

VTI 和證據庫 14 個 CTA 日期相比，收盤 14 日相符，高低收量全相符 13 日。2025-11-28 的高價相差 USD 0.0001，成交量少 616 股。AAPL 2020-08-28 的 demo 成交量為 187,629,916 股，先前日線抽樣為 46,907,479 股，恰為四倍，符合供應商公布的拆股處理方式。跨拆股比較量能時保留這個欄位差異。 [EODHD 官方 demo](https://eodhd.com/financial-apis/api-for-historical-data-and-volumes) · [價量口徑](https://eodhd.com/help/methodology)

OpenFIGI 的 Fiserv 查詢以相同歷史 ISIN 得到同一 share-class FIGI，2022 和 2024 的實際代號以盤前主檔為準。Nasdaq 的 WIKI 公有領域資料約 3,000 個代號，2018 年停止維護，匿名 API 樣本回 HTTP 403。SEC 13F 可查季度申報資格，2016 Q4 PDF 網頁可讀，但本機下載回 403。該季 PDF 顯示檔案在 2017-01-04 產出，不能作 2017-01-03 的盤前輸入。 [OpenFIGI 規格](https://www.openfigi.com/api/documentation) · [Tiingo 規格](https://www.tiingo.com/documentation/end-of-day) · [Alpha Vantage 名單規格](https://www.alphavantage.co/documentation/#listing-status) · [MarketParquet 免費範圍](https://marketparquet.com/guides/free-historical-stock-data) · [WIKI](https://data.nasdaq.com/databases/WIKIP) · [SEC 季度清單](https://www.sec.gov/rules-regulations/staff-guidance/official-list-section-13f-securities)

免費來源可分別補證券身分、個別歷史日線與成交口徑。2017–2025 逐日上市名單、生命週期與全市場未調整綜合價量仍缺，研究資料尚未准入。

### Alpha Vantage 申請與 2023 年補證

經使用者同意，已在電腦提交個人研究申請並取得免費金鑰，憑證以 Windows 使用者加密保存在本機。以 `python -m tools.probe_alpha_listings` 取得 12 個歷史日期、15 份上市或退市回應，合計 141,658 列，逐檔核對 SHA-256。樣本包含 2016 暖機、2017–2025 歷史日與更名／退市事件，原件留在本機。 [申請與免費額度](https://www.alphavantage.co/support/#api-key)

另取得 2023-03-13 與 2023-12-29 的官方 CTA 日終成交摘要，分別解析 5,431、5,513 個代號，其中正量 5,343、5,467 個。檔案與 SHA-256 回執保存於 `DATA/local/us-complete-market-data-20261107/free-sources/`，可供日後對照歷史名單。 [CTA 摘要規格](https://www.ctaplan.com/files)

| 日期 | Alpha Vantage 上市名單列數／唯一代號 | 官方樣本的同日精確代號相符 |
|---|---:|---|
| 2017-01-03 | 8,328／8,272 | CTA 正量 3,900／4,472 |
| 2017-09-12 | 8,385／8,325 | Nasdaq 目錄 2,633／3,249 |
| 2023-03-13 | 10,835／10,775 | CTA 正量 4,811／5,343 |
| 2023-12-29 | 10,578／10,514 | CTA 正量 5,001／5,467 |
| 2024-03-28 | 10,617／10,560 | NYSE 主檔 9,257／11,098 |
| 2025-11-28 | 12,398／12,348 | Nasdaq ITCH 目錄 4,962／5,228 |

比對採來源各自的代號範圍，尚未以證券類型、停牌、測試代號或別名調整分母。2022-06-08 及 06-09 的 Alpha Vantage 歷史上市名單都列 META，前一日已漏掉當時使用的 FB。2023-03-09 的上市名單未列 SIVB 或 SBNY 普通股，兩檔當時仍掛牌。2024-03-28 的上市與退市清單也有 402 個文字相同的代號。資料可補歷史候選名單，當日代號與個別身分須以交易所或發行人證據核對。全期股票池和未調整綜合價量仍未驗收。 [Nasdaq FB／META 改碼公告](https://www.nasdaqtrader.com/TraderNews.aspx?id=ECA2022-125) · [SIVB 停牌與退市申報](https://www.sec.gov/Archives/edgar/data/719739/000119312523073665/d485308d8k.htm) · [Nasdaq SBNY 停牌公告](https://ir.nasdaq.com/news-releases/news-release-details/nasdaq-halts-signature-bank)

### 全期 SEC 退市申報索引

用 SEC EDGAR 全文搜尋逐月抓取 2016–2025 的 Form 25-NSE。120 個月、134 頁均核對來源精確總數、檔案 SHA-256、申報日期及唯一索引鍵。共有 **9,051 筆不同申報編號**，其中 8,945 筆 25-NSE、106 筆修正件 25-NSE/A。2016 暖機期 807 筆，2017–2025 共 8,244 筆。以 `python -m tools.fetch_sec_delisting_index` 重播，本機索引 `official-events/form25-nse-index/filing-index.json` 的 SHA-256 為 `977f17f2b10ba283a096fbdc823f4f0690bf7ae642666847e70a8e3291f089a4`。索引保留申報日、表單及 CIK，正式退市生效日、證券類別、交易限制和最後可成交日須另以申報原件及交易所紀錄核對。 [SEC EDGAR 全文搜尋](https://www.sec.gov/edgar/search/) · [SEC 存取說明](https://www.sec.gov/about/developer-resources)

| 標的 | 可由官方來源確定的日期 | 尚缺證據 |
|---|---|---|
| FB／META | 發行人 2022-05-31 公布，Nasdaq 2022-06-03 發公告，Class A 普通股同一 CUSIP 自 2022-06-09 改碼 | 保留歷史日期原代號，Alpha Vantage 的 06-08 代號不能直接套用 |
| SIVB | 2023-03-10 停牌，03-28 暫停交易，05-02 提交 25-NSE，05-12 開市正式退市 | 需另核停牌前實際價量及退出權益 |
| SBNY | 2023-03-13 停牌，03-28 暫停交易。Nasdaq 04-28 公告 Form 25 交 FDIC，該銀行公開電子清單 173 筆申報中，按 Form 25 篩選為 0 筆 | 正式生效日及退出權益仍待原件，不能用 SEC 索引空缺或 RSS 占位時間推算 |

[Nasdaq META 公告](https://www.nasdaqtrader.com/TraderNews.aspx?id=ECA2022-125) · [SIVB 8-K](https://www.sec.gov/Archives/edgar/data/719739/000119312523073665/d485308d8k.htm) · [SIVB 退市決定](https://www.sec.gov/Archives/edgar/data/1354457/000135445723000327/sivbdelistreason.txt) · [Nasdaq 退市公告](https://ir.nasdaq.com/news-releases/news-release-details/delisting-securities-pingtan-marine-enterprise-ltd-srax-inc-svb) · [FDIC 證券申報查詢](https://securitiesfilings.fdicconnect.fdic.gov/)

### Nasdaq 月成交量核對與免費價量缺口

下載 2017-01、2022-06、2023-03、2025-11 的 Nasdaq 上市證券月報，分別核出 3,128、5,761、5,481、5,264 個具數值成交量的代號。用月報的 Consolidated Volume 核對 EODHD 免費日線三檔 AAPL、AMZN、TSLA 加總，12 組有 5 組完全一致。拆股前的量能有尺度差異，TSLA 於 2025-11 也有 198 股差異。月報不含 T+1 調整，且只提供每檔月量，因此只保留作來源口徑核對。Nasdaq 另明載商業或學術用途需要書面許可。固定版本的 DoltHub 四個整月查詢實測皆逾時，沒有用其結果推算覆蓋率。 [Nasdaq 月報與使用條款](https://www.nasdaqtrader.com/trader.aspx?ID=marketsharedaily) · [EODHD 價量口徑](https://eodhd.com/help/methodology)

Alpaca 官方 API 文件列歷史範圍自 2016 年，FAQ 列免費資格可查超過 15 分鐘的歷史 SIP。Paper Only 文件另載該類帳戶的使用權限為 IEX。匿名請求 2017-01-03 未調整 SIP 日線實測 HTTP 401，現有環境沒有可用憑證，尚無法確認實際帳戶能否合法取用及保存 2017–2025 的綜合價量，尤其是退市證券。SEC 退市索引也沒有逐日完整上市資格及上市後歷史證券身分。兩項全期資料缺口均未關閉，未開始策略研究。 [Alpaca 歷史範圍](https://docs.alpaca.markets/us/docs/about-market-data-api) · [SIP FAQ](https://docs.alpaca.markets/us/docs/market-data-faq) · [Paper Only 資料權限](https://docs.alpaca.markets/us/docs/paper-trading)
