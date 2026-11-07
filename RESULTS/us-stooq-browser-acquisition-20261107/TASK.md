# us-stooq-browser-acquisition-20261107

task_id: us-stooq-browser-acquisition-20261107
status: COMPLETE
publication_status: PUBLISHED_REMOTE_MATCH
repo: WCDAI-0319/004_AI_Stock_US
branch: main
executor: C_AIStock_11
writer: C_AIStock_11
writer_stopped: true
native_codex_started: true
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
accepted_input_blob_sha: 5638799e3033c9103a9e8bcf2b97fae7d9bf28c3
accepted_at: 2026-11-07T03:04:56Z
input_blob_sha: 5638799e3033c9103a9e8bcf2b97fae7d9bf28c3
stage: ARCHIVE_VALIDATED
native_ui_available: true
stooq_bulk_downloaded: true
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
completion_sha: 1fd4b1a40c74406589ef1660228f1db4a8c3ac32
report_blob_sha: 5d4aff561f3210cc6c17b950eb49656f3bb2f3db
stopped_at: 2026-11-07T03:47:11Z
archive_sha256: cebc2bab22fdda0149cbaa83b019eb1e0c4adb4bdf46694b92f8372ce14930b8
validated_daily_rows: 16297831
formal_data_admitted: false
formal_blocker: UNADJUSTED_PRICES_AND_FULL_PIT_UNIVERSE_NOT_VERIFIED
research_2026_used: false
browser_tab_id: 1
ci: PASS
ci_sha: 1fd4b1a40c74406589ef1660228f1db4a8c3ac32
ci_run_id: 42335573736
predecessor: us-stooq-bulk-free-20261107 (BLOCKED; writer_stopped=true)
report_path: RESULTS/us-stooq-browser-acquisition-20261107/REPORT.md

## 使用者新授權：正常瀏覽器下載與本機驗證

使用者已明示「派工給 codex，包含授權部分」。授權原 004 Codex C_AIStock_11 使用其**既有合法宿主瀏覽器能力／本機桌面**，開啟 Stooq 官網 https://stooq.com/db/h/，操作正常網站 UI，選取 **U.S. → Daily → ASCII（約 598 MB；d_us_txt.zip）**，以官方網頁提供的正常方式下載可免費取得的歷史行情，並在本專案本機分析。此為授權資料取得，不是付費、帳號憑證、繞過 CAPTCHA/反機器人或取用第三方權限的授權。

**驗證碼界線**：若官方要求真人圖形 CAPTCHA，Codex 不得自行程式化破解、使用 CAPTCHA 打碼服務、擷取 cookie/API 繞過或模擬無驗證批次請求。可在既有桌面瀏覽器正常開啟並停在驗證畫面，通知使用者本人於官網完成 CAPTCHA，完成後由同一個原 Codex thread 合法接續下載。使用者授權瀏覽器 UI 操作，不代表驗證碼已完成，也不代表任何來源的授權或使用條款已通過。若原生宿主根本沒有 UI 操作能力，記精確能力阻擋，提供唯一最短人工下載接手，不虛構「已點擊」。

## 下載與驗收範圍

- 原資料僅限 004 專案，保存於 ignored `DATA/local/us-stooq-browser-acquisition-20261107/`；保留 source URL、可用的官方授權條款、UTC、原 ZIP byte size、SHA-256、ZIP CRC 與檔案數目、重新讀取可驗回執。不可把受限原始行情推到 GitHub、外部雲端或其它 Repo，非商用個人使用不得冒稱有再散布權。
- 確認 2016 暖機、2017–2025 研究的歷史日期與價量完整度、原始 vs. split-adjusted 價格、股票／ETF 類別、已退市／改代碼涵蓋。用 QQQ/SPY、QQQM、SGOV、TSLA 拆股、TWTR/ATVI 併購、SBNY 停牌、FB/META 換碼做必要樣本，另按可驗交易所／歷史名單建立逐年分母；不把未知分母填為全市場 100%。
- 若官方 ZIP 包含 2026，隔離保存原 ZIP，但研究程式不得讀入、統計、查詢或以之調參。2026 不解封。沿用既有 Kibot/CTA/AlgoSeek/issuer 資料的已驗證證據而非重跑。
- 允許使用現有受託工具對本機已合法下載檔案做結構檢查、轉換與小範圍研究；不准付款、訂閱、試用付費計畫、提供信用卡、建立付費帳號、憑證外傳、繞 rate limit 或重新發布有授權限制的原始檔。僅免費且合法的整包／批次來源。Tiingo 500 symbols/month 不當作全市場解法。
- 取得 ZIP 後可自動進行實際讀取、抽樣與資料覆蓋報告；正式模型／全市場淨績效必須有完整可交易 PIT、權益及費用的分級驗證，不能因拿到 ZIP 就宣稱資料全完成。
- Stooq CAPTCHA 若須真人協助，**同時**繼續可獨立調查的其它合法免費完整歷史來源，不得重複撞受拒端點。無可行其它路徑或真人動作尚未完成，保存 `BLOCKED_USER_ACTION` 精確阻擋，不以找不到資料泛稱全部失敗。

## 任務治理與交付

1. 原 Codex 執行緒在真正受理前 fresh 讀現 INPUT/STATE/本 TASK、上一輪 Stooq REPORT 與治理；確認前案 BLOCKED、writer_stopped=true。按原接受快照只用 C_AIStock_11 一位 Writer，不開重複 Agent。
2. 原生執行時記實際 UI 工具／點選、官方頁下載結果，或明確 `NATIVE_UI_UNAVAILABLE`／`CAPTCHA_USER_ACTION_REQUIRED`。GitHub 派工本身不等於原生啟動。
3. 交付 `RESULTS/us-stooq-browser-acquisition-20261107/REPORT.md`、資料檢查程式／必要非敏感 manifest、來源與文件 SHA、正負結果、實際本機測試與精確 CI 回執。只提交研究可公開的流程、摘要及校驗，不提交 Stooq 原始 ZIP、私人 cookie、CAPTCHA 圖／答案或 token。
4. 成功下載後，不停在「下載成功」而是繼續真實覆蓋率與 PIT/權益缺口評估。若需要真人輸入驗證碼，回報頁面位置與原本 004 Codex 接球方式，等使用者本人完成後同原 task/thread 接續，不必另造同級 Agent。

## 本輪原生執行

驗證碼交接時，使用者回覆「我授權你處理 我不在電腦前」。原 Writer 依此授權接手當時的 Stooq 官方表單，使用者原先本人輸入的安排由本次授權更新。原 INPUT 與工單身分保留，初次交接的事實存於 Git e9405a2。

已下載 627,243,934 bytes，原件只留本機。13,368 個資料檔完成 CRC 檢查，掃描 2016–2025 共 16,297,831 筆。已確認調整價與退市覆蓋限制，成果與驗收範圍見[報告](REPORT.md)。

本機 19 項測試與治理檢查通過，ZIP 重掃得到相同筆數。成果提交的 [GitHub Actions](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42335573736) 通過，CI 只檢查程式與治理。
