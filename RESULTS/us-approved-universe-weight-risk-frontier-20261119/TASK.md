# us-approved-universe-weight-risk-frontier-20261119

task_id: us-approved-universe-weight-risk-frontier-20261119
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 851996f0064864f3bb9f720e3e812a4a27bb8633
predecessor_task_id: us-approved-universe-portfolio-risk-cycle-20261119
predecessor_state_blob_sha: e4c57c38fd7fb5c63bd6675eae6fa47747eb533e
predecessor_task_blob_sha: 8158075409bb0bea387f8622b3cb77b2549fd0d7
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: 1be969b0a750fb24efa4a54225be11a7366d60fd
publication_guard_central_state_blob_sha: 1952e1ae6fe0805c08edbdeed4ff525292ad9fb1
roadmap_reference_sha: 92bc00158eee8be0ca9833e11341fdac871f1d24
research_roadmap_reference_sha: 300ae092fd5e674a7e552540c5c341d885dc1b19
spec_reference_sha: f45a2e7dbfc0c6cbad1c9590ba0ae4c66e798757
dispatch_contract_sha: 0f5a25e964af86e2f826a850b86c4fa331501a2f
runtime_mapping_blob_sha: 188a16eee8976e93b9408e96dff4bb3d81c5f348
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_62_HIGH
requested_main_model: gpt-6.2-sol
requested_main_effort: high
observed_main_model: gpt-6.2-sol
observed_main_effort: high
research_window: 2022-2025
holdout: 2026_SEALED
research_budget_twd: 0

- **預計交付**：交付固定核准名單的完整費後配對帳、權重×再平衡交互、同風險對照與基準比較，判定調權重能否改善逆波動的年化／最大回撤折衷。
- **Roadmap 對應**：承接 CENTRAL/ROADMAP.md 核准名單部位管理與 RESEARCH_ROADMAP.md 完整帳戶驗收。前案全組合降曝險的收益增量很小，這一輪檢驗同總目標曝險下的相關性與換手控制。

publication_status: NATIVE_ACCEPTED
status: COMPLETE_WEIGHT_RISK_FRONTIER_RESEARCH_WITH_LIMITATIONS
native_codex_started: true
native_host_status: FINAL_RESPONSE_PENDING
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT
writer: C_AIStock_11
writer_stopped: true
accepted_input_blob_sha: 36bf2c0b13e801bf08af2c14bea0f572d6fd313c
research_executed: true
ci: SUCCESS
input_path: RESULTS/us-approved-universe-weight-risk-frontier-20261119/INPUT.md
task_path: RESULTS/us-approved-universe-weight-risk-frontier-20261119/TASK.md
report_path: RESULTS/us-approved-universe-weight-risk-frontier-20261119/REPORT.md

## 發布與接手

Roadmap Alignment PASS。由使用者在 2026-11-19 明示派工 all next。已核[前案 TASK](../us-approved-universe-portfolio-risk-cycle-20261119/TASK.md)及[STATE](../us-approved-universe-portfolio-risk-cycle-20261119/STATE.md)已結案停寫，本單直接提供上列可驗收研究。由原 C_AIStock_11 依現行派工規範核固定 INPUT、原生回執與同一工作範圍。允許讀本 repo 既有成果和合法必要來源，寫入限本工單成果、必要研究程式及其測試和生命週期回執。受理前不計為研究已啟動。

## 研究與驗收

1. 固定 QQQ、SMH、SPCX、LLY、ETN、VRT、BNTX、AMGN。用既有 2022–2025 同名單資料；SPCX 在無可核交易日維持無部位。重用逆波動 21.54%／−22.73%、月等權、75% 確認回補及 SPY／QQQ／SMH 歷史對照；新組一律沿同原始 100% 目標曝險、月度決策時鐘、盤前確認買力、整股、同兩種成本和淨息口徑。報實現曝險差，現今名單回播的事後選擇限制一併揭露；2026 依既有政策封存。
2. 做固定的 2×2：原逆波動／考慮持股或報酬相關性的風險配置 × 每月按原規則調整／少量固定無交易帶。先確認和前案不等價；優先選一個穩定、能以當時已知價格或成分資料重建的相關性版本（例如以歷史報酬估相似風險、採收縮相關矩陣），訓練窗、權重上下限、無交易帶與省下的現金或餘額處理在看比較結果前固定，須有訓練時鐘或合理外部機制，避免按贏家產品逆推權重。日後證據不足的持股重疊不能回填，可將其列為量化不足。
3. 交同步費後 NAV、CAGR、MDD、逐年、共同跌勢及反彈、換手/費用、最大單名與 ETF 重疊風險、資金使用及容量代理。報與同曝險及風險相近基準的差異，分辨降低換手和分散是否各自有效，配對驗證高成本和歷史前後段。結果不足以改善時保留既有研究基準。無新名單、重新做減碼時鐘掃參或正式部署，不改排程或下單。

## 原生受理

input_blob_sha: 36bf2c0b13e801bf08af2c14bea0f572d6fd313c
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1f3b7-4666-7bf1-afcf-0c37a83c6630
accepted_at_utc: 2026-11-19T12:12:00.036664+00:00
completion_sha: b34e734ed9cc4f0e85fc567a2d23dd63d7c30dd2

Codex Desktop 讀回本回合 inProgress、前回合 01a1f2da-a31b-77b0-a393-1f0811c8f256 completed。宿主 task_started 2026-11-19T12:10:37.051Z，turn_context 2026-11-19T12:10:37.408Z 觀測 gpt-6.2-sol／high。固定發布與前案停止寫入證據已核，原 C11 單線執行。

## 歷史研究實算

兩成本共 24 個獨立帳戶、24,072 筆日帳與 6,339 筆模擬成交核對，12 組既有基準精確重現。逆波動加 3 pp 無交易帶的主成本年化 21.83%，MDD −23.42%，換手下降 23.25 pp，可列降換手候選。相關性加帶年化 20.82%，MDD −19.09%，風險配對增量前後段反轉，僅留降波動候選。原逆波動按月留作研究基準，ETF 穿透重疊 UNKNOWN。251 項本機測試與 GitHub 來源 CI 通過。2026 行情未讀。

## 最終驗收與 Writer 釋放

completion_source_sha: b34e734ed9cc4f0e85fc567a2d23dd63d7c30dd2
ci_run_id: 44522495202
ci_conclusion: success
local_tests: 251_PASS
daily_account_rows_verified: 24072
simulated_fills_verified: 6339
predecessor_baseline_parity: EXACT_12
holdout_2026_opened: false
etf_lookthrough_overlap: UNKNOWN
broker_real_performance: UNKNOWN
adoption_status: NOT_ESTABLISHED
completed_at_utc: 2026-11-19T12:18:28.872592+00:00

原 C11 同回合以 gpt-6.2-sol／high 完成。兩種成本、100% 原始目標、零息、近同波動及前後段比較均核。原逆波動按月維持研究基準，加 3 pp 無交易帶保留降換手候選，相關性加帶留作降波動候選。

本收尾提交後釋放本任務 Writer。原回合宿主最後回覆待完成。

[研究報告](REPORT.md) · [CI 回執](CI_RECEIPT.json) · [GitHub CI](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/44522495202)
