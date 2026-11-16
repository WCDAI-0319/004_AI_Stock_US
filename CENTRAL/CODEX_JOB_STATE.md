# us-halfyear-expanded-candidate-menu-20261114

task_id: us-halfyear-expanded-candidate-menu-20261114
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 5ede18f2cc62e39cb3b5cbd27dd37acfb39267eb
predecessor_task_id: us-four-halfyear-ranking-extract-20261113
predecessor_state_blob_sha: f3440c66782e0bd9a433115b1105747f2d2b2062
predecessor_task_blob_sha: 8e8d6466d68d2d9b2ef6fc5869f7e2c1d48c4fdc
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: f6e4cc316bb72bb4d03bcc27bfb7c6ca1ed568cc
publication_guard_central_state_blob_sha: f3440c66782e0bd9a433115b1105747f2d2b2062
roadmap_reference_sha: c79f3b0dc13972eb887864055d8631314e15c11a
spec_reference_sha: 3d6a5991262e8cf603540be1c6642b8ba0920956
dispatch_contract_sha: 0f5a25e964af86e2f826a850b86c4fa331501a2f
runtime_mapping_blob_sha: df56e7a803aab99cc4eb3154452b438bf6537434
work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: gpt-6.1-terra
observed_main_effort: high
research_window: 2017-2025
holdout: 2026_SEALED
research_budget_twd: 0

- **預計交付**：交2024–2025四期跨產業股票／股票型ETF擴充Top20及研究端建議Top10，供使用者決定半年固定候選重心。
- **Roadmap 對應**：現行Roadmap 2026-11-13「使用者選擇半年重心」交付；前案REPORT已確認17ETF／約105三產業股覆蓋不足，本單直接交擴充可選名單，非只作資料盤點。

publication_status: NATIVE_ACCEPTED
status: SELECTION_DESIGN_DELIVERED_EXPERIMENT_NOT_RUN
native_codex_started: true
native_host_status: ACTIVE_ORIGINAL_THREAD
writer: C_AIStock_11
writer_stopped: false
input_blob_sha: e786a5342cc67e0bccd7f091b22e7e69de20c0c7
accepted_input_blob_sha: e786a5342cc67e0bccd7f091b22e7e69de20c0c7
completion_sha: 619b85559ad1d83a8db76383d02c561c0b404a24
research_executed: true
ci: NOT_RUN_DOCUMENTATION_ONLY
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT

## 接球
前案已完成並停止；待原C_AIStock_11核宿主在途、固定INPUT後真受理。工單發布不代表原生啟動。

## 原生受理

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1d905-5a9d-7283-88a3-6060d44be4ad
native_receipt_item_id: 01a1d905-5d26-7b52-9c99-83e9507c3617
accepted_at_utc: 2026-11-14T07:46:09.824Z

實際 terra/high，與請求 SOL_HIGH 分列；原 C11 單線。

## 交付與驗收

160筆候選、40筆研究建議；逐列重算、209測試及治理檢查通過。研究提交 236788eb693a474896952b518f36737e88e5127b 的 GitHub Actions run 43573901568 成功。歷史主檔與價量代理、基本面未驗；未回測、未代選、2026封存。宿主停止狀態由宿主另行確認。

2026-11-15 原 C11 同線交付協調審查修正版：160筆原榜、39筆修正建議、17筆變動；32筆極端樣本標待核。212測試、原榜重算與修正版一致性檢查通過。修正研究 SHA 753621505e2870aeda6eefc3eff05dd73b8bc9c9，GitHub Actions 43616570530 成功；原價、調整因子及歷史ETF持股未完全驗證。原生宿主目前仍在執行中，不推測停止狀態。


## 材料性批次驗收

request_id: next-menu-materiality-20261115
batch_outcome: DELIVERED_WITH_UNRESOLVED_RAW_EVIDENCE
source_sha: 0c7f11b4dbc2d289c4375aeec66ec649d4f8f614
ci_run_id: 43682802309
ci_conclusion: success
local_tests: 214_PASS

51列矩陣、39筆有條件建議、8筆名單變動；214測試及來源／輸出SHA檢查通過。原始11份SEC檔下載403，原件SHA為null；另保存網頁查閱摘要SHA，兩者不等同。原始起訖行情、完整公司行動調整因子與截止日完整ETF穿透仍未充分核實。2026封存，未新回測或代填選擇。本輪研究計算已結束；宿主當前turn在途，不能宣稱已觀測原生停止。


## 選股方向設計交付 2026-11-16

selection_request_id: selection-focus-20261116
selection_disposition: DESIGN_DELIVERED_NEW_EXPERIMENT_NOT_RUN
selection_source_sha: 619b85559ad1d83a8db76383d02c561c0b404a24
selection_checks: 8_COVERAGE_ROWS_AND_LOCAL_LINKS_AND_SHA_PASS
selection_ci: NOT_RUN_DOCUMENTATION_ONLY

原C11同thread接續；宿主觀測前turn 01a1ddbc-8fe3-7e31-8b34-ea6fee0b654b completed，本turn 01a1e27c-d8df-7681-9f30-165c665d4429 inProgress。原INPUT接受blob不變。交SELECTION_DESIGN.md、SELECTION_COVERAGE.csv及來源hash；本批僅復用已存研究與程式，沒有新增排序、標籤或回測計算。新方法／固定持有實驗超出原菜單INPUT，須由既有流程正式發布新工單後受理；設計檔不取代INPUT，不以空白CI當研究通過。原宿主停止仍須原生完成事件。
