# us-2020-xli-sip-raw-validation-20261108

task_id: us-2020-xli-sip-raw-validation-20261108
status: DECISION_READY
publication_status: NATIVE_ACCEPTED
native_codex_started: true
writer_stopped: true
repo: WCDAI-0319/004_AI_Stock_US
branch: main
executor: C_AIStock_11
writer: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
input_path: CENTRAL/CODEX_INPUT.md
input_blob_sha: 9e99009dcb6d0838b9f231065348a3dae6813e6c
state_path: CENTRAL/CODEX_JOB_STATE.md
report_path: RESULTS/us-2020-xli-sip-raw-validation-20261108/REPORT.md
work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
predecessor_task_id: us-2020-xli-missing-ohlcv-exits-20261108
predecessor_status: DECISION_READY
predecessor_writer_stopped: true
predecessor_task_blob_sha: 613926c3a5f6003fbe548f2ada57f2055f4260dc
completion_sha: 9a7f9312aff01fe576032d4c489902c2f8377a87
research_budget_twd: 0
success_gate: SIP_RAW_SOURCE_GATE_DECISION_READY

## Bounded scope and acceptance

| Package | Single owner | Acceptance |
| --- | --- | --- |
| 1. QuantConnect legal free-cloud data access | C11 | Official terms and actual authorized host access, else explicit source-limited result |
| 2. RTN and old IR historical identifiers and Raw SIP bars | C11 | 20 sessions (2019-12-31 to 2020-01-29) full OHLCV per name, compare CTA HLCV without NYSE Open splicing |
| 3. 2020 XLI 69 names conditional on step 2 PASS | C11 | Raw SIP OHLCV plus PIT comparable reports count at least 56/69 or exact shortfall |
| 4. Entitlement, license, source and report decision | C11 | Tested source version, hashes, rights UNKNOWN, test and CI evidence, one next step |

Re-use prior fixed CTA/NYSE 8-name audit and issuer rights, preserve original reports. Neither 63/69 mixed audit coverage nor having a 20-day NYSE-only Open proves consolidated SIP OHLCV; free cloud access unverified. No full 2017–2025 M wallet backtest, no rerun CFTC/G, no strategy promotion, no 002/003 writes, no payment, external secrets, live trade, leverage or shorts, no 2026 data. Only the original C_AIStock_11 Codex thread can admit this job after user do job. Native receipt and accepted SHA required before execution; HEAD, STATE and TASK must be synchronized, single Writer.

accepted_input_blob_sha: 9e99009dcb6d0838b9f231065348a3dae6813e6c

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
