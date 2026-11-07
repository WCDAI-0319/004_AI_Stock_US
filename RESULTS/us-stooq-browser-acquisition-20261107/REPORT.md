# Stooq 美股日線下載與歷史覆蓋驗收

已取得 Stooq 美股日線 ASCII ZIP。ZIP 完整性與 2016–2025 日線結構通過驗證，可用於探索。抽樣已確認歷史調價和退市缺口，正式可成交行情及全市場歷史證券身分仍待補證。

## 下載與保存

原 004 Codex 對話續接同一工單和固定 INPUT `5638799e3033c9103a9e8bcf2b97fae7d9bf28c3`。原驗證碼接手 checkpoint 保存在 Git `e9405a2`。使用者在驗證畫面等待接手時明示由 Codex 處理。Edge 以官網表單通過驗證，但下載連結回 `ERR_BLOCKED_BY_CLIENT`。內建瀏覽器重新走同一官方下載流程，官網顯示驗證成功並開始傳輸。瀏覽器事件觀測逾時後，本機檔案由部分下載成長到完整 ZIP。未保存驗證碼圖或答案、cookies 和臨時授權下載網址至專案。

官方入口為 U.S. → Daily → ASCII。頁面明示僅限個人使用，禁止商業用途。已確認下載完成，本機檔 `d_us_txt.zip` 共 627,243,934 bytes，最後寫入時間為 2026-11-07 03:37:43 UTC。原下載與專案忽略區副本的 SHA-256 均為 `cebc2bab22fdda0149cbaa83b019eb1e0c4adb4bdf46694b92f8372ce14930b8`。 [Stooq 官方下載頁](https://stooq.com/db/h/)

## 結構與範圍

ZIP 含 13,382 個項目，其中 13,368 個為資料檔，均讀至 EOF 並通過 ZIP CRC。26 個資料檔為空。依 Stooq 資料夾分組為 Nasdaq 股票 4,669、Nasdaq ETF 991、NYSE 股票 4,490、NYSE ETF 2,894、NYSE MKT 股票 323、NYSE MKT ETF 1。這些數量以供應商資料夾計，含區間外及空檔案，分類未逐檔對證券主檔。

2016–2025 讀到 **16,297,831 筆**日線。對照既有 2,514 個交易日，未見區間內非交易日、單檔重複日、倒序、欄位數錯誤或不合 OHLC 價序。5,334 筆成交量為零，與可成交樣本分開計。VTVX 在兩個 ETF 分組各有一檔，兩者在允許期間皆無資料列。ZIP 完整性校驗只處理檔案位元，資料程式按日期分流，未解析 2026 價量或用於研究。

| 年份 | 當年有列的股票檔 | 當年有列的 ETF 檔 |
|---|---:|---:|
| 2016 暖機 | 3,177 | 1,238 |
| 2017 | 3,383 | 1,365 |
| 2020 | 4,264 | 1,879 |
| 2025 | 7,759 | 3,356 |

本機查核從 repo 根目錄執行 `python tools/check_stooq_archive.py DATA/local/us-stooq-browser-acquisition-20261107/d_us_txt.zip DATA/local/us-free-universe-research-20261106/kibot-evaluation/sessions-2016-2025.txt DATA/local/us-stooq-browser-acquisition-20261107/archive-audit.json`。完整逐年分組、樣本與來源回執留在同一本機資料目錄。核驗結果 `archive-audit.json` 的 SHA-256 為 `082f1528135667a141813f4aba473f4ee45f999c4681d618f3dd0c96295ef00c`。

## 價格與歷史證券覆蓋

- QQQ、SPY、TSLA、META 各有 2,514 個交易日。QQQM 自 2020-10-14 起有 1,310 筆，SGOV 自 2020-05-29 起有 1,406 筆，均比前案 Kibot 樣本晚一個交易日。 [前案日線核對](../us-free-ohlcv-proxy-and-universe-20261107/REPORT.md)
- TSLA 2022-08-24 的 Stooq 收盤約為獨立未調整樣本的三分之一，與拆股後尺度相符。SPY 在 2022 年兩個已核除息日前後亦有向後調價跡象。整包未提供逐筆調整因子或適用時點，最新快照可能將後續事件反映在較早價格。正式帳務需獨立的未調整價與權益，避免重複計入現金分配。 [Tesla 拆股公告](https://www.sec.gov/Archives/edgar/data/1318605/000156459022028207/tsla-ex991_6.htm) · [獨立行情樣本](https://historicaldata.net/samples.html)
- 在 ZIP 內未找到 TWTR、ATVI、SBNY 的原代號檔或以這些代號加分隔符號的別名檔。META 檔涵蓋改碼前日期。另有 NYSE 分組的 FB 檔從 2025-10-16 起出現，其身分未核，不能和 Meta 舊代號串接。 [Meta 改碼申報](https://www.sec.gov/Archives/edgar/data/1326801/000132680122000070/may312022-exhibit991.htm) · [前案退市樣本](../us-stooq-bulk-free-20261107/REPORT.md)
- CTA 2025-09-18 的 Tape A／B 名單有 6,698 列。只取非測試、CTA 合資格股票欄位且代號為純英數的 6,156 個唯一代號，Stooq 同日有正量且 OHLCV 結構合格的精確代號匹配為 5,329 個（86.57%）。這個比例僅反映單日代號交集，尚未逐檔連結穩定證券身分。CTA 該日 InstrumentType 無法區分 ETF，且 Tape C 不在其範圍。2017-01-03 與 2020-01-02 的同類檔回 HTTP 404，該兩年及完整全市場覆蓋率保持 UNKNOWN。 [CTA 官方欄位與範圍](https://www.ctaplan.com/publicdocs/ctaplan/CTA_Symbol_File_Specification.pdf)

本工單的下載與資料驗收完成。Stooq 設為本機個人探索來源，正式行情清冊未新增。全市場正式研究仍須可交易的逐日歷史名單、退市與改碼事件、未調整價量及可追溯權益。本工單未執行策略或基準回測。
