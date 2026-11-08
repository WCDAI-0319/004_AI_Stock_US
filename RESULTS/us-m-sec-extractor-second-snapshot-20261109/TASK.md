# us-m-sec-extractor-second-snapshot-20261109

task_id: us-m-sec-extractor-second-snapshot-20261109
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
completion_sha: null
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
