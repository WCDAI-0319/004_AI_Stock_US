# 免費美股全市場資料驗收

工單 `us-free-universe-research-20261106` 由 `C_AIStock_11` 在指定 Codex 聊天受理，依[固定 INPUT](../../CENTRAL/CODEX_INPUT.md)執行。**行情結構已驗，正式研究准入 BLOCKED。** 新取得 2016–2025 QQQ／SPY 兩檔可供本機評估的未調整日線。全期交易日覆蓋通過，但收盤定義、其他價量欄位的獨立驗證與全市場當時可投資名單仍有缺口。

## 第一關　兩檔日線與獨立收盤

Kibot 官方歷史 API 的免註冊訪客方式可正常取得日線。請求 `interval=daily&regularsession=1&unadjusted=1`，`startdate` 與 `enddate` 均明列。依欄位規格，日線是美東交易日期與當時成交尺度的 OHLCV。其日線收盤是正常時段末筆，交易量依 Kibot 的來源與聚合口徑。訪客用途為評估。通用授權限內部用與本機保存，禁止再散布。這輪原件只在專案忽略區，正式研究與持續大量取用的適用權限仍待釐清。[訪客 API](https://www.kibot.com/api/api-overview.html) · [起迄日與欄位](https://www.kibot.com/api/history-request.html) · [口徑比較](https://www.kibot.com/quality/data-comparison.html) · [授權](https://www.kibot.com/license.html)

| 美東交易日 | QQQ 獨立收盤 USD | SPY 獨立收盤 USD | 同期公開申報文件 |
|---|---:|---:|---|
| 2025-09-18 | 595.32 | 662.26 | [HSBC 定價補充](https://www.sec.gov/Archives/edgar/data/83246/000110465925092533/tm2524998d319dps_424b2.htm) |
| 2025-09-19 | 599.35 | 663.70 | [HSBC 定價補充](https://www.sec.gov/Archives/edgar/data/83246/000110465925092794/tm2524998d358_424b2.htm) |
| 2025-09-22 | 602.20 | 666.84 | [HSBC QQQ 定價補充](https://www.sec.gov/Archives/edgar/data/83246/000110465925093365/tm2524998d368_424b2.htm) · [Morgan Stanley SPY 定價補充](https://www.sec.gov/Archives/edgar/data/895421/000183988225052397/ms10662_424b2-29799.htm) |
| 2025-09-23 | 598.20 | 663.21 | [BMO 定價補充](https://www.sec.gov/Archives/edgar/data/927971/000121465925014223/o926251424b2.htm) · [HSBC QQQ 交叉核對](https://www.sec.gov/Archives/edgar/data/83246/000110465925093614/tm2524998d396_424b2.pdf) · [Citi SPY 交叉核對](https://www.sec.gov/Archives/edgar/data/200245/000191870425015693/form424b2.htm) |

四日結構檢查 8/8 通過，涵蓋指定交易日、無週末、價序與正整數股數成交量。用十進位逐筆與上表相減，Kibot 收盤 8/8 不同，最大絕對差 USD 0.10。逐日差異保存在本機 `official-close-differences.csv`。獨立申報文件只有收盤，四欄 O/H/L/V 各 8 筆均仍待獨立核對。這是收盤口徑差異證據，逐筆是否由拍賣、晚報或交易條件造成仍為 UNKNOWN。Nasdaq Closing Cross 及 NYSE Arca 收盤拍賣／替代定價均有獨立規則，UTP 也分交易條件，不能用 15:59 分鐘線末筆或一律納入 16:00 的整個分鐘作替換。[Nasdaq Equity 4 Rule 4754](https://listingcenter.nasdaq.com/rulebook/nasdaq/rules/Nasdaq%20Equity%204) · [NYSE Arca 收盤定義](https://www.nyse.com/data-insights/product-innovation-nyse-arca-official-closing-price-calculation) · [UTP 交易條件](https://www.utpplan.com/DOC/UtpBinaryOutputSpec_3.0.pdf)

前輪的 Finnhub 分鐘線與 StockQuote 日線比較維持線索等級。本輪以 09-18 QQQ 交叉查得獨立收盤與前輪 StockQuote 顯示值在美分精度相同，前輪的 09:30 含、16:00 不含分鐘聚合則高 USD 0.06，成交量比前輪日線低約 9.97%。前輪另記 8/8 收盤與成交量差異，本輪未再取授權不明的原件。成交量定義與拍賣明細仍需有權來源才能歸因。[前輪比較](../us-etf-data-admission-20261106/FREE_DATA_RECON_20261106.md)

## 第二關　逐年日曆與原檔

以獨立 NYSE 年度公告及臨時休市，取每年美東平日，扣除全日休市，半日保留。抽樣用既有 Nasdaq／NYSE 九月日曆，另核 2017-01-02 休市、2018-12-05 及 2025-01-09 臨時休市。交易日與交割日須分開，例如 Nasdaq 明列 2025-01-09 休市仍屬有效交割日。[2016 NYSE](https://ir.theice.com/press/news-details/2014/NYSE-Group-2016-Holiday-Calendar-and-Early-Closings/default.aspx) · [2017 NYSE](https://ir.theice.com/press/news-details/2016/NYSE-Group-Announces-2017-Holiday-and-Early-Closings-Calendar/default.aspx) · [2018–2020 NYSE](https://ir.theice.com/press/news-details/2017/NYSE-Group-Announces-2018-2019-and-2020-Holiday-and-Early-Closings-Calendar/default.aspx) · [2021 NYSE](https://ir.theice.com/press/news-details/2018/NYSE-Group-Announces-2019-2020-and-2021-Holiday-and-Early-Closings-Calendar/default.aspx) · [2022–2024 NYSE](https://ir.theice.com/press/news-details/2021/NYSE-Group-Announces-2022-2023-and-2024-Holiday-and-Early-Closings-Calendar/default.aspx) · [2025 NYSE](https://ir.theice.com/press/news-details/2022/NYSE-Group-Announces-2023-2024-and-2025-Holiday-and-Early-Closings-Calendar/default.aspx) · [2017 元旦 Nasdaq](https://www.nasdaqtrader.com/TraderNews.aspx?id=ETA2016-331) · [2018 臨時休市 Nasdaq](https://www.nasdaqtrader.com/TraderNews.aspx?id=ETA2018-98) · [2025 臨時休市 Nasdaq](https://www.nasdaqtrader.com/TraderNews.aspx?id=ETA2024-87) · [2025 交割公告](https://www.nasdaqtrader.com/TraderNews.aspx?id=ECA2024-632)

| 年度 | 應有交易日 | QQQ | SPY | 兩檔合計缺漏／多列 |
|---|---:|---:|---:|---:|
| 2016 暖機 | 252 | 252 | 252 | 0／0 |
| 2017 | 251 | 251 | 251 | 0／0 |
| 2018 | 251 | 251 | 251 | 0／0 |
| 2019 | 252 | 252 | 252 | 0／0 |
| 2020 | 253 | 253 | 253 | 0／0 |
| 2021 | 252 | 252 | 252 | 0／0 |
| 2022 | 251 | 251 | 251 | 0／0 |
| 2023 | 250 | 250 | 250 | 0／0 |
| 2024 | 252 | 252 | 252 | 0／0 |
| 2025 | 250 | 250 | 250 | 0／0 |

合計每檔 2,514 日，研究段每檔 2,262 日。2017 首筆為 01-03，全範圍為 2016-01-04 至 2025-12-31。原檔、查詢參數、UTC 回執、雜湊、正規化資料及日曆皆在 Git 忽略的 `DATA/local/us-free-universe-research-20261106/kibot-evaluation/`。將原 CSV 首欄由 `MM/DD/YYYY` 改為 ISO 交易日，再插入查詢代號，維持原數值，以既有 `tools/check_etf_slice.py` 驗收 8 筆與 5,028 筆皆通過結構。樣本 SHA-256 `814dd19577517221905039c6daa2aa1ac6cbd807e9fdc3444349fc0dec0a6d59`，全期正規化 SHA-256 `dc8ff66ff40321a9153ecfe7c1c0f420b70a681f5925d78a1285ab56e6b8868a`，日曆 SHA-256 `b9e1588c124a8cfb0c6bdce213c30a7368e9b587b6df94c73af2ee2a61b0624f`。

| Kibot 原件 | 請求 UTC（2026-11-06） | HTTP | SHA-256 |
|---|---|---:|---|
| QQQ 2016–2025 | 03:39:39 | 200 | `e3b10954aa9d4dbf6dfb0637d6b4db8d993c9c519ee27859a2c9d6883381a4ca` |
| SPY 2016–2025 | 03:39:42 | 200 | `1b0c1a430cd372c5b268f5e3546ed85bdcd39b5df8f8cb8dd7306c8c695a791c` |

## 第三關　退市、代號與權益事件

- 兩個退市樣本均可取。TWTR 2022-10-24 至 27 四筆，10-28 開盤前停止交易。發行人申報每股 USD 54.20 的合併對價，帳務需另驗取得權利與實際收款。SIVB 2023-03-06 至 09 四筆，發行人申報 03-10 停牌，交易所 03-28 暫停上市交易。暫停之後的估值、轉往 OTC 或清算時程要另核，缺價不可當成零值或假定可成交。[TWTR 8-K](https://www.sec.gov/Archives/edgar/data/1418091/000119312522272772/d411753d8k.htm) · [SIVB 8-K](https://www.sec.gov/Archives/edgar/data/719739/000119312523073665/d485308d8k.htm) · [Nasdaq Form 25 說明](https://www.sec.gov/Archives/edgar/data/1354457/000135445723000327/sivbdelistreason.txt)
- Nasdaq 公告 FB 自 2022-06-09 改為 META。Kibot 查 FB 在 06-07、08 有兩筆，查 META 則 06-07 至 10 有四筆。換碼前重疊 2/2 但價量有異，06-07 為開與量，06-08 為收與量。用現行代號回查會重疊，無法以簡單拼接或 ticker 當主鍵。要以證券身份加有效日期為主，並記錄發布時間與事件。AAPL 4 比 1 拆股以發行人公告核對 2020-08-31 起以拆股後尺度交易，Kibot 未調整樣本的拆股前後價位尺度與公告相容，單例不足以驗全市場公司行動。[Nasdaq META 事件](https://www.nasdaqtrader.com/TraderNews.aspx?id=ECA2022-125) · [Apple 拆股紀錄](https://investor.apple.com/dividend-history/default.aspx)
- 全市場分母 UNKNOWN。範圍目標為 NYSE、Nasdaq、NYSE American、NYSE Arca、Cboe 等美國全國性交易所的股票與 ETF，含歷史退市；美國掛牌 ADR 分類標示，上市 ETF 與 ETF 型單位投資信託一併辨識。共同基金、ETN、權證、獨立交易權利、債券和 OTC 行情另列，退市後 OTC 可作事件證據。Kibot 也明載低流動性下市缺漏、代號重用。兩例退市成功不能外推逐年完整率，無可靠的逐年上市名單可作分母。[Kibot 身份及退市說明](https://www.kibot.com/datasets/ticker-changes-and-delistings.html) · [Nasdaq Daily List](https://www.nasdaqtrader.com/Trader.aspx?id=dailylistpd)
- SEC 有 2017–2025 財報季度資料與申報索引，可按 accession 及 accepted 時間重建部分 PIT。例如 AAPL 報表期末 2017-07-01，SEC 顯示 08-02 16:31:28 接受，依盤前規則不得用於 08-02 盤前。以原申報和各次修訂分版本，另查原發布時間；全市場的映射、可用時點與可比欄位未驗收。[SEC 財報資料](https://www.sec.gov/dera/data/financial-statement-data-sets.html) · [欄位規格](https://www.sec.gov/files/fsds.pdf) · [AAPL 申報](https://www.sec.gov/Archives/edgar/data/320193/000032019317000009/0000320193-17-000009-index.html)

| 美國掛牌 ETF | 除息 | 股東名冊基準 | 美國付款 | 稅前每股 USD | 原始發行人文件及 SHA-256 |
|---|---|---|---|---:|---|
| QQQ | 2020-09-21 | 2020-09-22 | 2020-10-30 | 0.38824 | [Invesco 2020 稅務工作簿](https://www.invesco.com/content/dam/invesco/us/en/documents/tax-document/ce-ici-primary-and-secondary-distribution-file-and-nra-file-ivz-etf-2020.xlsx)，`Primary ICI Report` 列 1820，`c340e471f83c21496df3e5b5d7c8881858703ecda6b098bfd181e8534c2b0796` |
| SPY | 2021-12-17 | 2021-12-20 | 2022-01-31 | 1.636431 | [State Street 美國配息工作簿](https://www.ssga.com/library-content/products/fund-data/etfs/us/spdr-etf-historical-distributions.xlsx)，`dividend` 列 9210，`4add18439e505ba6c114bea5d352ac68b1ea5420bc99abdf2e21500dd6f1faa2` |

兩份工作簿由主 Writer 於 2026-11-06 03:42:19 UTC 重新取回，HTTP 200。Invesco 2020 專檔保存在本機，State Street 多期檔只在記憶體核對指定列。補核前輪 QQQ 漏息及 SPY 數值差異的正確發行人值。發行人表首次公布時間、富邦實際入帳日、淨額及全期完整性另驗。2025 兩筆另見[先前發行人查核](../us-etf-data-admission-20261106/REPORT.md)。

## 來源權限及接球

| 候選 | 實查與結論 |
|---|---|
| Finnhub 轉載至 Hugging Face | 公開版本 `776328445b7ac6e7815ef3a483e9c8ded1eb6d56` 無授權欄位，資料卡稱上游為 Finnhub、UTC 分鐘線重整，未交代未調整語義與各市場成交條件。Finnhub 條款要求分享資料或衍生結果先有書面許可。未見轉載授權證據，本輪只讀版本與欄位描述。[資料卡](https://huggingface.co/datasets/mito0o852/OHLCV-1m) · [Finnhub 條款](https://finnhub.io/terms-of-service) |
| Syncster | 公開版本 `eff0dac55d843b3b83caec819efa213021a3e3e5` 標 `license: other`，資料卡提研究教育用途，缺上游權限、調價和退市完整性，逐檔內容混有 2026。本輪只讀資料卡與版本。[資料卡](https://huggingface.co/datasets/syncster-data/historical-market-data) |
| StockQuote | 供應商有免帳戶的日期切片與 CSV，OHLCV 取自 Yahoo Finance，另有 Adj Close。上游限制再散布，缺本站可供本專案重用的來源授權與拆股口徑。本輪只作文件和前輪摘要核對。[資料說明](https://www.stockquote.io/disclaimer) · [Yahoo Finance 政策](https://help.yahoo.com/kb/SLN2352.html) |
| Alpha Vantage | 官方 `LISTING_STATUS` 可按日列股票／ETF 與退市。公開 demo 的指定 2014-07-10 退市範例回 430 列，SHA-256 `961ff98fb06b6478a2c3e7a55bd57203fc950c3cd51077200a17d763fa3bd45c`，欄位有交易所、資產類型、上市／下市日，無穩定證券 ID。2017-01-03 active 請求於 03:43:13 UTC 回 HTTP 200 與空 JSON `{}`，沒有可用名單。正式端需合法 API 權限，之後以 SEC／交易所事件核驗時間和身分。[API](https://www.alphavantage.co/documentation/#listing-status) · [條款](https://www.alphavantage.co/terms_of_service/) |
| Alpaca Basic | 歷史 SIP 文件列免費帳戶可查已超過 15 分鐘的資料，需正常認證。前輪無憑證 401，本輪無新授權未重試。可依 `feed=sip&adjustment=raw` 的起迄日測日線，並核 09:30、16:00、成交條件、交易量及拍賣收盤。退市、權益事件和 PIT 名單須另驗。[歷史 SIP](https://docs.alpaca.markets/us/docs/market-data-faq#historical-data) · [行情 API](https://docs.alpaca.markets/us/reference/stockbars) |

正式基準仍缺一份具授權、可用作研究的未調整日線，能核對收盤與 O/H/L/V 的交易時段和口徑。首選是使用者指定已授權的 Alpaca Basic 或等效唯讀來源，或將合法原始匯出放本機忽略區。兩檔八筆通過後續驗全期與逐筆權益，再按富邦公開牌告情境與 USD 100,000 交付基準。全市場另需帶歷史身份和退市覆蓋的逐日股票／ETF 清單。C_AIStock_11 依同一工單繼續，個人費率、滑價、稅和配息入帳仍按證據處理。

來源 manifest 仍為 0。富邦基準與全市場策略回測未執行，投報率 UNKNOWN。沒有可准入的全市場 2026 資料，因此封存狀態仍為 `NOT_SEALED`。一般搜尋摘要曾帶出封存期資訊，相關數值未保存或使用。本輪無 2026 價量下載、策略評估或測試。
