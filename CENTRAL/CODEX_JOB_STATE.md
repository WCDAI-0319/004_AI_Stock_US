# Codex Job State — Current 2026-11-08

task_id: us-institutional-flow-g-reentry-20261108
status: DECISION_READY_NEGATIVE
publication_status: NATIVE_ACCEPTED
repo: WCDAI-0319/004_AI_Stock_US
branch: main
executor: C_AIStock_11
writer: C_AIStock_11
writer_stopped: true
native_codex_started: true
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
input_path: CENTRAL/CODEX_INPUT.md
input_blob_sha: d5c9481caabc05041af10ae27da39b545af37cfd
accepted_input_blob_sha: d5c9481caabc05041af10ae27da39b545af37cfd
task_path: RESULTS/us-institutional-flow-g-reentry-20261108/TASK.md
report_path: RESULTS/us-institutional-flow-g-reentry-20261108/REPORT.md
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
completion_sha: daa262547239b81f78019ea3c7dcda75b1a16f0c
ci: SUCCESS
ci_run_id: 42483221685
research_executed: true
success_gate: US_INSTITUTIONAL_FLOW_G_REENTRY_DECISION_READY
predecessor_task_id: us-gim-exit-reentry-timing-20261108
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
predecessor_completion_sha: 557de18b1ee94eff922ffc7e0e024d12ce4e515c
predecessor_input_blob_sha: 8463cfe971583fb793de2b5d1b635d10a33d1ab0
predecessor_state_blob_sha: 86a15e50ea140758f08e367d7b99d1b15ee30d68
predecessor_task_blob_sha: f72791e4d291598caa757d0150bfd15cd5286ed0
reference_g_earlier_exit_staged_reentry_cagr_proxy: 13.04pct
reference_ungated_hold_cagr_proxy: 17.41pct
research_capital_usd: 100000
research_span: 2017-2025
warmup: 2016
holdout: 2026_SEALED
paper_live_or_model_adoption_authorized: false
broker: FUBON_US_SUB_BROKERAGE
workload: OFFICIAL_CFTC_ETF_FLOW_PIT_AND_MATCHED_G_REENTRY
no_cross_repo_writes_no_paid_no_leverage_no_short: true
automatic_routing_enabled: false

本工單已發布待原C_AIStock_11真Do與原生受理。首次受理依原 INPUT SHA 及同TASK 同步RUNNING，不沿用舊completion/receipt冒充本次。前案保留所有退場/重入負結果。注意美股無台股式每日外資買賣超，CFTC每週延後資料和可驗ETF流量不可拿觀測日充公布日。

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1bb39-f402-7060-933e-ebf7918d3d84
native_turn_started_at: 2026-11-08T12:54:59+00:00

原生 read_thread 核對 local C_AIStock_11、Do、inProgress。主模型與 effort 實際值 UNKNOWN。

research_checkpoint_report_blob_sha: eafe5b1a1713363393be8c1ed075f5b0ae1422f2
local_tests: 71_PASS
cftc_reports_cross_checked: 522
positioning_overlay_wallets: 86
issuer_daily_etf_flow_pit: UNKNOWN

CFTC 部位訊號能提早觸發部分買回，但未建立扣成本後的複利增量。C_AIStock_11 已完成並停止此工單研究寫入。2026 封存。
