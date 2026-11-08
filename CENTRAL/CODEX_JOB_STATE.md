# Codex Job State — Current 2026-11-08

task_id: us-fubon-buyingpower-gim-replay-20261108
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
input_blob_sha: 28702a5b3f72fd20cd2035b1c1db77d347d73a0e
accepted_input_blob_sha: 28702a5b3f72fd20cd2035b1c1db77d347d73a0e
task_path: RESULTS/us-fubon-buyingpower-gim-replay-20261108/TASK.md
report_path: RESULTS/us-fubon-buyingpower-gim-replay-20261108/REPORT.md
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
completion_sha: a9a7276e6a2b25866d49236b5e0c3fc7cbfcab26
ci: SUCCESS
ci_run_id: 42474038622
research_executed: true
goal: GIM_BROKER_BUYING_POWER_AND_DYNAMIC_REALLOCATION_PAIRED_DECISION
predecessor_task_id: us-gim-satellite-defense-matched-20261108
predecessor_status: DECISION_READY
predecessor_writer_stopped: true
predecessor_completion_sha: c9073763503abbd858a12f126035a097ca97edfe
predecessor_input_blob_sha: 6a918a3a7c3c92a9846facf2893f8318fb194e16
predecessor_state_blob_sha: 38c2de3c42cc6e921934a4313a780161fd8d9f61
predecessor_task_blob_sha: 33af27484d8f276e8a41e4b3b58cbb0edf3efe97
research_capital_usd: 100000
research_span: 2017-2025
warmup: 2016
holdout: 2026_SEALED
broker: FUBON_US_SUB_BROKERAGE
broker_current_buying_power_policy: CONDITIONAL_UNSETTLED_PLUS_FILLED_SALES
broker_historical_buying_power_policy: BROKER_RULE_HISTORICAL_UNKNOWN
settlement_modes: HISTORICAL_T_PLUS_3_2_1
current_market_settlement: T_PLUS_1
current_customer_buy_debit: T_PLUS_1
current_customer_sell_credit: T_PLUS_2
no_short_no_leverage_no_payment_no_live: true
automatic_routing_enabled: false

已於原生 C_AIStock_11 接受使用者 Do job。前案DECISION_READY、舊報告、程式/來源hash原位保留，對前案研究限於新版本候選對照。
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1bac6-235b-70c2-92de-71721770f02e
native_turn_started_at: 2026-11-08T10:48:29+00:00

原生 read_thread 核對 local C_AIStock_11、Do job 與 inProgress。觀測 model／effort 仍 UNKNOWN。

research_checkpoint_report_blob_sha: f2f226f017f137fc76c80ec0e6ed2299f347a876
decision_gate: BUYING_POWER_GIM_INTERACTION_DECISION_READY
local_tests: 64_PASS
a_accounts_verified_byte_parity: 9
prior_accounts_funding_audit: 43
broker_replay_accounts: 81

富邦在途買力減少資金不足訂單，未扭轉 G 防禦的複利折損。以現有免費代理完成固定訊號配對；個人帳戶與歷史可用規則仍 UNKNOWN。C_AIStock_11 已完成並停止本工單研究寫入。2026 封存。
