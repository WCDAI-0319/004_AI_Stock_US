# us-fixed-equity-budget-frontier-20261122

004｜固定股票預算與現金的風險報酬比較

task_id: us-fixed-equity-budget-frontier-20261122
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: c8fc207865c50f245557e87a0db342a517dcb329
predecessor_task_id: us-lly-cap-equity-exposure-cash-20261121
predecessor_state_blob_sha: 10df70baaef6dd5eab3aaffba7fe14d5d70a1f66
predecessor_task_blob_sha: 24adbf3ada05b3eb8766de4f28fcebdac7f1ec88
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: 4751597ea9f2835046c6d5aef8bdd8efd186cb07
publication_guard_central_state_blob_sha: 10df70baaef6dd5eab3aaffba7fe14d5d70a1f66
roadmap_reference_sha: 92bc00158eee8be0ca9833e11341fdac871f1d24
detailed_roadmap_reference_sha: 300ae092fd5e674a7e552540c5c341d885dc1b19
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

- **預計交付**：用 2017–2021 事前固定總股票預算，以 25／50 bps 完成 2017–2025 及 2022–2025 連續美元帳。交限幅等權與 QQQ／SMH 配現金，在相近風險相對 SPY／QQQ／SMH 能多賺多少、哪些年度仍落後及配置主線去留。
- **Roadmap 對應**：004 C2 核准名單內部位配置及 v3.4 絕對報酬／同風險雙路。前案限幅等權在共同預算下年化 18.83%，固定 ETF／現金為 15.21%，但未過三基準；動態曝險也未證穩健增量。本單直接驗事前固定股票額度下剩餘的風險報酬空間。

publication_status: NATIVE_ACCEPTED
status: COMPLETE_FIXED_EQUITY_BUDGET_WITH_LIMITATIONS
native_codex_started: true
native_host_status: FINAL_RESPONSE_PENDING
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT
writer: C_AIStock_11
writer_stopped: true
accepted_input_blob_sha: 5087f629b1793da8aa867261e543e63a8bc7b0d1
input_blob_sha: 5087f629b1793da8aa867261e543e63a8bc7b0d1
research_executed: true
ci: SUCCESS
input_path: RESULTS/us-fixed-equity-budget-frontier-20261122/INPUT.md
task_path: RESULTS/us-fixed-equity-budget-frontier-20261122/TASK.md
report_path: RESULTS/us-fixed-equity-budget-frontier-20261122/REPORT.md

## 發布與接手

Roadmap Alignment PASS。前案已證明既有擇時的風險報酬取捨與同曝險比較限制。本單在原 C2 比較跨期可重驗的固定總股票預算，直接核現行雙路。 [原工單](../us-lly-cap-equity-exposure-cash-20261121/TASK.md) 記錄 Writer 停止，已核同一原生回合完成事件及[來源 CI](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/44915258650)。

## 研究範圍與驗收

1. **只改前案兩配置的總股票預算。** 復用 [LLY 限幅月等權](../us-approved-lly-cap-allocation-20261121/REPORT.md)、與 [前案 QQQ／SMH 30／70、75.93% 股票目標及現金](../us-lly-cap-equity-exposure-cash-20261121/REPORT.md)。同一組合的相對權重及 LLY 月首 10% 基礎上限沿舊設定，未可交易部位依原盤前規則處理。先用相同 75.93% 總股票額度做直接對照，優先復用同指紋原帳。保留完整原始配置、三個 ETF 各自長抱及原共同預算結果。使用者核准名單、上市身份、暖機資格及 SPCX 歷史缺口按既有來源；不改名單、調權或增添擇時。

2. **用同一事前風險標準配對三個美股 ETF 基準。** 只看 2017–2021 確定每一配置的固定總股票額度，不以已見後段或最高收益選額度。沿用既有風險預算與實現波動容差，事前登錄固定額度及校準理由。如採既有研究風險界限，明列年化波動與最大回撤的校準值、2022–2025 實際偏差及可比性。用同引擎完整重放固定額度下的整股、未成交、交割、買力與費用，避免以事後線性縮放 NAV 當可交易帳。這次驗的是固定曝險，同曝險和同風險各有對照。若後段風險失配，交原定配置的實際結果及差距。

3. **交兩窗、兩成本和一個明確取捨。** 依舊從 USD 100,000 起跑，2017–2025 長帳、2022–2025 承接與空倉重啟、子段 2022–2023／2024–2025。使用原單邊 25／50 bps 佣金、10 bps 滑價、規費及既有保守淨息／零息。交實際股票與現金占比、年化、終值、最大回撤／回復、波動、費用及逐年 SPY／QQQ／SMH 差距，量化單一標的貢獻。沿 [v3.4](../../RESEARCH_ROADMAP.md) 兩路驗收，明列是否有一個固定股票比例值得繼續當核心候選。若全期或後段沒有穩健優勢，交原配置的風險報酬取捨和具體差距，完成同單結案。

本單為 004 有限歷史研究，沿原 C_AIStock_11 及原執行緒。固定 INPUT 後同步真實受理再開始；同單完成實算或可審核的局部限制、原生模型實際觀測、來源／結果 SHA、相關測試／CI 及停止證據。2026 封存，正式策略與帳戶、排程、券商、交易、付費及其他 repo 均超出範圍。

## 原生受理

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a20181-69df-7332-9425-bf03cc629dd7
accepted_at_utc: 2026-11-22T04:28:05.462148+00:00
completion_sha: 492202b31c6cc5dd6bb6fad459127d55cec9f9dc

原 C11 本回合在 2026-11-22T04:26:28.230Z 啟動，04:26:28.672Z 讀回 gpt-6.2-sol／high。前案回合已結束，前案 Writer 已釋放，同一原執行緒接手本案。

## 研究與本機驗收

64 組帳，40 組復用、24 新帳。已核 104,480 筆 NAV、39,180 筆新帳務、4,880 筆模擬成交。75.93% 同股票額主成本長帳下限幅等權 21.68%／−26.36%，ETF／現金 21.13%／−33.23%。固定風險額度限幅長帳 23.73%／−28.70%，與 SPY 波動失配，2024–2025 落後可比 SMH。兩路均無穩健採用，保留研究對照。276 項本機測試通過。2026 未讀。

## 最終驗收

completion_source_sha: 492202b31c6cc5dd6bb6fad459127d55cec9f9dc
ci_run_id: 44985568537
ci_conclusion: success
local_tests: 276_PASS
comparison_accounts_verified: 64
reused_accounts_verified: 40
new_accounts_reconciled: 24
daily_nav_rows_verified: 104480
new_ledger_rows_verified: 39180
new_simulated_fills_verified: 4880
absolute_return_gate: NOT_MET
same_risk_robust_adoption: NOT_MET
holdout_2026_opened: false
broker_real_performance: UNKNOWN
adoption_status: NOT_ESTABLISHED
completed_at_utc: 2026-11-22T04:33:58.169111+00:00

75.93% 同額時限幅等權的回撤較小。83.31% 固定風險等權主成本長帳年化 23.73%，但 SPY 波動差超限，2024–2025 落後可比 SMH。不升階，留兩配置作研究對照並停止重找固定額度。原 C11 Writer 釋放，宿主最後回覆待完成。 [GitHub CI](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/44985568537)
