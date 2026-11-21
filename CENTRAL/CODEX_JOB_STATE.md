# us-approved-lly-cap-allocation-20261121

同一 LLY 上限下的等權與動態配置

task_id: us-approved-lly-cap-allocation-20261121
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 3bf4b088c4f6afebfef6c2e329509f58defbb72b
predecessor_task_id: us-approved-etf-frontier-value-20261120
predecessor_state_blob_sha: 4c6561b2ce4f22800370ba4bc4c0bee197ee80cf
predecessor_task_blob_sha: 69384e83d04afe2621b17f97041cc622f73aa232
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: b82c1e245da1f043f44bd4523e796414ad8c4afe
publication_guard_central_state_blob_sha: 4c6561b2ce4f22800370ba4bc4c0bee197ee80cf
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

- **預計交付**：用相同 LLY 目標上限、總風險、期間與成本的完整美元帳，比較月等權、逆波動及相關性交易帶；若動態調權缺乏穩健增量，交 ETF 核心配現金的可驗證替代與前提調整建議。
- **Roadmap 對應**：004 C2 核准名單部位管理與 v3.4 三個美股基準、絕對和風險相當雙路。前案交易帶對 ETF 的優勢受 LLY 影響，同風險月等權對相關性交易帶 19.74% 對 19.54% CAGR。本單以共同上限判斷動態配置的獨立價值。

publication_status: NATIVE_ACCEPTED
status: COMPLETE_LLY_CAP_RESEARCH_WITH_LIMITATIONS
native_codex_started: true
native_host_status: FINAL_RESPONSE_PENDING
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT
writer: C_AIStock_11
writer_stopped: true
accepted_input_blob_sha: dfb0bb5a0be9e6278d16876bfe5a38a31960e4a1
input_blob_sha: dfb0bb5a0be9e6278d16876bfe5a38a31960e4a1
research_executed: true
ci: SUCCESS
input_path: RESULTS/us-approved-lly-cap-allocation-20261121/INPUT.md
task_path: RESULTS/us-approved-lly-cap-allocation-20261121/TASK.md
report_path: RESULTS/us-approved-lly-cap-allocation-20261121/REPORT.md

## 發布與接手

Roadmap Alignment PASS。前案[結案工單](../us-approved-etf-frontier-value-20261120/TASK.md)與原執行緒均已停止。原 C_AIStock_11 核對本單固定 INPUT、STATE、TASK，依原程序受理。

## 原生受理

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1fdce-56ed-7231-a4ad-4bef7f1a0c39
accepted_at_utc: 2026-11-21T11:13:24.451182+00:00
completion_sha: ef36f46c17f605600e38f6e887ab9f6e40e5d06a

原 C11 本回合於 2026-11-21T11:12:00.769Z 啟動，11:12:01.185Z 讀回 gpt-6.2-sol／high。前案回合已結束且 Writer 已停止，沿原執行緒接手已發布工單。

## 研究與本機驗收

10% 月首目標上限按 2017–2021 的約束覆蓋凍結。144 組帳、112 復用及 32 新帳，核 235,080 筆 NAV、52,240 筆新帳務、2,496 筆月首決策及 15,190 筆模擬成交。長帳主成本同風險下，限幅等權年化 18.83%，高於限幅逆波動 18.11% 與限幅相關性 18.05%。動態未過穩健門檻，保留限幅等權與 ETF／現金作曝險研究比較。270 項本機測試通過，2026 未讀。

## 最終驗收

completion_source_sha: ef36f46c17f605600e38f6e887ab9f6e40e5d06a
ci_run_id: 44898491839
ci_conclusion: success
local_tests: 270_PASS
comparison_accounts_verified: 144
reused_accounts_verified: 112
new_accounts_reconciled: 32
daily_nav_rows_verified: 235080
new_ledger_rows_verified: 52240
preopen_target_checks: 2496
new_simulated_fills_verified: 15190
absolute_return_gate: NOT_MET
same_risk_robust_adoption: NOT_MET
holdout_2026_opened: false
broker_real_performance: UNKNOWN
adoption_status: NOT_ESTABLISHED
completed_at_utc: 2026-11-21T11:19:26.459849+00:00

共同 10% LLY 限幅下，兩種動態未達相對等權的穩健增量。保留限幅等權與已核 ETF／現金為研究對照，暫停動態優化。下一步只研究總曝險與現金管理。本次結案釋放原 C11 Writer，宿主最後回覆待完成。 [GitHub CI](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/44898491839)
