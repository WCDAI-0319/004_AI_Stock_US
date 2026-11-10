# us-c3-weekly-refill-equal-weight-robustness-20261110

task_id: us-c3-weekly-refill-equal-weight-robustness-20261110
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
publication_status: NATIVE_ACCEPTED
native_codex_started: true
native_routing_status: NATIVE_ACCEPTED
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
task_type: c3_matched_candidate_robustness_and_lockability
task_path: RESULTS/us-c3-weekly-refill-equal-weight-robustness-20261110/TASK.md
report_path: RESULTS/us-c3-weekly-refill-equal-weight-robustness-20261110/REPORT.md
predecessor_task_id: us-c2-autonomous-portfolio-optimization-20261110
predecessor_status: DECISION_READY
predecessor_writer_stopped: true
predecessor_state_blob_sha: d9bb1a214e4a59163239e105a8cc854425f81e83
predecessor_task_blob_sha: 90c9cd6d15896dd099a387603cb2bc9bb9f757de
predecessor_research_sha: 1b1512d0713762c5b77a36ed98229e8f2873e319
predecessor_completion_sha: 3770696c9b03a92f279e822f9753397c5ea4372d
predecessor_ci_run_id: 42765015479
continuation_authorization: USER_DIRECTED_C3_WEEKLY_REFILL_AND_SAME_POOL_EQUAL_WEIGHT_2026_SEALED
research_budget_twd: 0
research_window: 2017-2025
holdout: 2026_SEALED
roadmap_alignment_publisher_review: PASS_C3_MATCHED_ROBUSTNESS_AND_LOCKABILITY
roadmap_alignment_predecessor_reference_sha: 8dc94f2bf45a326f6efd1301926be651607b258d
roadmap_alignment_reference_sha: 4c995d913c0ee77d58d8a2c6d9c844f1f7ac66fb
roadmap_alignment_contract_sha: 59a5668cf6ab9230fb651d2b219b4e01e6047a3c
reuse_decision: ORIGINAL_C11_NATIVE_ACCEPTED

writer: C_AIStock_11

accepted_input_blob_sha: 415923862233bccd244cd1d857a730934708dd52

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a

native_turn_id: 01a1c499-7c2e-7a52-9641-a416cdde1736

native_receipt_item_id: msg_01a1c499-7c68-7d93-9611-0b340d5741c7

native_started_utc: 2026-11-10T08:35:55.599Z

writer_stopped: true

status: DECISION_READY_LIMITED

decision_gate: C3_RETAIN_BOTH_FORMAL_FREEZE_SOURCE_LIMITED
evidence_scope: EXPLORATORY_PROXY
formal_freeze: SOURCE_LIMITED
research_executed: true
ci: SUCCESS
completion_sha: 8eac04dd9f00f5904648ce09b57a4fac960c23fa
ci_head_sha: 8eac04dd9f00f5904648ce09b57a4fac960c23fa
ci_run_id: 42784652361
matched_accounts: 14
stress_accounts: 16
rolling_windows_per_cost: 73
local_tests: 156_PASS
hash_seed_replay: PASS
report_blob_sha: 0c8f95d9235254bc177c808d953f3333d12b2a2a
metrics_blob_sha: 8c0d6237ac025e950d1c97d9e9c819b90ee6aa12
sources_blob_sha: df763f9a9917ab391d63ccd91a2dfc459a2816ff
audit_blob_sha: 4a61aaff5805ae50a3d4488fdeda447b4ed2aca3
metrics_sha256: d20127ee5517102099a84f17028176349132b566fbf76116aa4ee3408d360265
local_ledgers_sha256: 434348b15d3e31963bad18d56bc7223f25258b4d6002f5d1a36988b28b9e1442
local_stress_ledgers_sha256: 1f846ba37268977989e19cb7ba790a61d31408b96840f877412ca3c43a656189

