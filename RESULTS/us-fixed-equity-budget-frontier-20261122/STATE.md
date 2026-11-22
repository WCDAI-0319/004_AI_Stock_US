# us-fixed-equity-budget-frontier-20261122

004｜固定股票預算與現金的風險報酬比較

task_id: us-fixed-equity-budget-frontier-20261122
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: c8fc207865c50f245557e87a0db342a517dcb329
predecessor_task_id: us-lly-cap-equity-exposure-cash-20261121
predecessor_state_blob_sha: 10df70baaef6dd5eab3aaffba7fe14d5d70a1f66
predecessor_task_blob_sha: 24adbf3ada05b3eb8766de4f28fcebdac7f1ec88
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: 4751597ea9f2835046c6d5aef8bdd8efd186cb07
publication_guard_central_state_blob_sha: 10df70baaef6dd5eab3aaffba7fe14d5d70a1f66
roadmap_reference_sha: 92bc00158eee8be0ca9833e11341fdac871f1d24
detailed_roadmap_reference_sha: 300ae092fd5e674a7e552540c5c341d885dc1b19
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

- **預計交付**：用 2017–2021 事前固定總股票預算，以 25／50 bps 完成 2017–2025 及 2022–2025 連續美元帳。交限幅等權與 QQQ／SMH 配現金，在相近風險相對 SPY／QQQ／SMH 能多賺多少、哪些年度仍落後及配置主線去留。
- **Roadmap 對應**：004 C2 核准名單內部位配置及 v3.4 絕對報酬／同風險雙路。前案限幅等權在共同預算下年化 18.83%，固定 ETF／現金為 15.21%，但未過三基準；動態曝險也未證穩健增量。本單直接驗事前固定股票額度下剩餘的風險報酬空間。

publication_status: NATIVE_ACCEPTED
status: COMPLETE_FIXED_EQUITY_BUDGET_WITH_LIMITATIONS
native_codex_started: true
native_host_status: FINAL_RESPONSE_PENDING
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT
writer: C_AIStock_11
writer_stopped: true
accepted_input_blob_sha: 5087f629b1793da8aa867261e543e63a8bc7b0d1
input_blob_sha: 5087f629b1793da8aa867261e543e63a8bc7b0d1
research_executed: true
ci: SUCCESS
input_path: RESULTS/us-fixed-equity-budget-frontier-20261122/INPUT.md
task_path: RESULTS/us-fixed-equity-budget-frontier-20261122/TASK.md
report_path: RESULTS/us-fixed-equity-budget-frontier-20261122/REPORT.md

## 發布與接手

Roadmap Alignment PASS。前案已證明既有擇時的風險報酬取捨與同曝險比較限制。本單在原 C2 比較跨期可重驗的固定總股票預算，直接核現行雙路。 [原工單](../us-lly-cap-equity-exposure-cash-20261121/TASK.md) 記錄 Writer 停止，已核同一原生回合完成事件及[來源 CI](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/44915258650)。

## 原生受理

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a20181-69df-7332-9425-bf03cc629dd7
accepted_at_utc: 2026-11-22T04:28:05.462148+00:00
completion_sha: 492202b31c6cc5dd6bb6fad459127d55cec9f9dc

原 C11 本回合在 2026-11-22T04:26:28.230Z 啟動，04:26:28.672Z 讀回 gpt-6.2-sol／high。前案回合已結束，前案 Writer 已釋放，同一原執行緒接手本案。

## 研究與本機驗收

64 組帳，40 組復用、24 新帳。已核 104,480 筆 NAV、39,180 筆新帳務、4,880 筆模擬成交。75.93% 同股票額主成本長帳下限幅等權 21.68%／−26.36%，ETF／現金 21.13%／−33.23%。固定風險額度限幅長帳 23.73%／−28.70%，與 SPY 波動失配，2024–2025 落後可比 SMH。兩路均無穩健採用，保留研究對照。276 項本機測試通過。2026 未讀。

## 最終驗收

completion_source_sha: 492202b31c6cc5dd6bb6fad459127d55cec9f9dc
ci_run_id: 44985568537
ci_conclusion: success
local_tests: 276_PASS
comparison_accounts_verified: 64
reused_accounts_verified: 40
new_accounts_reconciled: 24
daily_nav_rows_verified: 104480
new_ledger_rows_verified: 39180
new_simulated_fills_verified: 4880
absolute_return_gate: NOT_MET
same_risk_robust_adoption: NOT_MET
holdout_2026_opened: false
broker_real_performance: UNKNOWN
adoption_status: NOT_ESTABLISHED
completed_at_utc: 2026-11-22T04:33:58.169111+00:00

75.93% 同額時限幅等權的回撤較小。83.31% 固定風險等權主成本長帳年化 23.73%，但 SPY 波動差超限，2024–2025 落後可比 SMH。不升階，留兩配置作研究對照並停止重找固定額度。原 C11 Writer 釋放，宿主最後回覆待完成。 [GitHub CI](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/44985568537)
