# us-approved-long-history-core-comparison-20261120｜固定八檔的長期驗證與 ETF 對照

task_id: us-approved-long-history-core-comparison-20261120
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: c4be0e44aa5ffa42b86e83e808b7bfeada91cdc7
predecessor_task_id: us-approved-universe-weight-risk-frontier-20261119
predecessor_state_blob_sha: 36edbf01b66fce82ed5203be92998ccfca08d896
predecessor_task_blob_sha: 181eed22150d6f9d122d4cc42c844a8d818705dd
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: 36bf2c0b13e801bf08af2c14bea0f572d6fd313c
publication_guard_central_state_blob_sha: fba8e5e4a497a9850902fdc0f4fbd0e5ebe0b736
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

- **預計交付**：以可追溯的核准股票歷史與同一美元帳戶，交固定配置和簡單 ETF 在較早年份、既查年份及完整連續期的比較，並用事前可執行的同風險對照及逐檔歸因判定配置的淨價值。
- **Roadmap 對應**：承接 C2 核准名單部位管理及 v3.4 費後／同風險比較。前案相關性配置和逆波動在兩半期間結果反轉，同波動對照使用全期實現波動；本單用原參數、較早歷史與盤前可知的風險對照直接驗證。

publication_status: NATIVE_ACCEPTED
status: COMPLETE_LONG_HISTORY_CORE_COMPARISON_WITH_LIMITATIONS
native_codex_started: true
native_host_status: FINAL_RESPONSE_PENDING
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT
writer: C_AIStock_11
writer_stopped: true
accepted_input_blob_sha: f6bb026f76aecc498d48d78814647151b6037f5b
research_executed: true
ci: SUCCESS
input_path: RESULTS/us-approved-long-history-core-comparison-20261120/INPUT.md
task_path: RESULTS/us-approved-long-history-core-comparison-20261120/TASK.md
report_path: RESULTS/us-approved-long-history-core-comparison-20261120/REPORT.md

## 接手

已發布，等待原指派執行緒的實際受理回執。

## 原生受理

input_blob_sha: f6bb026f76aecc498d48d78814647151b6037f5b
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1f5ce-5399-77d3-b216-aa6a29106130
accepted_at_utc: 2026-11-19T21:56:09.457773+00:00
completion_sha: 4768773bd056fe76206e9852bc232cba8d4ccb1c

Codex Desktop 讀回本回合 inProgress、前回合 01a1f3b7-4666-7bf1-afcf-0c37a83c6630 completed。宿主 task_started 2026-11-19T21:55:02.205Z，turn_context 2026-11-19T21:55:02.492Z 觀測 gpt-6.2-sol／high。固定發布與前案停止寫入證據已核，原 C11 單線寫入。

## 歷史研究實算

2017 年長帳、2020-09-01 七檔共同帳、2022 重啟帳兩成本共 78 帳，128,454 筆日帳與 21,426 筆模擬成交已核對。14 個重啟帳逐日精確重現前案，另回歸確認原工單全部 24 組及日帳雜湊未變。兩成本的逐年、事前配對、共同事件及逐檔排除完成。主成本逆波動加帶年化 26.02%、回撤 −27.14%，ETF 各半 25.60%／−40.23%；三個候選排除 LLY 後的年化均低於 ETF 各半。保留原逆波動研究對照、原參數與候選用途。六份美元 NAV 匯率鍵匯出，跨幣 FX 及券商實績 UNKNOWN。254 項本機測試與 GitHub 來源 CI 通過。2026 未讀行情。

## 最終驗收與 Writer 釋放

completion_source_sha: 4768773bd056fe76206e9852bc232cba8d4ccb1c
ci_run_id: 44625926577
ci_conclusion: success
local_tests: 254_PASS
historical_accounts_verified: 78
daily_account_rows_verified: 128454
simulated_fills_verified: 21426
legacy_daily_restart_parity: EXACT_14
predecessor_shared_engine_regression: EXACT_24
holdout_2026_opened: false
fx_conversion_status: UNKNOWN
broker_real_performance: UNKNOWN
adoption_status: NOT_ESTABLISHED
completed_at_utc: 2026-11-19T22:10:49.306772+00:00

原 C11 同回合以 gpt-6.2-sol／high 完成。公告、早期行情與上市、同美元費後長帳、事前估計波動配對、固定 ETF 各半與雙成本排除壓力已核。固定交易帶及相關性各保留研究用途，原逆波動維持對照。美元逐日檔及匯率鍵備妥；保留跨幣與資料權益限制。

本收尾提交後釋放本任務 Writer。原回合宿主最後回覆待完成。

[研究報告](../RESULTS/us-approved-long-history-core-comparison-20261120/REPORT.md) · [CI 回執](../RESULTS/us-approved-long-history-core-comparison-20261120/CI_RECEIPT.json) · [GitHub CI](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/44625926577)
