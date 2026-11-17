# 資料目錄

| 類別 | 日期 | 來源／hash | 狀態 |
|---|---|---|---|
| 2017–2025 PIT universe、退市與公司行動 | 待定 | UNKNOWN | 未取得／未驗收 |
| 2017–2025 價量、財務可得時間與日曆 | 待定 | UNKNOWN | 未取得／未驗收 |
| 2026 封存驗證資料 | 待定 | UNKNOWN | 尚未封存，不得讀取作研究 |
| 用戶券商持倉截圖 | 2026-11-05 提供 | 不入 Git | 僅作主題線索 |

實際資料放 `DATA/local/`；每個新輸入須另存來源、授權、日期、欄位語義與 SHA manifest。`SOURCE_MANIFEST.json` 現有兩組已准入的發行人配息元件，範圍按除息日，行情與全市場名單另驗。

2017–2025 監管費率文件可查 [Section 31](SEC_SECTION31_2017_2025.csv)。QQQ／SPY 已做發行人文件抽查與限期日線探查，當輪尚無已准入的原始日線或權益資料。來源及 HTTP 回執見 [R1 報告](../RESULTS/us-cost-data-baseline-20261106/REPORT.md#r1-小切片與准入)。

2025-09-18 至 09-23 的 QQQ／SPY 四日交易日曆與指定配息已核為抽樣證據。日線、富邦實收及全期權益事件仍未驗收。見[行情驗收報告](../RESULTS/us-etf-data-admission-20261106/REPORT.md)。

[Kibot 訪客日線評估](../RESULTS/us-free-universe-research-20261106/REPORT.md) 已核兩檔 2016–2025 的逐年交易日覆蓋，並核兩個退市案例與一個代號變更案例。行情原件僅供本機評估，未准入研究 manifest。QQQ 2020-09-21 與 SPY 2021-12-17 已核發行人分配事件。

[本輪資料取得](../RESULTS/us-market-data-acquisition-20261107/REPORT.md) 將 SPY 2016–2025 與 QQQ 2020–2025 的發行人稅前配息列入 manifest。Kibot 與 AlgoSeek 日線、CTA 公開名錄和 SEC 時鐘目前作本機驗證。

[免費日線續查](../RESULTS/us-free-ohlcv-proxy-and-universe-20261107/REPORT.md) 新驗 VTI、IWM、QQQM、SGOV 及兩個退市切片。QQQ／SPY 日線用於固定買入持有的本機代理回測。完整 OHLCV、全市場歷史身分與可交易場地未正式准入。

[Stooq 與替代整包](../RESULTS/us-stooq-bulk-free-20261107/REPORT.md) 確認 Stooq 免費個人下載需圖形驗證碼。HistoricalData.net 的 2022H2 樣本已取得並核對 464 筆日線，限本機評估。IEX 只涵蓋單一場地，SEC 13(f) 季度清冊可作歷史身分抽樣。

[Stooq 下載與覆蓋驗收](../RESULTS/us-stooq-browser-acquisition-20261107/REPORT.md) 已驗 627 MB 原件、13,368 檔 CRC 及 2016–2025 共 16,297,831 筆。限本機個人探索。抽樣可見歷史調價及退市覆蓋缺口，正式行情清冊尚待補證。

[歷史股票池與 827 筆差集稽核](../RESULTS/us-pit-universe-gap-reconciliation-20261107/REPORT.md) 補入 CTA 日終成交、Nasdaq 名錄歷史截面及六檔 Kibot 免費樣本，原件與回執僅存 `DATA/local/`。逐日上市身分及正式未調整價量仍未准入。

[全市場資料建置證據](../RESULTS/us-complete-market-data-20261107/REPORT.md) 保存 CTA 索引和原始摘要、NYSE Group Security Master、UTP 管理訊息與 Nasdaq 目錄快照。DoltHub 正量日線僅作來源評估。已保存 SQLite 與覆蓋 JSON 在 `DATA/local/`，完整逐日資料仍未准入。


[歷史觀察資料庫與季度選股驗證](../RESULTS/us-historical-database-leadership-selection-longrun-20261117/REPORT.md)已實載本機SQLite：34,476主檔觀察、7,806,207價量／錯誤標記、80,788財報context、歷史失敗／退出cohort及分類。使用原免費探索來源與五份SEC companyfacts原件，版本／更新／NOOP／失敗恢復已實測；來源原件和database僅在DATA/local。擴充主檔2022Q4–2025Q4共13季，2017–2025舊105母體36季仍是受限控制；原價、逐日生命週期、完整權益、accepted／first-seen及ETF穿透UNKNOWN，未升全市場正式DATA_READY或含息帳認證。
