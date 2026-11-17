# us-historical-database-leadership-selection-longrun-20261117

task_id: us-historical-database-leadership-selection-longrun-20261117
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: f321aad8dc8bcbb7bc98c5a2379ae39aba7b1491
predecessor_task_id: us-quarterly-quality-first-longrun-20261117
predecessor_state_blob_sha: 0c9dbfbf01e587955e0ad551c91ac5b1f61c9f35
predecessor_task_blob_sha: 57f03a035bd4b5fe4cd27750ab47730cb673f0a1
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: d654b0fce5e00d351f120c4460946638b041e0c3
publication_guard_central_state_blob_sha: 0c9dbfbf01e587955e0ad551c91ac5b1f61c9f35
roadmap_reference_sha: 68248ec6349391b9cc7a161151b362b537d424aa
spec_reference_sha: 7060e494191f76ca6f55e71a640c37a8c5f35d91
dispatch_contract_sha: 0f5a25e964af86e2f826a850b86c4fa331501a2f
runtime_mapping_blob_sha: df56e7a803aab99cc4eb3154452b438bf6537434
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: gpt-6.1-sol
observed_main_effort: UNKNOWN
research_window: 2017-2025
holdout: 2026_SEALED
research_budget_twd: 0

- **預計交付**：實際可增量更新的歷史證券／價量權益／申報時鐘／主題資料庫與覆蓋漏斗，修復已證缺口後重算季度Top20→研究Top10；交2024–2025八季及最長可證歷史主線捕捉、同母體選股效果與SPY/QQQ/SMH比較。
- **Roadmap 對應**：004目前C2先選股、每自然季Top20→使用者最終Top10。前案財務映射105、季度可觀察89–94／價格母體約1800–2100，QQQ候選缺席、TSM/ASML財務UNKNOWN及礦業聚集是既有材料性阻塞。本單遵使用者最新database優先與歷史主線驗證要求，直接修資料並交重算選股與績效，非僅加覆蓋數或先調配置。

publication_status: NATIVE_ACCEPTED
status: RUNNING
native_codex_started: true
native_host_status: ACTIVE_ORIGINAL_THREAD
writer: C_AIStock_11
writer_stopped: false
input_blob_sha: d492d4ce2db47634c58aefe6678a8004e70c9447
accepted_input_blob_sha: d492d4ce2db47634c58aefe6678a8004e70c9447
completion_sha: null
research_executed: true
ci: LOCAL_VERIFIED_PENDING_SOURCE_CI
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT


## 接手與真實狀態
原C_AIStock_11沿原thread核宿主／本機在途與最新main，受理前固定INPUT blob；長計算前先保存並推送RUNNING、接受時間與實際配置證據。前案TASK／STATE已完成且writer_stopped:true；本發布尚無原生受理或研究執行證據。本環境無原thread喚起工具，不另開重複Writer。長線包依固定INPUT階段連續推進，完整成果／驗收／停止後才結案。
input_path: RESULTS/us-historical-database-leadership-selection-longrun-20261117/INPUT.md
task_path: RESULTS/us-historical-database-leadership-selection-longrun-20261117/TASK.md
report_path: RESULTS/us-historical-database-leadership-selection-longrun-20261117/REPORT.md


## 原生受理

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1e8a1-a74a-7b92-97b5-a01844f18a57
accepted_at_utc: 2026-11-17T08:34:16.668623+00:00
前turn 01a1e55f-2644-7cd3-834d-74bf806c17c0 completed已由宿主核對，原C11單線接續。requested SOL_HIGH；當前模型依宿主訊息gpt-6.1-sol，effort UNKNOWN。


## D1–D4整包已算待source CI

保存實際SQLite與更新入口，13季擴充母體、八季160列Top20／75列研究Top10、36季覆蓋分層、9方法及2×2／品質／分類／成本配對。700筆完整效益獨立重算，28筆UNKNOWN保留；1,365筆財報查詢與凍結原解析器一致，來源231版本hash核對。230測試及governance PASS；尚未把本機測試冒稱source CI。主方法對三基準各3/8，NOT_ESTABLISHED；原價／完整權益不足僅交可核代理，不宣稱完整帳CAGR。原Writer繼續source提交／CI／讀回收尾，不另發布新工單。
