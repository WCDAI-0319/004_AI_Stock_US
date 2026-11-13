# us-four-halfyear-ranking-extract-20261113

task_id: us-four-halfyear-ranking-extract-20261113
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 947e2361bebb69f36ba55e18721258c4663d8965
predecessor_task_id: us-c2-etf-stock-opportunity-continue-20261113
predecessor_state_blob_sha: b1ed87a71d7f4622bf7d41ba0d3c4a0bd47fa315
predecessor_task_blob_sha: 917cc7cc94db11a5a242997e4f67072bb4519e91
predecessor_writer_stopped: true
roadmap_reference_sha: 26f1efcf3f1880bba86dc655e305966df5941188
spec_reference_sha: cd48e007e48f597cfa79390e1435360a4e065e4d
dispatch_contract_sha: 0f5a25e964af86e2f826a850b86c4fa331501a2f
runtime_mapping_blob_sha: df56e7a803aab99cc4eb3154452b438bf6537434
work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: gpt-6.1-terra
observed_main_effort: high
research_window: 2017-2025
holdout: 2026_SEALED
research_budget_twd: 0

- **預計交付**：提取2024上／下半年及2025上／下半年四期既有ETF／個股候選排名及策略實際選入，交可直接供使用者選擇的表。
- **Roadmap 對應**：004使用者選擇半年投資重心、策略負責名單內配置；先復用已保存排名／帳本，讓使用者檢視可選標的。

publication_status: NATIVE_ACCEPTED
status: COMPLETE_HISTORICAL_RANKING_EXTRACT
native_codex_started: true
native_host_status: ORIGINAL_THREAD_COMPLETED
writer: C_AIStock_11
writer_stopped: true
input_blob_sha: f6e4cc316bb72bb4d03bcc27bfb7c6ca1ed568cc
accepted_input_blob_sha: f6e4cc316bb72bb4d03bcc27bfb7c6ca1ed568cc
completion_sha: 864e0fb4cf964ef95c7f3624b88f50e6139200e6
research_executed: true
ci: SUCCESS

## 接球
前案已停止；原C_AIStock_11核宿主在途及固定INPUT後真受理。Git發布不是原生啟動，2026封存。

## 原生受理

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1d459-8423-76d3-8e1f-515ae0cdc982
native_receipt_item_id: 01a1d459-8627-7b92-b8d8-23611c2fa6fc
accepted_at_utc: 2026-11-13T09:59:59.262Z

實際 turn_context 為 terra/high，與要求 SOL_HIGH 分列，原 C11 單線執行。

## 完成與驗收

completed_at_utc: 2026-11-13T10:08:44Z
ci_head_sha: 864e0fb4cf964ef95c7f3624b88f50e6139200e6
ci_run_id: 43406796917
local_tests: 204_PASS
periods: 4
ranking_rows: 274
actual_position_order_rows: 35
strategy_replay: NOT_RUN
holdout_status: 2026_SEALED
report_md_blob_sha: d9c3261d0624a35c79c4a56591c7c932bf49b02f
rankings_csv_blob_sha: 4fe3eef95df1183b10214a842326d502837cf4f8
actual_positions_orders_csv_blob_sha: 86c74d35706146fa08d691483fa4b3372fa752b1
sources_json_blob_sha: 6152b3c1b8d169a83f332259226974818d8db564

原C11完成四期候選與當日模擬選入／持有／成交提取，ETF既有排行與重建分數核回原帳；另外算的ETF 126日歷史報酬獨立標記，資料母體限制及不到20檔均列明。未替使用者選股，未重跑策略，不解封2026。
