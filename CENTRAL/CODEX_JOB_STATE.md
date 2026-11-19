# us-approved-universe-idle-cash-carry-20261119｜核准名單的閒置美元現金收益

task_id: us-approved-universe-idle-cash-carry-20261119
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 97e77543d89733aa17d8a597c2f5bb4fcd9f8ca8
predecessor_task_id: us-approved-universe-reduce-reentry-20261119
predecessor_state_blob_sha: bf21ec973ad712db50188f6e215c08243f8d06cf
predecessor_task_blob_sha: f1e84ac1f60b7347774ae337063e347b4eca21ed
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: ab290701518a7e154e84c368cd14bfc1b46818c3
publication_guard_central_state_blob_sha: 208697b832595a8f6109024d6266687095ac6b56
roadmap_reference_sha: 92bc00158eee8be0ca9833e11341fdac871f1d24
research_roadmap_reference_sha: 300ae092fd5e674a7e552540c5c341d885dc1b19
spec_reference_sha: f45a2e7dbfc0c6cbad1c9590ba0ae4c66e798757
dispatch_contract_sha: 0f5a25e964af86e2f826a850b86c4fa331501a2f
runtime_mapping_blob_sha: 188a16eee8976e93b9408e96dff4bb3d81c5f348
research_reference_blob_sha: cf769163591753285ce517680ed960f6b57e2d6c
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

- **預計交付**：固定前案交易路徑，重現零收益後，交三臂可計息現金與短端收益前後的完整 NAV、年化、回撤、費用及退場差距回補。
- **Roadmap 對應**：承接 CENTRAL/ROADMAP.md 核准名單與部位管理，以及 RESEARCH_ROADMAP.md 的完整費後組合驗收。前案平均留現金約 1.1%、15.9%、30.5%，本單直接區分可計息現金收益與退場的機會成本。

publication_status: NATIVE_ACCEPTED
status: RUNNING
native_codex_started: true
native_host_status: ACTIVE_ORIGINAL_THREAD
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT
writer: C_AIStock_11
writer_stopped: false
accepted_input_blob_sha: 84370e923039b9cc6321ddad1ca062ccd86b023b
research_executed: true
ci: LOCAL_VERIFIED_PENDING_SOURCE_CI
input_path: RESULTS/us-approved-universe-idle-cash-carry-20261119/INPUT.md
task_path: RESULTS/us-approved-universe-idle-cash-carry-20261119/TASK.md
report_path: RESULTS/us-approved-universe-idle-cash-carry-20261119/REPORT.md

## 接球

已發布，待原 C_AIStock_11 回執。前案已結案，本輪受理與實際模型尚待原宿主確認。

## 原生受理

input_blob_sha: 84370e923039b9cc6321ddad1ca062ccd86b023b
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1f26f-10d8-7910-bdd2-9c3887dc3d4f
accepted_at_utc: 2026-11-19T06:13:49.281072+00:00
completion_sha: null

Codex Desktop 讀回本回合 inProgress、前回合 01a1efe7-c56c-7c82-88fb-14038f8c3802 completed。原回合 task_started 2026-11-19T06:12:07.555Z，turn_context 2026-11-19T06:12:08.043Z 觀測 gpt-6.2-sol／high。固定發布及前案已停寫證據已查驗，由原 C11 單線執行。

## 歷史研究實算

同一批 6,018 個市場日核帳、1,957 筆原股成交保持原樣，各臂零息及原股費用逐項重現。兩成本保守淨息只填回減半與全出原年化落差的 8.4%–9.1%。主成本無濾網、減半、全出費後年化 21.54%／19.03%／16.07%，裁決維持無濾網為報酬主線基準、減半留風控候選。211 筆競標資料逐筆原 XML 核對，兩成本共 14,766 筆逐日紀錄，246 項測試通過。來源 CI 待驗。2026 未進研究，已證實可部署產品與實收保留 UNKNOWN。
