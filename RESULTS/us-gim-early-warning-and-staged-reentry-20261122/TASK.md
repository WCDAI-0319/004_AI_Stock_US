# us-gim-early-warning-and-staged-reentry-20261122

004｜美股市場轉弱時提早減碼與分段回補

task_id: us-gim-early-warning-and-staged-reentry-20261122
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: bf361a4959c53f519a2f942c5aac478c865c7a03
predecessor_task_id: us-fixed-equity-budget-frontier-20261122
predecessor_state_blob_sha: bcfe88f9c0e322cc37770d1a3ea271cf8b05367f
predecessor_task_blob_sha: ab3e2812dc739e5018f19c40b6da4223d09b8dad
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: 5087f629b1793da8aa867261e543e63a8bc7b0d1
publication_guard_central_state_blob_sha: bcfe88f9c0e322cc37770d1a3ea271cf8b05367f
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
diagnostic_only: 2026-11-02..2026-11-20 after rule freeze, previously exposed
research_budget_twd: 0
input_path: RESULTS/us-gim-early-warning-and-staged-reentry-20261122/INPUT.md
task_path: RESULTS/us-gim-early-warning-and-staged-reentry-20261122/TASK.md
state_path: RESULTS/us-gim-early-warning-and-staged-reentry-20261122/STATE.md
report_path: RESULTS/us-gim-early-warning-and-staged-reentry-20261122/REPORT.md

- **預計交付**：驗證信用與市場廣度提早減碼、穩定後分段回補，在美股核准配置費後究竟保住多少錢。交兩配置全期及後段、各次撤出與錯失反彈、11 月事件時間線與單一取捨。
- **Roadmap 對應**：004 C2 核准池部位管理、v3.4 同風險對照。前案固定預算已結束，前次 200 日線減碼回補降低回撤也付出報酬。本單驗證較早的警戒是否在同平均曝險下仍能改善。

input_blob_sha: f7741f68d08e2742396e99023a6409bbc560685a
publication_status: NATIVE_ACCEPTED
status: COMPLETE_EARLY_WARNING_WITH_DIAGNOSTIC_LIMITATIONS
native_codex_started: true
native_host_status: FINAL_RESPONSE_PENDING
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT
writer: C_AIStock_11
writer_stopped: true
accepted_input_blob_sha: f7741f68d08e2742396e99023a6409bbc560685a
research_executed: true
ci: SUCCESS

## Roadmap Alignment PASS

前案固定股票預算、原 SPY 200 日線與歷史 G 誤警的費後結果已核，本次直接驗證提前警戒和回補的增量。[前案](../us-fixed-equity-budget-frontier-20261122/REPORT.md) · [固定 INPUT](INPUT.md)

## 工作與驗收

1. 依核准池既有 LLY 限幅月等權及 QQQ30／SMH70 配現金原帳，對齊本金、費用、利息、整股、可知買力、成交與同日曆。保持 25／50 bps 及既有滑價規費。復用固定預算前案和 SPY 200 日線／五收盤恢復的已驗結果。
2. 以美國本地的信用壓力、產業廣度、VIX 及趨勢作有限條件比較：原規則、提前小幅撤出、分段恢復、兩者合用，和同平均股票比率的固定配置。沿既有樣本前段固定門檻、來源實際公布時間及缺值規則。不得估計當時尚未發布的信用數據。以 2017–2025 及 2022–2025 承接窗口評估；先凍結算法與對照，再看已曝光的 2026 年 11 月。基準沿用 SPY／QQQ／SMH，不加股票。
3. 交每段首次可見、最早可成交、撤出比例、重返半倉／全倉日、避開跌幅、所失反彈、換手成本、淨值淨差、假警報及最差事件；費後期末、年化、最大回撤、恢復時間及等曝險對照齊備。以相同帳實算，不把重疊段的百分點相加。排除單一跌市才會勝的結果。
4. 11 月逐日列出 11/02–11/20 當時發布的訊號與實際能成交的次一開盤，同列最早預警、是否錯過初跌、反彈及第二次下跌、結束時有無完成回補。未結事件按 11/20 市值分開報。不從本次結果反調歷史參數。免費公源若缺資料，保留未知，先交不受影響的比較。回報原 C11 實際模型、來源與結果 SHA、適用測試、CI 及原生受理／停止證據。正式帳本、排程、券商及部署不在本單範圍。

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a202b5-1e4c-7f80-9a0d-d38a941293c7
accepted_at_utc: 2026-11-22T10:06:02.4096344+00:00
completion_sha: 1ad7f65f23f31d75383046be7a92009ca723dc9a

## 研究驗收與 Writer 釋放

completion_source_sha: 1ad7f65f23f31d75383046be7a92009ca723dc9a
historical_freeze_sha: 3da76336ede3a4209efedb61b9f2edfe9b672a21
historical_metrics_sha256: 2e473abe6f67691b25fb2be22e3f78675b162955e7a62bbfc0a6e8f0ab1cd090
event_accounts_sha256: d97a4a84b283179590d4c8cc0aa05dfed6f070726ddca61c709c5ea58d0bc9ed
november_diagnostic_receipt_sha256: 52f2f08b432d15a3b185900d39152545a0c59f66c6521e02fc1a5ff2e0ad7aeb
ci_run_id: 45011873822
historical_ci_run_id: 45011417271
ci_conclusion: success
local_tests: 279_PASS
comparison_accounts_verified: 120
daily_nav_rows_verified: 271440
new_ledger_rows_verified: 208104
new_simulated_fills_verified: 45685
event_rows_verified: 512
adoption_gate: NOT_MET
holdout_2026_opened: false
diagnostic_2026_opened: true
diagnostic_2026_complete_signal_days: 5
diagnostic_2026_vix_days: 15
diagnostic_2026_nov20_nav: UNKNOWN
broker_real_performance: UNKNOWN

兩種成本未證提前減碼或分段回補的跨期穩健增量，保留原固定配置。11/02–11/06 的訊號已驗，11/09–11/20 缺同口徑價格；依工單以 UNKNOWN 保留後半段與 11/20 帳值。原 C11 停止本工單寫入並釋放鎖；此刻原生宿主仍在同一回合產出最後回覆。詳見本單報告與診斷，CI 見 GitHub Actions run 45011873822。
completed_at_utc: 2026-11-22T10:20:26.7697698+00:00
