# 免費歷史日線與 QQQ／SPY 代理基準

**探索基準已完成，正式全市場研究待資料。** 本輪以相同美元本金、費用和成交假設，實算 2017–2025 的 QQQ／SPY 固定買入持有情境。擴大取樣取得六檔 ETF 和兩檔退市股票共 12,786 筆。行情只供本機評估，正式准入仍只涵蓋既有的 65 筆發行人稅前配息元件。未載入 2026 行情或進行 2026 效益驗證。

## 實際下載與覆蓋

從 [Kibot 公開訪客 API](https://www.kibot.com/api/api-overview.html) 的 `action=history` 請求 `interval=daily&regularsession=1&unadjusted=1`，ETF 起迄為 2016-01-01 至 2025-12-31。每個回應的無標頭欄位為日期、開盤、最高、最低、收盤、成交股數，代號取自請求。逐檔檢查交易日、日期單調唯一、正價格與整數股量、最高最低價格關係。以 2016–2025 交易日日曆 SHA-256 `b9e1588c124a8cfb0c6bdce213c30a7368e9b587b6df94c73af2ee2a61b0624f` 核對。取得於 2026-11-06 18:42 UTC，精確 URL、時間、HTTP、檔案大小及逐年列數存本機回執。訪客用途限評估，行情與其衍生數值依條款留在本機。 [日線格式](https://www.kibot.com/file-format/data-format-reference.html) · [使用授權](https://www.kibot.com/license.html)

| 代號 | 首末資料日 | 實際列數 | 觀測期間缺交易日 | 原始 SHA-256 |
|---|---|---:|---:|---|
| QQQ | 2016-01-04 至 2025-12-31 | 2,514 | 0 | `e3b10954aa9d4dbf6dfb0637d6b4db8d993c9c519ee27859a2c9d6883381a4ca` |
| SPY | 2016-01-04 至 2025-12-31 | 2,514 | 0 | `1b0c1a430cd372c5b268f5e3546ed85bdcd39b5df8f8cb8dd7306c8c695a791c` |
| VTI | 2016-01-04 至 2025-12-31 | 2,514 | 0 | `d924907269027258d172d7a50686952e678e81ddc24d4f7a533be7a89e3ba1b9` |
| IWM | 2016-01-04 至 2025-12-31 | 2,514 | 0 | `3ce886efb0bd1ed3b1e8bc533d6e7e6d256080dfffd602192b8800b8080efbb7` |
| QQQM | 2020-10-13 至 2025-12-31 | 1,311 | 0 | `f5a1527f489409c456165aa5ba8c515bd3b29907908f72ca307fb4ed940355b8` |
| SGOV | 2020-05-28 至 2025-12-31 | 1,407 | 0 | `3ccd53e5a3edca440b822e2906c75c080cf475d1cec5a736e1cfe0194170d2f5` |
| ATVI | 2023-10-09 至 2023-10-12 | 4 | 0 | `72347fa4dd7899c8d2c0cd48bcc38bb846e9f2951de83efeee1684dfa64c5928` |
| SBNY | 2023-03-06 至 2023-03-29 | 8 | 10 | `ef6c1428ddb3705da625ebec27b8af5dc5cf5c16466d2206a6a8e85f25754cce` |

- QQQ、SPY、VTI、IWM 在 2017／2020／2025 各為 251／253／250 筆，2016 暖機各 252 筆。QQQM 自成立日有資料。SGOV 的第一筆比發行人所列成立日晚兩個交易日，成立日與交易所掛牌生效日須分別核對。兩檔都維持真實可用起點。 [QQQM 發行人](https://www.invesco.com/us/en/financial-products/etfs/invesco-nasdaq-100-etf.html) · [SGOV 發行人](https://www.ishares.com/us/products/314116/ishares%20-0-3-month-treasury-bond-etf)
- ATVI 查到 10 月 18 日，10 月 12 日後未回傳新日線。Microsoft 確認 10 月 13 日完成合併，符合條件股份轉為每股 USD 95 現金權利。僅看 OHLCV 會漏掉該權利。 [Microsoft 8-K](https://www.sec.gov/Archives/edgar/data/789019/000119312523255762/d537928d8k.htm)
- SBNY 有 3 月 13、28、29 日的資料。Nasdaq 公告 3 月 13 日在正常交易時段前暫停交易，3 月 28 日起停牌且其後未在 Nasdaq 成交。這些日期的資料列缺逐筆時間、場地及成交條件，不能按 Nasdaq 正常時段成交解讀。當時可交易狀態及退出估值各自保留缺口，未補值。 [Nasdaq 暫停公告](https://ir.nasdaq.com/news-releases/news-release-details/nasdaq-halts-signature-bank) · [Nasdaq 下市公告](https://ir.nasdaq.com/news-releases/news-release-details/delisting-securities-pingtan-marine-enterprise-ltd-srax-inc-svb) · [FDIC 公告](https://www.fdic.gov/news/press-releases/2023/pr23017.html)

## 代理基準

- 兩個獨立的 USD 100,000 帳戶以 2017-01-03 的正常交易時段首筆價作為進場代理，使用整股和富邦公開電子交易手續費 25 bps 情境。入場滑價以 0／10／25 bps 測敏感度。期末用 2025-12-31 的正常時段收盤代理估值，期間無再平衡、再投資、現金利息、換匯或期末清倉。費率與滑價均為情境。 [既有費用證據](../us-cost-data-baseline-20261106/REPORT.md)
- 先各跑三組僅價格路徑情境。再固定 10 bps 滑價，各跑兩組已核配息金額情境，分別納入發行人稅前金額的 100% 與 70%。SPY 納入 2017–2025 的 36 筆，QQQ 納入 2020–2025 的 25 筆，QQQ 的 2017–2019 發行人事件仍缺。按除息日認列應收、按發行人支付日作現金入帳假設，期末留存未支付應收。70% 為敏感度參數，實際券商實收與預扣稅率為 UNKNOWN。 [發行人事件清冊](../../DATA/SOURCE_MANIFEST.json)
- 10 組情境各以獨立公式逐日核對 2,262 個收盤日的資產值，共 22,620 筆，並核對期末現金和應收。固定股數模型未驗收全期拆併股主檔。2025 年 QQQ 結構變更的申報仍列同一 QQQ 交易代號。Kibot 兩檔與獨立申報抽核的 8 筆收盤仍全數不同，最大差 USD 0.10，且首筆、末筆的資料口徑和券商成交有別。這個差額僅是既有八筆樣本，不能推到全期。 [QQQ 2025 申報](https://www.sec.gov/Archives/edgar/data/1067839/000110465925123273/tm2529177d1_485bpos.htm) · [Kibot 比較口徑](https://www.kibot.com/quality/data-comparison.html) · [先前逐筆收盤查核](../us-free-universe-research-20261106/REPORT.md)

從 repo 根目錄重跑：

```powershell
python -m tools.evaluate_etf_proxy DATA/local/us-free-ohlcv-proxy-and-universe-20261107 DATA/local/us-free-universe-research-20261106/kibot-evaluation/sessions-2016-2025.txt
```

本機目錄 `DATA/local/us-free-ohlcv-proxy-and-universe-20261107/` 的 `etf-proxy-metrics.json` 保存期末資產、年化報酬、最大回撤、年度報酬及股息敏感度，SHA-256 `0b465c60a47fbc4837dc085c2a541e7c20ad3d7152b7df259d01655acb31e9fe`。`kibot-receipts.json` SHA-256 為 `0ae62f9ac05517296684b584fd096806ef33ac047e110985eea5f429f4861cff`。

## 擴大全市場的實測與判定

| 候選 | 實際查核 | 本輪判定 |
|---|---|---|
| [Stooq](https://stooq.com/db/h/) | QQQ.US、SPY.US 2025-09-18 至 09-23 日線各回 HTTP 200、796 bytes 的瀏覽器驗證 HTML，未得到 CSV。兩次回執含不同 SHA。 | 未驗實際 OHLCV、原始價口徑或大量取用權。 |
| [Johnbrick123/sp500-data](https://github.com/Johnbrick123/sp500-data/releases/tag/data) | API 回 HTTP 200、270 個資產條目。當時 `prices.parquet` 中繼資料列 235,944,032 bytes、SHA-256 `40065011183fc4de5e571bb93fae62551ae16d6ce21e1647d7cb5daa2af391f9`。 [上游設定](https://github.com/Johnbrick123/sp500-data/blob/main/SETUP.md) · [Tiingo 授權](https://www.tiingo.com/account/billing/pricing) | 可查發布資產，但找不到該價量檔的上游轉授權憑證。僅核中繼資料，未下載行情或驗其列數及全市場覆蓋。 |
| [AmirTrader/YahooFinance](https://huggingface.co/datasets/AmirTrader/YahooFinance) | API 回 HTTP 200，CLI 核公開、無 gate，revision `5da45301909d3eb38756a711a558ec482fc03827`，資料卡標 MIT。 [Yahoo API 條款](https://legal.yahoo.com/us/en/yahoo/terms/product-atos/apitnc/index.html) | 資料卡未提供 Yahoo 上游轉授權證據，僅核中繼資料。ETF、退市、當時可選範圍及實際期間未驗。 |
| [Tiingo Starter](https://www.tiingo.com/account/billing/pricing) | EOD 文件入口 HTTP 200；官方列 $0 及每月 500 個不同代號，API 要本人帳號 token，本機無相應憑證。 [EOD 文件](https://www.tiingo.com/documentation/end-of-day) | 可作第二來源的小切片，實際覆蓋和口徑待有權憑證測試。 |
| [Alpaca Basic](https://docs.alpaca.markets/us/docs/about-market-data-api) | 官方列 2016 起資料且歷史 SIP 查詢需距今至少 15 分鐘；股票端點需帳號憑證。 [歷史 SIP 條件](https://docs.alpaca.markets/us/docs/market-data-faq) · [API 金鑰文件](https://alpaca.markets/sdks/python/market_data.html) | 可試歷史 `feed=sip` 的免費帳號權限和未調整日線。其實際退市覆蓋、開收盤口徑及輸出權仍待驗。 |
| [Alpha Vantage Listing Status](https://www.alphavantage.co/documentation/#listing-status) | 文件列 2010 年後指定日期的 active／delisted 股票及 ETF，需 API key。前輪指定 2017 日期的 demo 未回 CSV。 [前輪證據](../us-market-data-acquisition-20261107/REPORT.md) | 可作歷史名單候選，仍要比對來源時鐘、跨市場缺口、證券身分與改碼。 |
| 既有 CTA／AlgoSeek／QuantConnect | CTA 有歷史快照可獨立交叉核對，覆蓋部分市場。AlgoSeek 教學切片 635,703 筆、止於 2021、約 7% 價格欄位未過既有檢查。QuantConnect 有雲端歷史證券主檔，雲端使用和本機交付權分開。 [前輪實證](../us-market-data-acquisition-20261107/REPORT.md) · [QuantConnect 主檔](https://www.quantconnect.com/data/quantconnect-us-equity-security-master) | CTA 可驗快照，AlgoSeek 限隔離診斷，QuantConnect 若有帳號可另驗雲端。無已取得的全期完整本機資料。 |

來源探查的精確回執見同一目錄 `other-source-receipts.json`，SHA-256 `1c7e638d1530440b7c9317c3f46c21954ed66dff862419cc5b4c6cd77baff847`。

**缺口 `FREE_FORMAL_OHLCV_AND_FULL_PIT_IDENTITY_NOT_AVAILABLE`。** 目前有可重跑的個人評估日線和已核公司行動樣本。正式全市場研究還需當日可得的股票與 ETF 歷史名單、用穩定證券識別連結上市／退市／改碼、可核口徑的未調整價格，以及持有期涉及的公司行動。最小免費接續是以本人 Alpha Vantage 免費金鑰驗 2017、2020、2025 的歷史名單，並以本人 Tiingo Starter token 或 Alpaca Basic 憑證驗 QQQ／SPY、ATVI、SBNY 的界定日。各自先核範圍和本機保存權，再決定批次可行性。現有本機代理已完成其固定買入持有用途，核心＋衛星、波動切換、策略選優與正式淨績效尚未執行。
