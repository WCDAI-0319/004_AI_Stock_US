# us-approved-core-etf-risk-parity-20261120｜核准名單配置與三個 ETF 的同風險驗收

task_id: us-approved-core-etf-risk-parity-20261120
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 37cba0c8d6dd3e75522e1ec3dac68c5512487726
predecessor_task_id: us-approved-long-history-core-comparison-20261120
predecessor_state_blob_sha: c3be2f0b1610adf861d010bdac695d772d0ce26f
predecessor_task_blob_sha: 60d11faf832753676ca12814abca166ccad14750
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: f6bb026f76aecc498d48d78814647151b6037f5b
publication_guard_central_state_blob_sha: 3d22691b75eadf8051fd90f21b95d2b305dc7c82
roadmap_reference_sha: 92bc00158eee8be0ca9833e11341fdac871f1d24
research_roadmap_reference_sha: 300ae092fd5e674a7e552540c5c341d885dc1b19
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

- **預計交付**：用同一連續美元帳戶、歷史可得風險資訊與兩種成本，交原配置、SPY／QQQ／SMH 及簡單 ETF 配置的原始與匹配風險績效；交 LLY 在場／排除壓力、實現風險差距及配置研究的保留或淘汰結論。
- **Roadmap 對應**：004 C2 核准名單部位管理及 v3.4 三基準雙路驗收。前案已交固定 ETF 各半的事前風險配對與排除 LLY 的原始績效，未交三個單獨 ETF 的同風險完整帳，以及同風險下的排除 LLY 交叉。本單直接補上兩項證據，用以判定配置是否有可保留的費後增量。

publication_status: NATIVE_ACCEPTED
status: RUNNING
native_codex_started: true
native_host_status: ACTIVE_ORIGINAL_THREAD
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT
writer: C_AIStock_11
writer_stopped: false
accepted_input_blob_sha: 5f465a2222fb9c4021295391f07d46612f36a991
research_executed: true
ci: LOCAL_VERIFIED_PENDING_SOURCE_CI
input_path: RESULTS/us-approved-core-etf-risk-parity-20261120/INPUT.md
task_path: RESULTS/us-approved-core-etf-risk-parity-20261120/TASK.md
report_path: RESULTS/us-approved-core-etf-risk-parity-20261120/REPORT.md

## 發布與接手

前案結案及 Writer 釋放已由遠端 main 核對。原 C11 的宿主即時狀態未取得，等原執行緒以同單回執受理。

## 原生受理

input_blob_sha: 5f465a2222fb9c4021295391f07d46612f36a991
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1f7aa-f471-76e2-8398-17abb30a9b9a
accepted_at_utc: 2026-11-20T06:37:04.902122+00:00
completion_sha: null

Codex Desktop 當前原回合 inProgress，上一回合 01a1f5ce-5399-77d3-b216-aa6a29106130 completed。宿主 2026-11-20T06:35:38.509Z 啟動，06:35:39.233Z 的 turn_context 讀回 gpt-6.2-sol／high。原宿主查詢阻塞已由同一原執行緒的本回合證據解除，原 C11 單線寫入。

## 歷史研究實算

三起算窗口、兩成本完整交 132 組帳，54 組原帳雜湊復用，78 組新帳。202,620 筆逐日 NAV、115,368 筆新增帳務列、23,800 筆新增模擬成交及 60,400 筆滾動觀察已驗。絕對報酬未通過。保留 LLY 的相關性加交易帶在全期、兩成本通過三個實現波動配對與報酬差；2024–2025 與排除 LLY 的 2022 重啟結果反轉，未達穩健核心採用門檻。配置比較收尾，保留簡單 ETF 與原有研究對照。2026 未讀。256 項本機測試通過，來源 CI 待驗。
