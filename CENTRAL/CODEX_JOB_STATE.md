# us-approved-universe-weight-risk-frontier-20261119｜固定八檔名單的組合權重與換手研究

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
status: RUNNING
native_codex_started: true
native_host_status: ACTIVE_ORIGINAL_THREAD
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT
writer: C_AIStock_11
writer_stopped: false
accepted_input_blob_sha: 36bf2c0b13e801bf08af2c14bea0f572d6fd313c
research_executed: true
ci: LOCAL_VERIFIED_PENDING_SOURCE_CI
input_path: RESULTS/us-approved-universe-weight-risk-frontier-20261119/INPUT.md
task_path: RESULTS/us-approved-universe-weight-risk-frontier-20261119/TASK.md
report_path: RESULTS/us-approved-universe-weight-risk-frontier-20261119/REPORT.md

## 接球

待原 C_AIStock_11 受理，發布時沒有本回合回執。

## 原生受理

input_blob_sha: 36bf2c0b13e801bf08af2c14bea0f572d6fd313c
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1f3b7-4666-7bf1-afcf-0c37a83c6630
accepted_at_utc: 2026-11-19T12:12:00.036664+00:00
completion_sha: null

Codex Desktop 讀回本回合 inProgress、前回合 01a1f2da-a31b-77b0-a393-1f0811c8f256 completed。宿主 task_started 2026-11-19T12:10:37.051Z，turn_context 2026-11-19T12:10:37.408Z 觀測 gpt-6.2-sol／high。固定發布與前案停止寫入證據已核，原 C11 單線執行。

## 歷史研究實算

兩成本共 24 個獨立帳戶、24,072 筆日帳與 6,339 筆模擬成交核對，12 組既有基準精確重現。逆波動加 3 pp 無交易帶的主成本年化 21.83%，MDD −23.42%，換手下降 23.25 pp，可列降換手候選。相關性加帶年化 20.82%，MDD −19.09%，風險配對增量前後段反轉，僅留降波動候選。原逆波動按月留作研究基準，ETF 穿透重疊 UNKNOWN。251 項本機測試通過，來源 CI 待驗。2026 行情未讀。
