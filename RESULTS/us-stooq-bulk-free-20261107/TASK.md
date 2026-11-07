# us-stooq-bulk-free-20261107

task_id: us-stooq-bulk-free-20261107
status: BLOCKED
publication_status: PUBLISHED_REMOTE_MATCH
repo: WCDAI-0319/004_AI_Stock_US
branch: main
executor: C_AIStock_11
writer: C_AIStock_11
writer_stopped: true
native_codex_started: true
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
accepted_input_blob_sha: 570b0bba1b883386f9203e62c0265bc053579497
accepted_at: 2026-11-07T00:37:06Z
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
completion_sha: null
report_blob_sha: 5adb619625c3b89da5dd85d0a7440ee9370eef0f
stopped_at: 2026-11-07T00:44:05Z
blocker: STOOQ_MANUAL_CAPTCHA_AND_FULL_PIT_NOT_VERIFIED
download_executed: true
download_scope: HISTORICALDATA_FREE_SAMPLE_2022H2
stooq_bulk_downloaded: false
sample_daily_rows_validated: 464
full_market_pit_admitted: false
backtest_executed: false
research_2026_used: false
ci: PASS
ci_sha: 4a7e200821f4573ec525684eba157562e5b9f760
ci_run_id: 42320042163
predecessor: us-free-ohlcv-proxy-and-universe-20261107 (BLOCKED; writer_stopped=true)

## Goal

使用者 GO：接續已停止的 004 Codex 工作，**優先驗證 Stooq 個人非商用免費歷史美股 ZIP**，若確有合法授權且可經正常瀏覽器下載，取得 2016 暖機與 2017–2025 全美股＋ETF 歷史行情，抽樣比對下市／停牌／改碼，並繼續尋找可與之組合的合法免費歷史名單和權益資料。不能因有一批 ETF 或 S&P500 代理行情便宣稱全美股收集完成。所有重要討論回此 AI 選股主對話，沿用原 C_AIStock_11 native Codex thread，不另開 Writer。

## Actual new evidence and first source

- Stooq official bulk page: https://stooq.com/db/h/ 。截至 2026-11-07 官方頁面在一般網頁抓取回「This site requires JavaScript to verify your browser」。公開第三方查核顯示 bulk ZIP 須一般瀏覽器人工驗證碼，且 Stooq 條款限**個人、非商業用途**，不得再散布。未以官方來源本回合確認實際下載、正式授權範圍或全歷史完整度。不可假設 Stooq 已成功取得，亦不可無限反覆請求被拒端點。
- 第三方正常使用說明的資料包：US/Daily/ASCII -> `d_us_txt.zip`；必要時獨立 World/Daily/ASCII -> `d_world_txt.zip`。只用 Stooq 官網合法入口、其明示的可接受下載方式與正常瀏覽器人工驗證，不做 anti-bot 繞過、cookie 模擬或代理輪轉。用戶本人下載可作明確人工接手；Codex 不應偽稱自己完成下載。
- 入本機被忽略的 `DATA/local/us-stooq-bulk-free-20261107/`。依單一最初 ZIP 保存來源 URL/取得時間/原檔 SHA256/大小/檔內列表/授權聲明和引用位置，且不提交原始行情至 Git。只在取得授權後讀檔；使用非商業個人研究邊界，不公開原始行情與其衍生可替代市場資料。

## Validate and deliver

1. 原 thread 受理時 fresh 核 HEAD、INPUT SHA、STATE、前任 TASK/REPORT 與原協議；保存真實 native acceptance，不把 GitHub 更新當已啟動。
2. 核合法免費**整包**可下載、大小、有效 ZIP、檔案數、交易日、實際所覆蓋年月、原始/調價、股票/ETF 類別、在歷史中已退市或改碼的標的、2016 暖機及 2017/2020/2025 截面。以交易所歷史名錄或其他合法免費來源算覆蓋率分母；不以今日上市清單估 PIT 覆蓋，也不假設多檔 ZIP 就是全市場。
3. 若 Stooq 必須人工 CAPTCHA，先檢查可合法人工下載的官方 UI 操作與必要用戶動作（一次性、具體），同時不停止其它獨立來源調查。Stooq 不可合法取得即標記不可行，不反覆撞驗證。
4. 同步查其它合法**免費且可整包／批次取得**的 2017–2025 美股／ETF OHLCV、退市／證券身份來源（包括先前 `Johnbrick123/sp500-data`、Hugging Face 發布資料，嚴格核對上游 Yahoo/Tiingo/CRSP 轉授權與可下載證據），拒絕以有逐月 500 symbols 額度的 Tiingo Starter 當全市場主來源。只試合法入口，不濫用服務。
5. 首輪有合法可用的真資料後，交 `RESULTS/us-stooq-bulk-free-20261107/REPORT.md`，包含來源與license、HTTP/人工下載證據、raw SHA/樣本計數、股數/日曆/PIT/身份異常、較小代理研究可用與正式淨績效不可用的區分、資料來源最佳可行組合與剩餘缺口。若能驗證有適合的全期資料，依既有研究框架做必要最小真實讀取及可行性測試，不重跑相同前輪 QQQ/SPY 10 組基準。

## Strict scope and stop criteria

**完全免費**，不付款、不訂閱、不提供信用卡、不購買 API key，不繞 CAPTCHA、存取限制或反機器人，不擅自用任何其他帳號或秘密。不得下載未授權內容、不提交受限原始資料；不准修改 003/002、混用台股資料、以 2026 調參或啟動 LIVE。每批重用已有工具、樣本、hash、失敗來源，避免無謂重做。非商用個人研究資料不得當有商業/再散布授權。

精確 user-action blocker 才停，例如 Stooq 必須真人在官方瀏覽器輸入 CAPTCHA 或已有來源實際只允許付款；指出最短一次操作與可證價值。對一個來源卡關時繼續其他合法免費整包來源。真正全市場及歷史 PIT 來源無法免費取得時，列至少 2 個已實際核過的不同路徑與明確缺口，保存 BLOCKED；不把有 partial research proxy 誤記整單 COMPLETE。

## 實際結果

[同工單報告](REPORT.md) 記錄 Stooq 官方入口、個人使用條件和實際 CAPTCHA。另已下載免費的 HistoricalData.net 2022H2 樣本並核對 464 筆日線，實測 IEX 兩個歷史檔可回檔頭，核對 SEC 季度清冊及其本機 HTTP 403。下一個人工動作是到 Stooq 官方頁下載 U.S. → Daily → ASCII ZIP，完成後通知原對話。

本機樣本核對重跑結果一致。19 項測試、治理檢查及成果提交的 [GitHub Actions](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42320042163) 通過。CI 不讀本機受限原件。
