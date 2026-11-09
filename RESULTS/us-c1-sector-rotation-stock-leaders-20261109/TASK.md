# us-c1-sector-rotation-stock-leaders-20261109

task_id: us-c1-sector-rotation-stock-leaders-20261109
repo: WCDAI-0319/004_AI_Stock_US
branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
publication_status: NATIVE_ACCEPTED
native_codex_started: true
native_routing_status: NATIVE_ACCEPTED
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
task_path: RESULTS/us-c1-sector-rotation-stock-leaders-20261109/TASK.md
design_path: RESULTS/us-c1-sector-rotation-stock-leaders-20261109/DESIGN.md
report_path: RESULTS/us-c1-sector-rotation-stock-leaders-20261109/REPORT.md
predecessor_task_id: us-c1-g-downside-volatility-gate-20261109
predecessor_status: DECISION_READY
predecessor_writer_stopped: true
predecessor_state_blob_sha: 52239f39786d91ce225a00e009162053dfb0044d
predecessor_task_blob_sha: d86c4ae2b28f894b2fd7111502bdd3d461f3ad96
predecessor_research_sha: 3d97e96455e60701c149a92df76686d1c83d42d4
predecessor_completion_sha: 7e40f5117b112ea9f5a5b08561f182e2b64a2772
continuation_authorization: ACTIVE_C1_COORDINATOR_CONTROLLED
research_budget_twd: 0
design_blob_sha: 1891462ee823e13164e46ccc8096bf9cd1b55c49
roadmap_alignment_publisher_review: PASS_C1_MATCHED_SECTOR_AND_STOCK_CANDIDATES
roadmap_alignment_reference_sha: 165b845c080df7bcaeaa791baabed127d85d8b9f
roadmap_alignment_contract_sha: c26a05a6a32f12cc89aa5ad755c9a517ca8bace7
status: DECISION_READY_SOURCE_LIMITED
writer_stopped: true
reuse_decision: ORIGINAL_C11_NATIVE_ACCEPTED

- **預計交付**：同帳本 SMH／SOXX 權重與 G 配對、固定類股／跨類股輪動 × ETF／強勢個股主矩陣與留現金對照。交逐年與全期績效、實際個股成交、風險與曝險歸因、資料限制、保留／淘汰及可重現證據。
- **Roadmap 對應**：v3.0 C1 同帳戶候選實證。直接回答舊防禦避跌卻錯過反彈的結果能否靠移轉類股改善，以及個股選擇能否在同類股預算上提供增量。

## 發布與接手

Roadmap alignment PASS。既有 G 下行波動結果保留 17.73%／−30.11% 對同籃長抱 19.29%／−30.88%，本單直接比較是否能移轉類股風險並保留複利。前案 GitHub STATE／TASK 結案、Writer 已停止，研究 SHA 對應 CI 42588635647 success；原 C11 即時宿主無法核對，Codex Cloud 查詢回 401，本地 app-server 未回傳該執行緒狀態。優先重用原 C11，不另建執行者。沿原 L3／SOL_HIGH 請求配置，實際 runtime 與受理時間等候宿主回執。共用訊號、面板和帳本由單一 Writer 計算。

## 讀寫範圍與驗收

1. 只讀 004 既有研究、共同美股帳務、合法歷史資料與前案來源。確認 HEAD、INPUT blob、DESIGN、TASK／STATE 身分，記真實受理。
2. 可寫本任務目錄、直接必要的 004 研究程式與測試、來源 manifest 及依流程維護本任務 STATE／STATUS。INPUT 固定。原始資料、持倉與大宗帳本留本機，其他 Repo 不在本單範圍。
3. 依 [DESIGN](DESIGN.md) 固定候選和門檻後，以同成本交配置組和類股×個股組的實測。個股資料若不足，完成 ETF 獨立配對，個股結論清楚標示可比較期間與缺口。交實際個股成交、策略歸因、來源、核帳、可重現命令、測試與 CI／成果 SHA。終態同步登記，Writer 停止。

## 原生受理

accepted_input_blob_sha: 0167c4178bcaed42f80cad55e8a897383c704f9d
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1c089-d53c-7e01-bba8-3ae8f4335ac2
native_started_utc: 2026-11-09T13:40:20Z
native_receipt_item_id: 01a1c089-d567-7033-a279-72e621b8b8e2

使用者在原 C11 下達 DO job。前回合已完成，固定 INPUT、STATE、TASK、DESIGN 及遠端 HEAD 已核。實際模型與 effort 為 UNKNOWN。

## 未完成紀錄

已核前案個股候選財報與退出資料限制。固定新候選規則、ETF／個股矩陣、研究結果與 CI 均尚未完成，本回合 Writer 停止。

原 C11 依使用者 DO JOB 接續同一 INPUT，前回合未完成歷史保留。

resume_turn_id: 01a1c08c-f94d-76a1-a1c9-0195a236b8d0
resume_started_utc: 2026-11-09T13:43:46Z
resume_receipt_item_id: 01a1c08c-f978-7060-97a4-f350d00e5c65

## 終態驗收

`DECISION_READY_SOURCE_LIMITED`，`writer_stopped=true`。84 組配對與 4 個診斷各 2,262 日，輪動及受限小池的強勢股規則淘汰。SMH 30% 年化 23.71%、回撤 −38.25%，列歷史集中對照。原 C3 停止判斷與 2026 封存保留。

研究 `b626407cbf0dd0e4f0084a573c27fa13e6b894f8`、報告 blob `eb79faeea4909c1f17446f7352d7ab5f4aaca962`。140 項本機測試與 [GitHub CI 42629073740](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42629073740) 通過。見 [報告](REPORT.md)、[數值](METRICS.json) 與 [來源](SOURCES.json)。
