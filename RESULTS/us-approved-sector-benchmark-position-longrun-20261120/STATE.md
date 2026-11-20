# us-approved-sector-benchmark-position-longrun-20261120

LLY 產業對照與核准 ETF 核心的部位比較

task_id: us-approved-sector-benchmark-position-longrun-20261120
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 2857b070825cb4f5229a5d12f39c65d80d70a176
predecessor_task_id: us-approved-stock-etf-replacement-20261120
predecessor_state_blob_sha: 4a4d21a47a23147e69b666a3b2b7757f41a0b0ae
predecessor_task_blob_sha: cc7c53185aed7ece9ba9e27567371dd342a72c34
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: c63ab29f8108e9b89f1f0a23cddb89006b42074a
publication_guard_central_state_blob_sha: 4a4d21a47a23147e69b666a3b2b7757f41a0b0ae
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

- **預計交付**：交 LLY 的產業匹配、同窗口成本後差額與情境判斷，以及未達標或效益過小時的核准 QQQ／SMH 核心部位實驗。用絕對及同風險三基準交配置取捨。
- **Roadmap 對應**：004 C2 核准名單部位管理及 v3.4 雙路驗收。前案 LLY 淨差一致但 108 個月皆無合格匹配，固定組年化較 ETF 各半高 0.89 點仍未過門檻。先處理歸因，再檢驗對核心配置有實質影響的方法。

publication_status: NATIVE_ACCEPTED
status: COMPLETE_SECTOR_CORE_RESEARCH_WITH_LIMITATIONS
native_codex_started: true
native_host_status: FINAL_RESPONSE_PENDING
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT
writer: C_AIStock_11
writer_stopped: true
accepted_input_blob_sha: bfb3d4ff8208b64fc3d314c6a59c695d72cb0466
input_blob_sha: bfb3d4ff8208b64fc3d314c6a59c695d72cb0466
research_executed: true
ci: SUCCESS
input_path: RESULTS/us-approved-sector-benchmark-position-longrun-20261120/INPUT.md
task_path: RESULTS/us-approved-sector-benchmark-position-longrun-20261120/TASK.md
report_path: RESULTS/us-approved-sector-benchmark-position-longrun-20261120/REPORT.md

## 發布與接手

原 C_AIStock_11 接至本案研究檢查點。Roadmap Alignment PASS，依據見[前案](../us-approved-stock-etf-replacement-20261120/TASK.md)。核對固定 INPUT、STATE、TASK 及原生回合，按既有程序受理。

## 原生受理

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1f8c1-9fad-7751-97cd-b37b83e4f57b
accepted_at_utc: 2026-11-20T11:41:44.637544+00:00
completion_sha: a4d08b528b26104fb321d01cead07cd84dc78895

原 Desktop 本回合 2026-11-20T11:40:01.491Z 開始，同回合讀回 gpt-6.2-sol／high。前案宿主回合已完成、Writer 已停。原 C11 接手本單。

## 研究與本機驗收

144 組帳完成，84 組原帳復用、60 組新帳。221,040 筆 NAV、92,100 筆帳務和 27,533 筆模擬成交均核對。XLV 改善 LLY 匹配至 32/108 月，未達 80% 門檻。下行核心規則主成本長帳費後 25.85%，落後固定 26.49% 和同目標靜態 26.35%，兩基準路徑均未通過。2026 未讀，264 項本機測試通過。

## 最終驗收

completion_source_sha: a4d08b528b26104fb321d01cead07cd84dc78895
ci_run_id: 44730466265
ci_conclusion: success
local_tests: 264_PASS
comparison_accounts_verified: 144
reused_accounts_verified: 84
new_accounts_reconciled: 60
daily_nav_rows_verified: 221040
new_ledger_rows_verified: 92100
new_simulated_fills_verified: 27533
absolute_return_gate: NOT_MET
matched_three_benchmark_gate: NOT_MET
holdout_2026_opened: false
broker_real_performance: UNKNOWN
adoption_status: NOT_ESTABLISHED
completed_at_utc: 2026-11-20T11:48:15.001108+00:00

含 XLV 的替代在長帳由 0/108 改到 32/108，但無法分離 LLY 自身貢獻。核心下行調整在兩成本與三窗口落後固定與同窗目標靜態，亦未過 v3.4 雙路。維持 ETF 研究主對照與固定個股對照。本次結案釋放原 C11 Writer，宿主最後回覆待完成。 [GitHub CI](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/44730466265)
