# Codex Job State — Current 2026-11-08

task_id: us-gim-exit-reentry-timing-20261108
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
input_blob_sha: 8463cfe971583fb793de2b5d1b635d10a33d1ab0
accepted_input_blob_sha: 8463cfe971583fb793de2b5d1b635d10a33d1ab0
task_path: RESULTS/us-gim-exit-reentry-timing-20261108/TASK.md
report_path: RESULTS/us-gim-exit-reentry-timing-20261108/REPORT.md
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
completion_sha: 557de18b1ee94eff922ffc7e0e024d12ce4e515c
ci: SUCCESS
ci_run_id: 42479696210
research_executed: true
success_gate: EXIT_REENTRY_TIMING_DECISION_READY
research_capital_usd: 100000
research_span: 2017-2025
warmup: 2016
holdout: 2026_SEALED
broker: FUBON_US_SUB_BROKERAGE
cash_research_sensitivity: STRICT_A_VS_FUBON_ELIGIBLE_B
prior_broker_historical_policy: UNKNOWN
predecessor_task_id: us-fubon-buyingpower-gim-replay-20261108
predecessor_status: DECISION_READY
predecessor_writer_stopped: true
predecessor_completion_sha: a9a7276e6a2b25866d49236b5e0c3fc7cbfcab26
predecessor_input_blob_sha: 28702a5b3f72fd20cd2035b1c1db77d347d73a0e
predecessor_state_blob_sha: a7bab70a141af7d0d84e30af8c28023cda839cd1
predecessor_task_blob_sha: fb6a3acd9c29963e5270ab2fd0eca02e96df7295
automatic_routing_enabled: false
no_paid_no_leverage_no_short_no_live: true

本新工單只經GitHub發布，等待使用者於原 C_AIStock_11 Codex thread 執行 do job 與宿主真實受理。保留前案狀態與其真回執，不能借前案inProgress表示本工單已RUNNING。先核現INPUT Git SHA與同一TASK之後同步原生RUNNING；研究達到有數字的退出延遲×重入延遲決策點。

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1bb12-c337-73b1-a965-7489d531ed20
native_turn_started_at: 2026-11-08T12:12:11+00:00

原生 read_thread 核對 local C_AIStock_11、Do、inProgress。主模型與 effort 實際值 UNKNOWN。

research_checkpoint_report_blob_sha: 7c669a1fe4cee5a31dc681ee910f0e5ee24f07ac
local_tests: 67_PASS
a_b_archived_controls_exact: 4
original_defense_windows_audited: 19
timing_replay_accounts: 50

早退與分段再入改善舊 G 的成本後複利及最大回撤，所有預登錄條件下仍落後無 G 長抱的複利。維持研究負結果。C_AIStock_11 已完成並停止此工單研究寫入。2026 封存。
