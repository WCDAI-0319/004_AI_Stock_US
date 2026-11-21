# us-lly-cap-equity-exposure-cash-20261121

固定美股配置下的降曝險、回補與現金

task_id: us-lly-cap-equity-exposure-cash-20261121
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 23e7f76cbd8f2f0642c62fdb3e8f52ff6be08dd7
predecessor_task_id: us-approved-lly-cap-allocation-20261121
predecessor_state_blob_sha: 296311eb8824dc63328d63849b2c3e5d89fb11e7
predecessor_task_blob_sha: 1f35671d5b3ec29c9d99d77e596d75ca885644d0
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: dfb0bb5a0be9e6278d16876bfe5a38a31960e4a1
publication_guard_central_state_blob_sha: 296311eb8824dc63328d63849b2c3e5d89fb11e7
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

- **預計交付**：固定限幅月等權與 QQQ/SMH/現金對照，完成同曝險預算、同成本的降曝險與回補連續帳，量化費後回撤改善及 CAGR 代價，裁定保留固定或採取擇時。
- **Roadmap 對應**：004 C2 核准名單內部位管理及 v3.4 SPY／QQQ／SMH 雙路。前案在 LLY 10% 共同目標上限下，同風險月等權優於兩種動態調權；已知 75% 五收盤回補方案在舊逆波動帳改善回撤但報酬折損，本單直接驗該規則在簡單配置的淨增量。

publication_status: NATIVE_ACCEPTED
status: COMPLETE_EQUITY_EXPOSURE_RESEARCH_WITH_LIMITATIONS
native_codex_started: true
native_host_status: FINAL_RESPONSE_PENDING
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT
writer: C_AIStock_11
writer_stopped: true
accepted_input_blob_sha: 4751597ea9f2835046c6d5aef8bdd8efd186cb07
input_blob_sha: 4751597ea9f2835046c6d5aef8bdd8efd186cb07
research_executed: true
ci: SUCCESS
input_path: RESULTS/us-lly-cap-equity-exposure-cash-20261121/INPUT.md
task_path: RESULTS/us-lly-cap-equity-exposure-cash-20261121/TASK.md
report_path: RESULTS/us-lly-cap-equity-exposure-cash-20261121/REPORT.md

## 發布與接手

Roadmap Alignment PASS。原 [結案工單](../us-approved-lly-cap-allocation-20261121/TASK.md) 已停止，已核對原生結束回執。原 C_AIStock_11 核對固定 INPUT／STATE／TASK 後受理。

## 驗收與研究

復用 004 最新限幅月等權與前案 ETF／現金對照，固定使用者核准名單、可交易日期及來源；LLY 的 10% 是月首目標上限，實際權重漂移與未成交另列。同一組合內固定相對權重，只動整體股票預算與現金。第一組使用 10% 限幅月等權，第二組使用前案可重驗的 QQQ／SMH 與現金固定權重（先沿可比的 ETF 組合定義，留 SPY／QQQ／SMH 原三基準）。本次不新增個股、不繼續掃逆波動或相關性配重。

直接驗前案已測「前收 SPY 200 日均線風控觸發時降到原股票目標的 75%，連續五個合格收盤後回補」在這兩個固定組合是否有用。核前案真實減碼、回補及交易時間規則，2017–21 固定同平均股票曝險的靜態比例，保留原無額外風控基準，列後段實際曝險匹配誤差；另外依既有 1 pp 實現波動容差作同風險比較，量出市場擇時本身的效果。報告危機少跌與反彈少賺、回補延遲、換手成本，並以保守淨息及零息驗現金的影響。先量出動態臂相對靜態擁有的可辨識淨增量，再決定是否需要在同單驗一項有明確資料支持的替代；無穩定增量可完成負結果並保留簡單固定配置作研究候選。

沿既有 10 萬美元、2017–2025 長帳、2022–2025 承接及空倉重啟、既有子段，兩種單邊佣金 25／50 bps 並保留前案滑價規費、現金與交割時鐘。交費後年化、終值、回撤、波動、持股與現金比例、換手、最深回撤與回復，以及是否到達原 v3.4 絕對／同風險三基準條件。若只有持股較少帶來回撤改善，量化相同平均曝險的簡單方式所能達成的效果和差距；若動態具有跨窗、跨成本增量，交其費後收益與回撤權衡。

沿原指定執行緒、原 Writer 和本單固定 INPUT 執行。依既有開發紀錄及 roadmap 自主解決可回復錯誤；第一組沒有勝出可沿本單明列替代路徑繼續，做到有明確候選，或交足以決定下一步的量化負結果。2017–2025 歷史研究，2026 封存。僅使用已有及合法免費資料。權限限本案研究、必要測試、成果與原單狀態，正式策略、正式帳本、排程、券商、交易與付費均不屬本案。交來源／結果 SHA、適用 CI、實際原生受理、模型配置及停止回執。

## 原生受理

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1fe87-51b9-73d0-948b-ec20c48403bf
accepted_at_utc: 2026-11-21T14:36:08.826003+00:00
completion_sha: c1c09e050d50cca3ee14dd7b1c90917a4407a163

原 C11 本回合於 2026-11-21T14:34:03.599Z 開始，14:34:04.067Z 讀回 gpt-6.2-sol／high。前案原生回合已完成且 Writer 已釋放，原執行緒受理本單。

## 研究與本機驗收

96 組已核帳，40 復用、56 新。核 161,756 筆 NAV、96,456 筆新帳務、19,813 筆模擬成交。套用降曝險後主成本同預算等權年化 18.15%／MDD −19.41%，原固定 18.83%／−22.82%；ETF 對照亦出現回撤改善及年化折損。同平均曝險診斷未證穩健增量，保留固定組合。273 項本機測試通過，2026 未讀。

## 最終驗收

completion_source_sha: c1c09e050d50cca3ee14dd7b1c90917a4407a163
ci_run_id: 44915258650
ci_conclusion: success
local_tests: 273_PASS
comparison_accounts_verified: 96
reused_accounts_verified: 40
new_accounts_reconciled: 56
daily_nav_rows_verified: 161756
new_ledger_rows_verified: 96456
new_simulated_fills_verified: 19813
absolute_return_gate: NOT_MET
same_risk_robust_adoption: NOT_MET
holdout_2026_opened: false
broker_real_performance: UNKNOWN
adoption_status: NOT_ESTABLISHED
completed_at_utc: 2026-11-21T14:42:32.107427+00:00

75% 加五收盤回補歷史上少跌也少賺。補實際曝險靜態對照後，ETF 的可比費後年化差為負，等權的可比後段增量未達門檻。兩個固定配置繼續作研究對照，暫停這條擇時主線。本次結案釋放原 C11 Writer，宿主最後回覆待完成。 [GitHub CI](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/44915258650)
