# us-2020-xli-six-sec-m-comparables-20261109

task_id: us-2020-xli-six-sec-m-comparables-20261109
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
input_blob_sha: be81c73994adae6fa2c685c727e716b22688298f
state_path: CENTRAL/CODEX_JOB_STATE.md
report_path: RESULTS/us-2020-xli-six-sec-m-comparables-20261109/REPORT.md
work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
predecessor_task_id: us-2020-xli-sip-raw-validation-20261108
predecessor_status: DECISION_READY
predecessor_writer_stopped: true
predecessor_task_blob_sha: bedcef9c226bb4621b0f2587c6d60284f003a6f9
predecessor_completion_sha: 9a7f9312aff01fe576032d4c489902c2f8377a87
completion_sha: 5308e009c268cd0146478984c0d5635cd9c4ef64
research_budget_twd: 0
success_gate: SIX_SEC_COMPARABLES_PRELIMINARY_M_DECISION_READY

## Mandate
Read official pre-2020-01-30 SEC original filing data for AME, CPRT, J, ITW, SNA, JBHT, identify missing comparable revenue / CFO / CAPEX with same accession, proper period, tags and prior-year comparability; regression-test existing quality M ranking using already archived CTA HLCV, without formal consolidated Open. Keep historical prior M, I, G and full 2017-2025 results unchanged. Formal SIP Raw OHLCV gate stays NOT_PASSED.

## Work packages
| Package | Owner | Scope | Acceptance |
|---|---|---|---|
| 1 Six filing originals and first-seen audit | C11 or one verified read-only helper | Six exact 2020 XLI issuers, prior filing accessions and historical SEC raw document | Dates, unit, fields, labels, filing and compare period, each supported value/UNKNOWN |
| 2 CFO - CAPEX + revenue comparability | C11 only | Original M sign/definitions; J discontinued operation/asset sale separate | J negative FCF is **not** turned positive; no same-issuer multi-tag/quarter-YTD leakage |
| 3 Preliminary same-CTA M ranking | C11 sole Writer | 2020 XLI fixed 69 names and original quality scoring only | Six status changes, before/after top rank and coverage numbers, proxy-only label |
| 4 Regressions and source proof | C11 coordinator | New REPORT/DESIGN/SOURCES/tests only | Six-file source map, exact hash, PIT, original 63 untouched, tests+CI, formal SIP gate unchanged |

No external price-provider re-search, prior sensitivity replay, CFTC/G, full-year portfolio performance, new model adoption, 2026 unsealing, payment, live orders, leverage, sensitive credentials or 002/003 writes. Previous 63/69 blended dataset unchanged, reporting of new work must say PRELIMINARY_M_RANKING_ONLY. Cannot claim formal SIP Raw OHLCV is resolved by missing accounting tags. New published task requires user do job in original C11 Codex; true native receipt + accepted sha saved before work.

accepted_input_blob_sha: be81c73994adae6fa2c685c727e716b22688298f

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1bc56-1e46-7223-ac24-49c124205889
native_turn_started_at: 2026-11-08T18:05:23+00:00
native_source_thread_id: 01a1bb50-37cd-7114-9f8b-ed48f2b3a005

read_thread 核實原 C_AIStock_11 本機原生回合 inProgress，並核對發布 HEAD 2adb01e、INPUT blob、同 TASK 與前案已停止 Writer。主模型及 effort 觀測值為 UNKNOWN。

ci: SUCCESS
ci_run_id: 42508962237
research_executed: true
research_checkpoint_report_blob_sha: fc00523b314fae328c466564f25df0fb34659009
decision_gate: SIX_SEC_COMPARABLES_PRELIMINARY_M_DECISION_READY
result_scope: PRELIMINARY_M_RANKING_ONLY
coverage_basis: PROXY_MIXED_DIAGNOSTIC
new_mixed_coverage: 69_OF_69
verified_sec_originals: 6_OF_6
positive_fcf_ranked: 58_OF_69
m_leader: URI
formal_sip_result: FORMAL_SIP_GATE_NOT_PASSED
local_tests: 82_PASS

六筆原文核對完畢。J 合併 FCF 為負，計入可觀測覆蓋並排除 M 榜。混合覆蓋 69/69，URI 維持第一，CPRT 第五。下一步由 C_AIStock_11 在另一個預定歷史截面盲驗本輪取數規則。本輪 Writer 已停止，2026 封存。

[GitHub Actions 核驗](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42508962237)
