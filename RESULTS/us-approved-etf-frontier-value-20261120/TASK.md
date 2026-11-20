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
status: COMPLETE_ETF_FRONTIER_RESEARCH_WITH_LIMITATIONS
native_codex_started: true
native_host_status: FINAL_RESPONSE_PENDING
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT
writer: C_AIStock_11
writer_stopped: true
accepted_input_blob_sha: b82c1e245da1f043f44bd4523e796414ad8c4afe
input_blob_sha: b82c1e245da1f043f44bd4523e796414ad8c4afe
research_executed: true
ci: SUCCESS
input_path: RESULTS/us-approved-etf-frontier-value-20261120/INPUT.md
task_path: RESULTS/us-approved-etf-frontier-value-20261120/TASK.md
report_path: RESULTS/us-approved-etf-frontier-value-20261120/REPORT.md

## 發布與接手

Roadmap Alignment PASS。前案[結案紀錄](../us-approved-sector-benchmark-position-longrun-20261120/TASK.md)及原執行緒均已結束。由原 C_AIStock_11 核對固定 INPUT、STATE 與本 TASK 後受理。

## 驗收與研究

只使用美股、美元帳務及核准投資名單。重用 [固定名單長帳](../us-approved-long-history-core-comparison-20261120/REPORT.md) 與 [最近的核心配重比較](../us-approved-sector-benchmark-position-longrun-20261120/REPORT.md)。沿用原 USD 100,000、整股、配息和已審公司行動、交割及可用現金、單邊 25／50 bps 佣金另加原 10 bps 滑價與規費、相同現金利息假設。SPY 僅作基準，SPCX 依核准發行人可用歷史；加入可投資標的須由使用者另行決定。

核心問題是用兩檔 ETF 和現金是否就能以一樣的風險得到一樣的報酬。用 2017–2021 的資訊預先固定少量 QQQ／SMH 相對比例、可交易的 ETF／現金比例或既有同風險方法、相同的再平衡時鐘。以 QQQ／SMH 各半全投入、簡單 ETF 配現金、舊逆波動加 3 個百分點交易帶、舊共變異加帶做同帳比較；原固定核准個股疊加帳及月等權作參照。復用完全相同的舊逐日帳，僅補缺少的可交易比較；不能以事後全期回撤或波動反推持倉。把「減少市場曝險」與「從核准個股分散風險」拆開，報最大回撤發生時間、恢復日數、曝險、閒置現金、成本及相對 ETF 的淨差。沿先前已得的排除 LLY 結果檢查集中；可用預定的同風險 ETF 組改配相同資金量辨識其增量。列凍結名單的事後選擇限制。

裁定基於兩種成本的 2017–2025 長帳、2022–2025 承接與 2022 重啟、已見分段及 v3.4 的 SPY／QQQ／SMH 原始與同風險三基準。以原同風險允差與預先寫明的實質差檢驗，列實際風險誤差；若風險無重疊，給可比較範圍。簡單組合可複製時，交最簡美股研究基準並建議停止該複雜分支；只有複雜策略在匹配風險、提高成本及分期後仍有優勢，才列保留原因。交美元費後 CAGR、最大回撤、終值、必要時波動與尾部，以及一個下一步。

研究期 2017–2025，2026 封存，僅用已有或免費合法資料。原執行緒單一 Writer 依同工單處理可回復錯誤、可行替代與負結果至上述檢查點。寫入限本 repo 本單研究程式、必要測試、研究產物與依原程序的狀態。禁止正式帳戶、排程、下單、付費或自動升階。交來源 SHA、實際測試、對應 CI、原生受理／實際模型／停止回執。

## 原生受理

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1f92d-6a76-7eb1-b201-dfad4c0adab1
accepted_at_utc: 2026-11-20T13:39:10.573701+00:00
completion_sha: c647a4997f622369ed320a74b4aab3b1db8b089f

原 C11 本回合於 2026-11-20T13:37:45.612Z 啟動，13:37:46.017Z 讀回 gpt-6.2-sol／high。原執行緒前回合已完成且 Writer 已停，本單沿同一 Writer 接手。

## 研究與本機驗收

112 組帳，76 復用、36 新帳。已核 182,840 筆 NAV、58,770 筆帳務與 6,293 筆模擬成交。簡單 ETF 現金只能複製部分回撤改善。保留 LLY 的兩組交易帶在六個同預算窗口均勝本批可比簡單配置，排除 LLY 及 2024–2025 的比較不足以支持採納。264 項既有加 3 項新測試，共 267 項本機測試通過。2026 未讀。

## 最終驗收

completion_source_sha: c647a4997f622369ed320a74b4aab3b1db8b089f
ci_run_id: 44747018839
ci_conclusion: success
local_tests: 267_PASS
comparison_accounts_verified: 112
reused_accounts_verified: 76
new_accounts_reconciled: 36
daily_nav_rows_verified: 182840
new_ledger_rows_verified: 58770
new_simulated_fills_verified: 6293
absolute_return_gate: NOT_MET
same_risk_robust_adoption: NOT_MET
holdout_2026_opened: false
broker_real_performance: UNKNOWN
adoption_status: NOT_ESTABLISHED
completed_at_utc: 2026-11-20T13:45:36.694835+00:00

各半現金只能重現部分回撤差。含 LLY 兩交易帶在三窗雙成本的同波動預算比較領先四個簡單對照，排除 LLY 後效益不穩，2024–2025 仍落後同風險 SMH。保留兩交易帶作條件研究，ETF 各半維持研究基準。下一步建議單次 LLY 濃度敏感度。本次結案釋放原 C11 Writer，宿主最後回覆待完成。 [GitHub CI](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/44747018839)
