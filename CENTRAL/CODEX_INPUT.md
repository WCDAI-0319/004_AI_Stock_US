# 004 Stooq 官方瀏覽器下載與免費美股資料驗收

task_id: us-stooq-browser-acquisition-20261107
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
executor: C_AIStock_11
writer: C_AIStock_11
publication_status: PUBLISHED_NOT_ADMITTED
native_codex_started: false
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
task_path: RESULTS/us-stooq-browser-acquisition-20261107/TASK.md
report_path: RESULTS/us-stooq-browser-acquisition-20261107/REPORT.md
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
predecessor_task_id: us-stooq-bulk-free-20261107

使用者明確授權原 004 Codex 在既有原生執行緒操作**正常官方瀏覽器 UI**，開啟 https://stooq.com/db/h/ 選取 U.S. → Daily → ASCII（約598 MB）的免費 ZIP，合法下載並保存於 004 Repo 本機 ignored DATA/local，繼續 2016 暖機、2017–2025 美股股票＋ETF、退市及代碼更換覆蓋率查核。前任 us-stooq-bulk-free-20261107 已有 BLOCKED、Writer 停止證據；保留原證據、CI、REPORT、TASK，這是新的明確授權工單而非舊單自動重跑。

**真人 CAPTCHA**：若官方下載需要圖形驗證碼，Codex 可以正常瀏覽器進入頁面，交由**使用者本人**在官網輸入；不授權自動辨識、代打服務、偽造 cookies、避開驗證端點或使用任何繞過限制的方式。宿主若無桌面控制能力必須據實回報，不得聲稱已操作。驗證完成後由原 C_AIStock_11 同一 thread 接續下載與資料驗收；並行獨立查找其它合法免費整包資料，不反覆嘗試被拒端點。

不得付款、綁信用卡、開通付費帳戶或訂閱、外洩帳號/金鑰、重發布 Stooq 受限行情、混用 003/002 台股資料、以 2026 做研究或啟動 LIVE。Stooq 個人非商用條款及免費下載使用權要核驗；原始 ZIP 不進 Git、外部雲端或其它 Repo。具體實驗、報告、限制及驗收見同 TASK。取得 ZIP 不等於全市場 PIT 正式准入。

**狀態真實性**：GitHub 發布不等於原生 Codex 執行；必須在原 native thread 有真實受理與回執才將 PREPARED_PENDING_NATIVE_ACCEPTANCE 改為 RUNNING。所有主要取捨與結果回 AI 選股本主對話。
