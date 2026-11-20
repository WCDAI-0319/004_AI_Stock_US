# us-approved-etf-frontier-value-20261120

美股核准配置是否比簡單 ETF 組合更值得持有

task_id: us-approved-etf-frontier-value-20261120
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 4a2903db3e884a02f160d49cdb260a60675d2832
predecessor_task_id: us-approved-sector-benchmark-position-longrun-20261120
predecessor_state_blob_sha: e9da6185dccaaca286fafcbaa783a736de40402e
predecessor_task_blob_sha: 12af9ccd3af7408d0867991a9a762db087e240ef
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: bfb3d4ff8208b64fc3d314c6a59c695d72cb0466
publication_guard_central_state_blob_sha: e9da6185dccaaca286fafcbaa783a736de40402e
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

- **預計交付**：以美元連續帳裁定：逆波動交易帶與已核准個股的回撤改善，能否由更簡單的 QQQ、SMH 和現金組合複製。交兩種成本、分期、風險匹配與策略取捨。
- **Roadmap 對應**：004 C2 核准名單部位管理及 v3.4 絕對與同風險三美股基準。前案美元逆波動加帶相對 ETF 各半年化僅多 0.42 點，但最大回撤少 13.09 點。最後一案下行配重落後固定比，尚待核對低回撤能否由簡單 ETF 配現金解釋。

publication_status: NATIVE_ACCEPTED
status: RUNNING
native_codex_started: true
native_host_status: ACTIVE_ORIGINAL_THREAD
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT
writer: C_AIStock_11
writer_stopped: false
accepted_input_blob_sha: b82c1e245da1f043f44bd4523e796414ad8c4afe
input_blob_sha: b82c1e245da1f043f44bd4523e796414ad8c4afe
research_executed: true
ci: LOCAL_VERIFIED_PENDING_SOURCE_CI
input_path: RESULTS/us-approved-etf-frontier-value-20261120/INPUT.md
task_path: RESULTS/us-approved-etf-frontier-value-20261120/TASK.md
report_path: RESULTS/us-approved-etf-frontier-value-20261120/REPORT.md

## 發布與接手

Roadmap Alignment PASS。前案[結案紀錄](../us-approved-sector-benchmark-position-longrun-20261120/TASK.md)及原執行緒均已結束。由原 C_AIStock_11 核對固定 INPUT、STATE 與本 TASK 後受理。

## 原生受理

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1f92d-6a76-7eb1-b201-dfad4c0adab1
accepted_at_utc: 2026-11-20T13:39:10.573701+00:00
completion_sha: null

原 C11 本回合於 2026-11-20T13:37:45.612Z 啟動，13:37:46.017Z 讀回 gpt-6.2-sol／high。原執行緒前回合已完成且 Writer 已停，本單沿同一 Writer 接手。

## 研究與本機驗收

112 組帳，76 復用、36 新帳。已核 182,840 筆 NAV、58,770 筆帳務與 6,293 筆模擬成交。簡單 ETF 現金只能複製部分回撤改善。保留 LLY 的兩組交易帶在六個同預算窗口均勝本批可比簡單配置，排除 LLY 及 2024–2025 的比較不足以支持採納。264 項既有加 3 項新測試，共 267 項本機測試通過。2026 未讀。
