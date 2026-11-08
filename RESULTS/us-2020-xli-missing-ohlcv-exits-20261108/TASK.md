# us-2020-xli-missing-ohlcv-exits-20261108

task_id: us-2020-xli-missing-ohlcv-exits-20261108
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
input_blob_sha: 0ffc4f7b4500eea2b79c6c44d392a507dc3ab602
state_path: CENTRAL/CODEX_JOB_STATE.md
report_path: RESULTS/us-2020-xli-missing-ohlcv-exits-20261108/REPORT.md
work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
predecessor_task_id: us-m-historical-universe-quality-migration-20261108
predecessor_status: DECISION_READY
predecessor_writer_stopped: true
predecessor_task_blob_sha: b9f3d008daf5108343de4ffa62884ada496eaaea
predecessor_completion_sha: 51d917ae7cbd9d232578dce1c002710fb3698fc0
completion_sha: 09a2fd5d64c284925d768d77af7798b4d1150a15
research_budget_twd: 0
success_gate: 2020_XLI_RAW_PRICE_AND_EXIT_RIGHTS_DECISION_READY

## Mission
Audit the 8 historical XLI 2020-01-30 securities with missing previous 20 full session *unadjusted* OHLCV and associated exit or merger rights: ARNC, RTN, UTX, FBHS, IR, INFO, NLSN, KSU. Use historical issuer and ticker/CIK identity. This is the single missing source step from the predecessor 55/69 quote+financial proxy coverage; six cohorts still fail formal unadjusted data gate. Read predecessor `RANKINGS.json`, `SOURCES.json` and `REPORT.md` but do not modify them.

## Bounded work packages
| Work | Owner | Writes | Acceptance |
|---|---|---|---|
| Source legality and historical identities | C11 with optional verified read-only helper | New result evidence only | URL, license, PIT clock, symbol/CIK/market, 8-row status |
| Free genuine historical 20-day unadjusted OHLCV | C11 sole writer | New source manifest + local ignored raw if licensed | Daily coverage, nonadjusted vs adjusted, close/volume, 2020/1/30 eligibility, evidence or explicit no-legal-source |
| Corporate actions/exit claims | C11 sole writer | New task events only | SEC dated 8-K/8937/cash-stock rights, missing tagged UNKNOWN, no future ticker substitution |
| Audit decision and next scientific gate | C11 coordinator | New TASK/REPORT/DESIGN and exact tests | Honest 55/69 revision, what changes old M rank, whether formal gate passes, one smallest next step |

No historical full-wallet 2017-2025 model optimization, no rerun G/CFTC, no upgrade M or automatic new dispatch. 2026 SEALED, 002/003 unchanged, no payment, broker login, real orders, leverage, short or Champion/Freeze/LIVE. Input fixed after publication. Actual C11 native thread user `do job` is required, after which C11 saves accepted SHA and native evidence to STATE+TASK before substantive work. Close only with a verifiable report and STOPPED Writer.

accepted_input_blob_sha: 0ffc4f7b4500eea2b79c6c44d392a507dc3ab602

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1bb98-5c73-7af3-8667-f6b87a32eae4
native_turn_started_at: 2026-11-08T14:38:07+00:00
native_source_thread_id: 01a1bb50-37cd-7114-9f8b-ed48f2b3a005

原 C_AIStock_11 已於宿主接到 Do job。read_thread 核實此本機回合 inProgress，並核對發布提交 2d241c7、INPUT blob、原 TASK 與前案已停止 Writer。實際模型與 effort 為 UNKNOWN。

ci: SUCCESS
ci_run_id: 42491521238
research_executed: true
research_checkpoint_report_blob_sha: 3e30f38988c756f69ea3e2371f4d0e6984a60bb5
decision_gate: 2020_XLI_RAW_PRICE_AND_EXIT_RIGHTS_DECISION_READY
result_scope: PARTIAL_SOURCE_LIMITED
mixed_quote_financial_coverage: 63_OF_69
cta_hlcv_evidence: 8_OF_8_WITH_20_SESSIONS
nyse_only_ohlcv_evidence: 8_OF_8_WITH_20_SESSIONS
formal_consolidated_ohlcv_gate: NOT_PASSED
issuer_corporate_action_terms: 8_OF_8
actual_broker_entitlements_and_credit_timing: RIGHTS_UNKNOWN
m_leader: URI_UNCHANGED
local_tests: 78_PASS

已驗 CTA 綜合 HLCV、NYSE 場地 OHLCV 與八檔退出條款，混合診斷 63/69，URI 首名維持。下一步由 C_AIStock_11 用免費雲端可得的單一 SIP 來源驗同一 2020 XLI 視窗，先核 RTN 與舊 IR。正式原始行情關卡待驗，本輪 Writer 已停止，2026 封存。

[GitHub Actions 核驗](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42491521238)
