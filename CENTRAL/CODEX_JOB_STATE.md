# us-approved-universe-reduce-reentry-20261119｜核准名單減碼與回補

task_id: us-approved-universe-reduce-reentry-20261119
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 5c041a8538d1ef451901b1375b64015aa134729c
predecessor_task_id: us-native-routing62-quarterly-mixed-selection-20261119
predecessor_state_blob_sha: a070b83c4e463d71e877a3105f022d90999b8771
predecessor_task_blob_sha: f4b76f140a85f0be87afeecf3ad606e95e4f1e2a
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: 88625142a91d52326e97e774515cab4aa026f189
publication_guard_central_state_blob_sha: 7ba6fd854fef04d5fbc583855c46af4ab7429a9c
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
research_window: 2022-2025
holdout: 2026_HISTORICAL_RESEARCH_SEALED
research_budget_twd: 0

- **預計交付**：重現首輪基準，交核准名單下部分減碼與分段回補的費後連續組合比較、逐年績效、平均曝險、交易與現金核對，判定較低回撤是否足以抵銷錯過反彈與交易成本。
- **Roadmap 對應**：承接 CENTRAL/ROADMAP.md「2026-11-19 使用者核准名單與部位管理」與 RESEARCH_ROADMAP.md 的費後完整組合驗收。首輪逆波動配置較等權少約 7.4 個百分點回撤、年化少 1.61 個百分點，本單直接驗減碼與回補的收益／風險增量。

publication_status: NATIVE_ACCEPTED
status: COMPLETE_APPROVED_UNIVERSE_RESEARCH_WITH_LIMITATIONS
native_codex_started: true
native_host_status: FINAL_RESPONSE_PENDING
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT
writer: C_AIStock_11
writer_stopped: true
accepted_input_blob_sha: ab290701518a7e154e84c368cd14bfc1b46818c3
research_executed: true
ci: SUCCESS
input_path: RESULTS/us-approved-universe-reduce-reentry-20261119/INPUT.md
task_path: RESULTS/us-approved-universe-reduce-reentry-20261119/TASK.md
report_path: RESULTS/us-approved-universe-reduce-reentry-20261119/REPORT.md

## 接球

原 C_AIStock_11 待確認受理。前案已完成並釋放，原生回執與本案實際模型尚待確認。

## 原生受理

input_blob_sha: ab290701518a7e154e84c368cd14bfc1b46818c3
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1efe7-c56c-7c82-88fb-14038f8c3802
accepted_at_utc: 2026-11-18T18:26:34.028677+00:00
completion_sha: 8e6301145b6deea938dea44d3da03a738e3ec956

Codex Desktop 宿主讀回本回合 inProgress、前回合 01a1ef74-b3b4-76b2-b20b-b958b1cf1f38 completed。原回合 task_started 在 2026-11-18T18:25:06.450Z，turn_context 在 2026-11-18T18:25:06.492Z 觀測 gpt-6.2-sol／high。原 C11 單線執行；沒有子 Agent。發布資料與已停寫前案已核對。


## 歷史研究實算

已按實驗規則重現 14 組首輪結果，四格與事前總曝險對照實算 1,003 日。32,096 筆組合紀錄逐日核對買力、股數、現金與 USD NAV，兩次重現逐日檔一致。主費率減半即回年化 18.77%、最大回撤 −19.48%，較無濾網逆波動少 2.75 pp 年化、縮窄 3.27 pp 回撤。只列風控候選，兩種分段回補淘汰。本機 243 項測試通過。2026 未進研究，完整券商實帳績效 UNKNOWN。

## 最終驗收與 Writer 釋放

completion_source_sha: 8e6301145b6deea938dea44d3da03a738e3ec956
ci_run_id: 44370983314
ci_conclusion: success
local_tests: 243_PASS
baseline_scenarios_reproduced: 14
daily_account_rows_verified: 32096
cash_and_share_bridge: PASS
holdout_2026_opened: false
broker_real_account_performance: UNKNOWN
adoption_status: NOT_ESTABLISHED
completed_at_utc: 2026-11-18T18:34:17.757207+00:00

本單交付核准名單完整比較。兩成本下減半即回都改善相對全出即回的年化，皆低於無濾網逆波動。減半即回保留為風控研究候選，分段回補本輪淘汰。原 C11 同回合開算與完成讀回皆為 gpt-6.2-sol／high。實算、重現、來源 CI 已各自驗證。

本收尾提交後釋放本任務 Writer。原回合宿主最後回覆待完成。

[研究報告](../RESULTS/us-approved-universe-reduce-reentry-20261119/REPORT.md) · [CI 回執](../RESULTS/us-approved-universe-reduce-reentry-20261119/CI_RECEIPT.json) · [GitHub CI](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/44370983314)
