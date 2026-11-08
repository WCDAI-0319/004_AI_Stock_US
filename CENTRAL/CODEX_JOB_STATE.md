# Codex Job State — Current 2026-11-08

task_id: us-2020-xli-sip-raw-validation-20261108
status: DECISION_READY
publication_status: NATIVE_ACCEPTED
repo: WCDAI-0319/004_AI_Stock_US
branch: main
executor: C_AIStock_11
writer: C_AIStock_11
writer_stopped: true
native_codex_started: true
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
input_path: CENTRAL/CODEX_INPUT.md
input_blob_sha: 9e99009dcb6d0838b9f231065348a3dae6813e6c
accepted_input_blob_sha: 9e99009dcb6d0838b9f231065348a3dae6813e6c
task_path: RESULTS/us-2020-xli-sip-raw-validation-20261108/TASK.md
report_path: RESULTS/us-2020-xli-sip-raw-validation-20261108/REPORT.md
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
completion_sha: 9a7f9312aff01fe576032d4c489902c2f8377a87
success_gate: SIP_RAW_SOURCE_GATE_DECISION_READY
predecessor_task_id: us-2020-xli-missing-ohlcv-exits-20261108
predecessor_status: DECISION_READY
predecessor_writer_stopped: true
predecessor_completion_sha: 09a2fd5d64c284925d768d77af7798b4d1150a15
predecessor_input_blob_sha: 0ffc4f7b4500eea2b79c6c44d392a507dc3ab602
predecessor_state_blob_sha: f75270d5c0aa4f64086f2917613e4fbecd5e8fdb
predecessor_task_blob_sha: 613926c3a5f6003fbe548f2ada57f2055f4260dc
prior_mixed_2020_XLI_coverage: 63_OF_69
prior_formal_consolidated_ohlcv_gate: NOT_PASSED
initial_pilot: RTN_OLD_IR_20_DAYS
target_raw_plus_financial_coverage: 56_OF_69
provider: QUANTCONNECT_CLOUD_TO_VERIFY
provider_entitlement: NOT_CONNECTED
scope: RAW_SIP_SOURCE_VALIDATION_ONLY_NO_FULL_BACKTEST
historical_research: 2017-2025
warmup: 2016
holdout: 2026_SEALED
capital_usd: 100000
normal_budget: CORE_ETF_70_SATELLITE_30
automatic_routing_enabled: false
no_paid_no_trade_no_model_adoption_no_crossrepo: true

由原 C_AIStock_11 接手。先驗兩檔的合法免費雲端權限與原始日線。

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1bbb1-102b-75e2-b3b9-d3ff79b22ef4
native_turn_started_at: 2026-11-08T15:05:06+00:00
native_source_thread_id: 01a1bb50-37cd-7114-9f8b-ed48f2b3a005

宿主已把 Do job 交給原 C_AIStock_11。read_thread 核實本機原生回合 inProgress，並核對發布 HEAD 0a2f84f、INPUT blob、同 TASK 與前案已停止 Writer。主模型及 effort 的觀測值為 UNKNOWN。

ci: SUCCESS
ci_run_id: 42493328948
research_executed: true
research_checkpoint_report_blob_sha: 05c30e71051c095a04d2fe0c66b03d0983e40d30
decision_gate: SIP_RAW_SOURCE_GATE_DECISION_READY
result_scope: SOURCE_LIMITED
formal_two_name_gate: NOT_PASSED
cohort_formal_coverage: NOT_EVALUATED
new_admitted_sip_rows: 0
free_cloud_local_export: NOT_PERMITTED
alternative_probe: ALPACA_HTTP_401
actual_broker_rights: RIGHTS_UNKNOWN
local_tests: 78_PASS

已實查雲端權限、官方條款及唯一替代端點。兩檔 SIP 原始資料無准入，69 檔正式覆蓋未評估。C_AIStock_11 在有允許本機研究的零費用 Alpaca 歷史 SIP 權限時才以同兩檔再驗。Writer 已停止，2026 封存。

[GitHub Actions 核驗](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42493328948)
