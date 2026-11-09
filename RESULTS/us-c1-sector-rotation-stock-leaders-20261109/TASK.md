# us-c1-sector-rotation-stock-leaders-20261109

task_id: us-c1-sector-rotation-stock-leaders-20261109
repo: WCDAI-0319/004_AI_Stock_US
branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
publication_status: PUBLISHED_NOT_ADMITTED
native_codex_started: false
native_routing_status: BLOCKED_NATIVE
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
status: PUBLISHED_NOT_ADMITTED
writer_stopped: true
reuse_decision: BLOCKED_NATIVE_C11_HOST_NOT_VERIFIED

- **預計交付**：同帳本 SMH／SOXX 權重與 G 配對、固定類股／跨類股輪動 × ETF／強勢個股主矩陣與留現金對照。交逐年與全期績效、實際個股成交、風險與曝險歸因、資料限制、保留／淘汰及可重現證據。
- **Roadmap 對應**：v3.0 C1 同帳戶候選實證。直接回答舊防禦避跌卻錯過反彈的結果能否靠移轉類股改善，以及個股選擇能否在同類股預算上提供增量。

## 發布與接手

Roadmap alignment PASS。既有 G 下行波動結果保留 17.73%／−30.11% 對同籃長抱 19.29%／−30.88%，本單直接比較是否能移轉類股風險並保留複利。前案 GitHub STATE／TASK 結案、Writer 已停止，研究 SHA 對應 CI 42588635647 success；原 C11 即時宿主無法核對，Codex Cloud 查詢回 401，本地 app-server 未回傳該執行緒狀態。優先重用原 C11，不另建執行者。沿原 L3／SOL_HIGH 請求配置，實際 runtime 與受理時間等候宿主回執。共用訊號、面板和帳本由單一 Writer 計算。

## 讀寫範圍與驗收

1. 只讀 004 既有研究、共同美股帳務、合法歷史資料與前案來源。確認 HEAD、INPUT blob、DESIGN、TASK／STATE 身分，記真實受理。
2. 可寫本任務目錄、直接必要的 004 研究程式與測試、來源 manifest 及依流程維護本任務 STATE／STATUS。INPUT 固定。原始資料、持倉與大宗帳本留本機，其他 Repo 不在本單範圍。
3. 依 [DESIGN](DESIGN.md) 固定候選和門檻後，以同成本交配置組和類股×個股組的實測。個股資料若不足，完成 ETF 獨立配對，個股結論清楚標示可比較期間與缺口。交實際個股成交、策略歸因、來源、核帳、可重現命令、測試與 CI／成果 SHA。終態同步登記，Writer 停止。