- **預計交付**：完成「每週補位」與「同池等權季調」的同口徑歷史回測、逐年／分段／滾動比較、成本與成交壓力及來源影響檢查，交兩臂風險報酬與可鎖定性判定、可重播證據及驗收回執。
- **Roadmap 對應**：v3.2 C3 穩健性與鎖定。用已驗 C2 候選及同池基準直接完成 C3 配對驗收，明示能否進入鎖定準備、50% 目標差距及會影響結論的缺口。

發布者判定 PASS。前版 Roadmap 已列 C3 分段、滾動、資料與成交穩健性及可鎖定性驗收。C2 前案已留每週補位，並保存同池等權對照，原 C11 已停止前案寫入。本單承接前案、完成既有 C3 交付。[前案報告](../us-c2-autonomous-portfolio-optimization-20261110/REPORT.md) · [Roadmap](../../RESEARCH_ROADMAP.md)

## 兩個固定比較臂

1. **每週補位**：沿 C2 `weekly` 的凍結規則，復用已驗策略與資料指紋。月初原邏輯照舊；月中每週第一個交易日且 G 允許全額時，以原資格補空位。 [規則](../us-c2-autonomous-portfolio-optimization-20261110/ROUND2_RULES.md)
2. **同池等權季調**：沿 C2 `controls.passive` 的既有被動規則與同池身分。兩臂各依原規則處理持倉、再平衡和現金；不得把動態策略的 G、退出或選股限制套到被動臂。 [原基準](../us-c1-portfolio-prototype-20261110/RULES.md)

兩臂固定並列，保留 SPY／QQQ／SMH 和原 70/30 已核共同口徑作參照。2016 暖機，2017–2025 同日窗、每臂已交割 USD 100,000 起跑、連續現金多頭、同一執行與結算引擎。沿盤前一批、每日最多 15 張實際送出委託、既有買力、交割、股息與逐筆摩擦規則。以 25 bps 佣金／10 bps 滑價為主情境，逐筆計入已有證據的規費；個人實收、資料、權益及成交缺口保持清楚的代理或 UNKNOWN 身分。2026 全程封存，不讀取其資料或結果。

## 回測、驗收與推送

- 以既有 2017–2025 共同連續帳本作指紋對照，完成兩臂 C3 回測及逐筆核帳，交全期及逐年淨績效、固定 2017–2021／2022–2025 分段，以及預先登錄的共同滾動窗。明示連續帳本切片或重啟的差異與重疊窗口限制；不從各窗重選參數。
- 同口徑報告 CAGR、累計／期末 NAV、回撤與恢復、集中度、平均曝險／現金、換手、委託／成交與費用。用既有成本與成交容量情境核對兩臂排序是否翻轉，另外只對可能改變結果的行情、存續／退市、公司行動、權益或成交問題做有來源的檢查。來源不同的敏感度另列。附 50% 年化目標差距、收益與回撤取捨、可鎖定性及缺口影響。
- 原 C11 是唯一 Writer 與計算者。先 fresh 讀回遠端 INPUT、STATE 和同 TASK，以原執行緒和實際回執登記受理。研究零新增費用。寫入限 004 的實作、必要測試、同單成果、研究索引和接手／結案狀態。原始及大帳留本機，Git 保存非敏感來源與成果指紋、可重播入口、報告與核帳回執。
- 同單完成相關回測、逐日與逐筆核帳、測試、CI、推送及遠端讀回。遇局部資料阻塞先完成仍可核驗的兩臂比較，再交受影響區間與可鎖定性限制。例行 checkpoint 直接往下做，不需再確認。正式採納、實盤與解封 2026 依原授權界線處理。

## 結案

每週補位與同池等權均保留探索。主情境 CAGR 16.38%／20.34%、MDD −19.15%／−37.28%。14 個原帳本逐位元重現，16 個壓力帳戶驗收。正式鎖定仍受原始成交與權益證據限制。原 C11 停止本單寫入，2026 封存。 [報告](REPORT.md) · [帳本驗收](AUDIT.json) · [CI 42784652361](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42784652361)
