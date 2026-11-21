# us-lly-cap-equity-exposure-cash-20261121

固定美股配置下的降曝險、回補與現金

task_id: us-lly-cap-equity-exposure-cash-20261121
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 23e7f76cbd8f2f0642c62fdb3e8f52ff6be08dd7
predecessor_task_id: us-approved-lly-cap-allocation-20261121
predecessor_state_blob_sha: 296311eb8824dc63328d63849b2c3e5d89fb11e7
predecessor_task_blob_sha: 1f35671d5b3ec29c9d99d77e596d75ca885644d0
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: dfb0bb5a0be9e6278d16876bfe5a38a31960e4a1
publication_guard_central_state_blob_sha: 296311eb8824dc63328d63849b2c3e5d89fb11e7
roadmap_reference_sha: 92bc00158eee8be0ca9833e11341fdac871f1d24
spec_reference_sha: f45a2e7dbfc0c6cbad1c9590ba0ae4c66e798757
dispatch_contract_sha: 0f5a25e964af86e2f826a850b86c4fa331501a2f
runtime_mapping_blob_sha: 188a16eee8976e93b9408e96dff4bb3d81c5f348
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_62_HIGH
requested_main_model: gpt-6.2-sol
requested_main_effort: high
observed_main_model: gpt-6.2-sol
observed_main_effort: high
research_window: 2017-2025
holdout: 2026_SEALED
research_budget_twd: 0

- **預計交付**：固定限幅月等權與 QQQ/SMH/現金對照，完成同曝險預算、同成本的降曝險與回補連續帳，量化費後回撤改善及 CAGR 代價，裁定保留固定或採取擇時。
- **Roadmap 對應**：004 C2 核准名單內部位管理及 v3.4 SPY／QQQ／SMH 雙路。前案在 LLY 10% 共同目標上限下，同風險月等權優於兩種動態調權；已知 75% 五收盤回補方案在舊逆波動帳改善回撤但報酬折損，本單直接驗該規則在簡單配置的淨增量。

publication_status: NATIVE_ACCEPTED
status: COMPLETE_EQUITY_EXPOSURE_RESEARCH_WITH_LIMITATIONS
native_codex_started: true
native_host_status: FINAL_RESPONSE_PENDING
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT
writer: C_AIStock_11
writer_stopped: true
accepted_input_blob_sha: 4751597ea9f2835046c6d5aef8bdd8efd186cb07
input_blob_sha: 4751597ea9f2835046c6d5aef8bdd8efd186cb07
research_executed: true
ci: SUCCESS
input_path: RESULTS/us-lly-cap-equity-exposure-cash-20261121/INPUT.md
task_path: RESULTS/us-lly-cap-equity-exposure-cash-20261121/TASK.md
report_path: RESULTS/us-lly-cap-equity-exposure-cash-20261121/REPORT.md

## 發布與接手

Roadmap Alignment PASS。原 [結案工單](../us-approved-lly-cap-allocation-20261121/TASK.md) 已停止，已核對原生結束回執。原 C_AIStock_11 核對固定 INPUT／STATE／TASK 後受理。

## 原生受理

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1fe87-51b9-73d0-948b-ec20c48403bf
accepted_at_utc: 2026-11-21T14:36:08.826003+00:00
completion_sha: c1c09e050d50cca3ee14dd7b1c90917a4407a163

原 C11 本回合於 2026-11-21T14:34:03.599Z 開始，14:34:04.067Z 讀回 gpt-6.2-sol／high。前案原生回合已完成且 Writer 已釋放，原執行緒受理本單。

## 研究與本機驗收

96 組已核帳，40 復用、56 新。核 161,756 筆 NAV、96,456 筆新帳務、19,813 筆模擬成交。套用降曝險後主成本同預算等權年化 18.15%／MDD −19.41%，原固定 18.83%／−22.82%；ETF 對照亦出現回撤改善及年化折損。同平均曝險診斷未證穩健增量，保留固定組合。273 項本機測試通過，2026 未讀。

## 最終驗收

completion_source_sha: c1c09e050d50cca3ee14dd7b1c90917a4407a163
ci_run_id: 44915258650
ci_conclusion: success
local_tests: 273_PASS
comparison_accounts_verified: 96
reused_accounts_verified: 40
new_accounts_reconciled: 56
daily_nav_rows_verified: 161756
new_ledger_rows_verified: 96456
new_simulated_fills_verified: 19813
absolute_return_gate: NOT_MET
same_risk_robust_adoption: NOT_MET
holdout_2026_opened: false
broker_real_performance: UNKNOWN
adoption_status: NOT_ESTABLISHED
completed_at_utc: 2026-11-21T14:42:32.107427+00:00

75% 加五收盤回補歷史上少跌也少賺。補實際曝險靜態對照後，ETF 的可比費後年化差為負，等權的可比後段增量未達門檻。兩個固定配置繼續作研究對照，暫停這條擇時主線。本次結案釋放原 C11 Writer，宿主最後回覆待完成。 [GitHub CI](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/44915258650)
