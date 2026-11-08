# us-m-historical-universe-quality-migration-20261108

task_id: us-m-historical-universe-quality-migration-20261108
status: DECISION_READY
publication_status: NATIVE_ACCEPTED
native_codex_started: true
writer_stopped: true
repo: WCDAI-0319/004_AI_Stock_US
branch: main
writer: C_AIStock_11
executor: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
input_path: CENTRAL/CODEX_INPUT.md
input_blob_sha: d87db957b7b5110a9223c0b7eb3b4109bab1b24e
state_path: CENTRAL/CODEX_JOB_STATE.md
report_path: RESULTS/us-m-historical-universe-quality-migration-20261108/REPORT.md
work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
predecessor_task_id: us-m-satellite-pool-bias-scale-audit-20261108
predecessor_status: DECISION_READY
predecessor_writer_stopped: true
predecessor_task_blob_sha: 76e53925f1b152ec47b82e50efea59accc8aafb8
predecessor_completion_sha: 589134a6cfb80b652ed2ea8c95fd4cbc40c7ad05
completion_sha: 51d917ae7cbd9d232578dce1c002710fb3698fc0
research_budget_twd: 0
success_gate: M_HISTORICAL_UNIVERSE_MIGRATION_DECISION_READY

## Research question
With the **original unchanged M factor, ranking and 70/30 research budgets**, does replacing the fixed 2016 nine-ticker survivor pool with stocks that were truly eligible **as of** 2020-01-30 and 2025-11-28 change which quality/growth satellite stocks could have been selected? A two-snapshot point-in-time cohort and rank audit, **not** yet 2017–2025 full strategy optimization or performance adoption.

| Work package | Owner | Edit bounds | Acceptance |
|---|---|---|---|
| Historical XLK/XLI/XLU disclosure and CIK/stock-class identity | C11; optional read-only verified helper | New 004 task evidence | Each date source available before open; denominator, mapping at least 90% or documented fail |
| Price/volume + SEC financial PIT & retired issuers | C11; optional read-only verified helper | New task evidence only | 20 market-day prices + comparable reports at least 80% or documented fail; ACIA/AJRD/AGR not dropped for lack of later quotes |
| Original-M ranked dynamic cohort vs fixed nine/controls | C11 single Writer | New research comparisons only | Same formula/time of availability; before-after entrants/exits, rank changes, liquidity control, quality of evidence |
| Reproducibility and next gate | C11 coordinator | New REPORT/DESIGN/SOURCES/tests/STATE/TASK | Evidence, costs/unknown, test/CI, go/no-go for separate later continuous M wallet study |

Read exact fixed INPUT for boundaries. Retain all predecessor and CFTC/G results unchanged; reject hindsight ETF components, present-day winners, missing-as-zero and 2026 performance. Price identities, acquisition/delisting cash and GE/EXC/NEE financial issues must be marked UNKNOWN where unreconciled; no full-year alpha claims from these snapshots. No fees/new services/live trading/broker credentials, no changes to 002/003, no formal Champion/Freeze/LIVE or core stock approval.

## Native handoff
This GitHub publication is not Codex admission. User starts original C_AIStock_11 Codex with `do job`; after fresh INPUT/STATE/TASK HEAD readback, C11 saves real native receipt/accepted INPUT SHA, updates RUNNING before work, and at the evidence-backed decision gate stops Writer and publishes truthful status/test/CI. Reuse old agent; no blind helper spawn.

accepted_input_blob_sha: d87db957b7b5110a9223c0b7eb3b4109bab1b24e

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1bb7c-5db3-7460-b6bf-aea3d18fbfe9
native_turn_started_at: 2026-11-08T14:07:32+00:00

宿主 send_message_to_thread 收到 Do job，來源執行緒 01a1bb50-37cd-7114-9f8b-ed48f2b3a005。原生 read_thread 核對 local C_AIStock_11 及此次 inProgress。主模型與 effort 實際值 UNKNOWN。

ci: SUCCESS
ci_run_id: 42489703459
research_executed: true
research_checkpoint_report_blob_sha: 10962cbb336ed8a7fcee4769bcecb802e2552165
decision_gate: M_HISTORICAL_UNIVERSE_MIGRATION_DECISION_READY
result_scope: SOURCE_LIMITED
formal_raw_quote_financial_gate: NOT_PASSED
historical_identity_mapped: 343_OF_343_DISCLOSURE_ROWS
proxy_quote_financial_gate: 5_OF_6_COHORTS_2020_XLI_55_OF_69
m_top_pick_changes: 5_OF_6
local_tests: 76_PASS

已交付兩個歷史截面與原 M 排名。正式原始價量關卡尚未通過。唯一下一步由 C_AIStock_11 先核 2020 XLI 八個缺價對象的合法未調整日線與退出權益。本輪 Writer 已停止。2026 封存。

[GitHub Actions 核驗](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42489703459)
