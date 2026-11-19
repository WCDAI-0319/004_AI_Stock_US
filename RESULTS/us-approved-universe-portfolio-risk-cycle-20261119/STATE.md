# us-approved-universe-portfolio-risk-cycle-20261119｜固定名單的組合減碼與回補

task_id: us-approved-universe-portfolio-risk-cycle-20261119
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: c842091be9359a1171643fab02f47a02e5346aac
predecessor_task_id: us-approved-universe-idle-cash-carry-20261119
predecessor_state_blob_sha: 7add2c71776c0b094cc18c565a26f1a3ff05fcf7
predecessor_task_blob_sha: f99b7a1745d45f8a6fa58526914f168945a3bd3f
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: 84370e923039b9cc6321ddad1ca062ccd86b023b
publication_guard_central_state_blob_sha: e1ff4458b5ce713c3a469bd35165f6ddcb8701d0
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

- **預計交付**：同名單費後全帳對照、平均曝險相近的基準、主要跌勢與反彈窗口歸因，判定組合級減碼／回補是否提供足以保留的增量。
- **Roadmap 對應**：承接 CENTRAL/ROADMAP.md 核准名單部位管理及 RESEARCH_ROADMAP.md 完整帳戶驗收。前案個股減碼及閒置收益已實算，直接檢驗替代的組合級減碼／回補。

publication_status: NATIVE_ACCEPTED
status: RUNNING
native_codex_started: true
native_host_status: ACTIVE_ORIGINAL_THREAD
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT
writer: C_AIStock_11
writer_stopped: false
accepted_input_blob_sha: 1be969b0a750fb24efa4a54225be11a7366d60fd
research_executed: true
ci: LOCAL_VERIFIED_PENDING_SOURCE_CI
input_path: RESULTS/us-approved-universe-portfolio-risk-cycle-20261119/INPUT.md
task_path: RESULTS/us-approved-universe-portfolio-risk-cycle-20261119/TASK.md
report_path: RESULTS/us-approved-universe-portfolio-risk-cycle-20261119/REPORT.md

## 接球

待原 C_AIStock_11 受理。發布時沒有新回合回執。

## 原生受理

input_blob_sha: 1be969b0a750fb24efa4a54225be11a7366d60fd
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1f2da-a31b-77b0-a393-1f0811c8f256
accepted_at_utc: 2026-11-19T08:11:08.433413+00:00
completion_sha: null

Codex Desktop 讀回本回合 inProgress、前回合 01a1f26f-10d8-7910-bdd2-9c3887dc3d4f completed。宿主 task_started 2026-11-19T08:09:37.329Z，turn_context 2026-11-19T08:09:37.620Z 觀測 gpt-6.2-sol／high。固定發布與前案停止寫入證據已核，原 C11 單線執行。

## 歷史研究實算

兩種成本共 34 個獨立帳戶，34,102 筆日帳、11,067 筆模擬成交核對。五項基準零息與無濾網保守淨息重現。75% 確認回補主成本年化 20.34%、MDD −20.02%，同曝險事後靜態年化增量 +0.32／+0.11 pp，殘留曝險差，僅列風控候選。50% 確認僅作壓力對照，立即回補兩臂淘汰。無濾網逆波動維持報酬研究基準。249 項本機測試通過，待來源 CI。2026 行情未讀。
