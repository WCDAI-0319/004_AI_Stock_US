# us-2020-xli-sip-raw-validation-20261108

task_id: us-2020-xli-sip-raw-validation-20261108
status: PUBLISHED_AWAIT_NATIVE_DO
publication_status: PUBLISHED_NOT_ADMITTED
native_codex_started: false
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
completion_sha: null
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
