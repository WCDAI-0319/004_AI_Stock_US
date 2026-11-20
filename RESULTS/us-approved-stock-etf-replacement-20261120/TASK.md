# us-approved-stock-etf-replacement-20261120

核准個股部位逐檔換回 ETF 的比較

task_id: us-approved-stock-etf-replacement-20261120
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: e6edc508754e47ac99e375c204eddb466452c6c2
predecessor_task_id: us-approved-etf-core-stock-sleeve-20261120
predecessor_state_blob_sha: dd989908908ec9f9c42b4522a6e9fafae7002188
predecessor_task_blob_sha: df76b2f9ae084a5b7d3518973601b40b252bbeec
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: ee5ef8c269ba8a7896e88ee2323e8cf0c7c5daaa
publication_guard_central_state_blob_sha: c8c3cf850fab5f8d5a50c319039570f39bf180bf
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

- **預計交付**：交既有固定小額個股帳及逐檔換回 QQQ／SMH 的連續費後帳、匹配誤差、跨窗口與雙成本結果，按檔提出保留、可替代或證據不足的建議。
- **Roadmap 對應**：004 C2 核准名單的部位管理以及 v3.4 三基準雙路。前單固定個股年化改善 0.89 個百分點，63 日進出未改善；本單直接判斷個股在相近核心曝險下有無獨立貢獻。

publication_status: NATIVE_ACCEPTED
status: COMPLETE_STOCK_ETF_REPLACEMENT_WITH_LIMITATIONS
native_codex_started: true
native_host_status: FINAL_RESPONSE_PENDING
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT
writer: C_AIStock_11
writer_stopped: true
accepted_input_blob_sha: c63ab29f8108e9b89f1f0a23cddb89006b42074a
input_blob_sha: c63ab29f8108e9b89f1f0a23cddb89006b42074a
research_executed: true
ci: SUCCESS
input_path: RESULTS/us-approved-stock-etf-replacement-20261120/INPUT.md
task_path: RESULTS/us-approved-stock-etf-replacement-20261120/TASK.md
report_path: RESULTS/us-approved-stock-etf-replacement-20261120/REPORT.md

## 發布與接手

依 2026-11-20 使用者授權派原 C_AIStock_11 至明確 checkpoint。Roadmap Alignment PASS，前案範圍與終態見[原工單](../us-approved-etf-core-stock-sleeve-20261120/TASK.md)。先核本單固定 INPUT、STATE、TASK 和原執行緒受理回執，按 repo 程序接手。

## 驗收與研究

以之前逐日核帳的 QQQ／SMH 核心與固定個股（合資格檔每檔 3%、合計月初目標上限 15%）為起點。對 LLY、ETN、VRT、BNTX、AMGN 各只替換一檔，其餘個股和核心規則固定；SPCX 沒有該發行人合格歷史的區間維持不可測。各替換帳依該股的當時上市／暖機資格生效。預先凍結一個簡單的替代權重估計，在每次月首僅以前一個美股收盤前已完成的歷史資料，選可投資的 QQQ／SMH 長倉組合，替換相同名目個股部位。用固定 ETF 各半替換作對照，前案若同帳同窗可復用。風險配對同時看共同市場與半導體曝險，無槓桿／放空，不以事後最優權重解釋增量；超出可配範圍要給誤差並保留不可辨識。區分「整體組合少了該檔後的差」與單股帳上損益；逐檔差不能直接相加。

同一美元本金與資金時鐘、單邊 25／50 bps 另加 10 bps 滑價及規費、盤前買力／交割及整股。2017–2025 長帳、前案歷史共同窗口、2022 重啟與分期逐一比；同起點的完整帳、CAGR、MDD、回復日數、集中度、換手、費用與實現曝險差，按不同成本和期間檢查是否翻轉。復用 ETF 原始／同風險三基準，不混兩種口徑。不可由事後單一明星倒推正式增減股；交各股研究分類與整體配置建議。可寫工單內研究證據、必要程式、測試與既有研究狀態入口。

本單只用合法免費的 2017–2025 歷史研究資料，2026 封存。原 C_AIStock_11 為唯一 Writer。在同單處理可復原錯誤、負結果與所有獨立可行項目，做到本案明確的研究 checkpoint，在報告交原因、與目標差距和單一下一步建議。正式策略、帳戶、排程、股票名單與交易授權保持原設定。依原程序記錄受理、實際模型、成果提交、對應 CI 及停止事件。

## 原生受理檢查

admission_check_turn_id: 01a1f836-55d1-7b82-9a6f-846f041c25c1
admission_check_observed_at_utc: 2026-11-20T09:07:53.299Z
admission_check_observed_model: gpt-6.2-sol
admission_check_observed_effort: xhigh
admission_check_result: BLOCKED_NATIVE_CONFIG_MISMATCH

原 C_AIStock_11 的原生回合已核對。宿主實測模型相符，effort 為 xhigh，與本工單固定 INPUT 所要求的 high 不一致。此回合停在受理前檢查。固定 INPUT 與前案停止狀態已核對，前案本機 18 個帳務、淨值與滾動產物的 SHA256 皆相符。同一原執行緒有符合固定配置的新回合後可接續本工單。

## 原生受理

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1f8a3-7687-76a2-87ca-652ba81da0b7
accepted_at_utc: 2026-11-20T11:08:14.399315+00:00
completion_sha: 55d26e103d0da3334528e9533f93c9d6ea7d62ff

原 Desktop 執行緒本回合開始 2026-11-20T11:07:04.750Z，同回合配置讀回 gpt-6.2-sol／high，符合鎖定配置。沿正式已發布工單由原 C11 接手。

## 研究與本機驗收

180 組帳完成，72 組復用、108 組新帳。276,300 筆 NAV、165,780 筆帳務與 42,444 筆模擬成交。LLY 的費後差均支持留股，108 個合資格長帳月全部超配對容差。其他四檔分期或窗口反轉，SPCX 無合格歷史。絕對及同風險三基準均未通過。2026 行情未讀。261 項本機測試通過。

## 最終驗收

completion_source_sha: 55d26e103d0da3334528e9533f93c9d6ea7d62ff
ci_run_id: 44725812726
ci_conclusion: success
local_tests: 261_PASS
comparison_accounts_verified: 180
reused_accounts_verified: 72
new_accounts_reconciled: 108
daily_nav_rows_verified: 276300
new_ledger_rows_verified: 165780
new_simulated_fills_verified: 42444
absolute_return_gate: NOT_MET
matched_three_benchmark_gate: NOT_MET
holdout_2026_opened: false
broker_real_performance: UNKNOWN
adoption_status: NOT_ESTABLISHED
completed_at_utc: 2026-11-20T11:14:04.771871+00:00

五檔替代均證據不足。LLY 的留股差方向一致，0/108 合資格月達標。VRT、ETN、BNTX、AMGN 結果跨分期或配置口徑反轉。維持 ETF 基準與固定個股研究對照。下一步僅提議檢驗合法產業 ETF 能否改善 LLY 曝險匹配。

原 C11 釋放本工單 Writer。宿主最後回覆待完成。[GitHub CI](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/44725812726)
