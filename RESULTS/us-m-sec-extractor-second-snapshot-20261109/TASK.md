# us-m-sec-extractor-second-snapshot-20261109

task_id: us-m-sec-extractor-second-snapshot-20261109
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
input_blob_sha: 6c989a2b0d797ef308642e26586b16175812b9c2
state_path: CENTRAL/CODEX_JOB_STATE.md
report_path: RESULTS/us-m-sec-extractor-second-snapshot-20261109/REPORT.md
work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
predecessor_task_id: us-2020-xli-six-sec-m-comparables-20261109
predecessor_status: DECISION_READY
predecessor_writer_stopped: true
predecessor_task_blob_sha: 160345f60d991ce554c991896afc6e4e3447dc61
predecessor_completion_sha: 5308e009c268cd0146478984c0d5635cd9c4ef64
completion_sha: db2dd44493a66ffca98893f9cc09a45ba22df401
research_budget_twd: 0
success_gate: SECOND_SNAPSHOT_SEC_EXTRACTOR_DECISION_READY

## Goal
Validate the SEC original-filing revenue/CFO/CAPEX period-and-tag extraction rules recovered at 2020 XLI across an already fixed *second historical snapshot*, 2025-11-28 XLI. This second snapshot is previously exposed; diagnose cross-time generalization but **do not call it new blind OOS**.

## Work packages
| Scope | Owner | Read/write boundary | Evidence |
|---|---|---|---|
| 2025/11/28 PIT XLI identity + pre-registered test panel | C11 (optional real read-only helper) | Prior ETF/SEC identity read only; new DESIGN/manifest | Same six 2020 issuers where eligible, up to three deterministic additional CIK controls; dated omissions shown |
| Same-accession, same-period SEC revenue/CFO/CAPEX | C11 sole Writer | New validation extractor/targeted tests only | Term labels, accession, release dates, current/prior period/YTD vs Q; J 2020 negative FCF unchanged |
| Preliminary unchanged M rank and old regression | C11 sole Writer | New research namespace; no prior file rewrite | Original 2020 69/69 and M order parity; 2025 changes and failures only if legitimate prior prices exist |
| Evidence and decision | C11 coordinator | New report/TASK/STATE/CI evidence only | Coverage, label failure cases, scope, one next gate, writer stopped |

2016 warmup, 2017–2025 research, 2026 SEALED. Do not rerun CFTC, G, old CTA, rejected SIP/QuantConnect/Alpaca access, previous 2020 sensitivities or full wallet. No payments, external credentials, real trades, 002/003 edits, official model adoption/Champion/FREEZE/LIVE. SEC sources may be read under existing legal access; do not assume portal 403 means an original accounting value is absent. Formal SIP raw OHLCV remains NOT_PASSED. New published input stays immutable; only user do job in original C11 thread establishes native execution.

accepted_input_blob_sha: 6c989a2b0d797ef308642e26586b16175812b9c2

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1bc65-8bb6-73a3-a7dd-cee00dda735e
native_turn_started_at: 2026-11-08T18:22:14+00:00
native_source_thread_id: 01a1bb50-37cd-7114-9f8b-ed48f2b3a005

read_thread 核對原 C_AIStock_11 本機回合 inProgress，發布 HEAD 976b7b3、同 INPUT、STATE、TASK 及前案 Writer 停止。實際模型與 effort 為 UNKNOWN。

ci: SUCCESS
ci_run_id: 42510294354
research_executed: true
research_checkpoint_report_blob_sha: 97a73ff40a92a16197b9a381df637ba538b2861b
decision_gate: SECOND_SNAPSHOT_SEC_EXTRACTOR_DECISION_READY
validation_result: VALIDATION_LIMITED
verified_sec_originals: 9_OF_9
same_scope_comparables: 8_OF_9
prior_2020_full_output_sha256_parity: PASS
mixed_2025_coverage: 75_OF_79
m_leader: PAYX
J_2025_consolidated_fcf_usd: 607472000
J_2025_scope_matched_fcf_margin: UNKNOWN
local_tests: 87_PASS

九份原件已核，四檔新增可用財務，PAYX 維持首名。唯一下一步由 C_AIStock_11 核 2025/J 持續營運 CFO 與 CAPEX 的同範圍證據。本輪 Writer 已停止，2026 封存。

[GitHub Actions 核驗](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42510294354)
