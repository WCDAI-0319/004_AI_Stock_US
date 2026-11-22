# us-simple-etf-core-risk-matched-20261122

004｜簡單 ETF 核心同風險費後比較

task_id: us-simple-etf-core-risk-matched-20261122
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 236e6ec4c10f1c20578bfba41b65b61ce13bb6e0
predecessor_task_id: us-gim-november-event-completion-20261122
predecessor_state_blob_sha: acfcd1004575777d02629cb9a29f7a3d55a81660
predecessor_task_blob_sha: e0a4222b36db50eda354e2dedfa1a928145eb06a
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: 7dda63c4c20f3657e9cf2718d25c8c09094dd25b
publication_guard_central_state_blob_sha: acfcd1004575777d02629cb9a29f7a3d55a81660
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
input_path: RESULTS/us-simple-etf-core-risk-matched-20261122/INPUT.md
task_path: RESULTS/us-simple-etf-core-risk-matched-20261122/TASK.md
state_path: RESULTS/us-simple-etf-core-risk-matched-20261122/STATE.md
report_path: RESULTS/us-simple-etf-core-risk-matched-20261122/REPORT.md
user_authority: direct-user-20261122-dispatch-00234-simple-etf-core

input_blob_sha: efe16cfe8cabb02034316ae46505a92e247bb2c1
publication_status: NATIVE_ACCEPTED
status: COMPLETE_SIMPLE_ETF_RISK_MATCHED_NO_ADOPTION
native_codex_started: true
native_host_status: FINAL_RESPONSE_PENDING
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT
writer_stopped: true
accepted_input_blob_sha: efe16cfe8cabb02034316ae46505a92e247bb2c1
research_executed: true
ci: SUCCESS

- **預計交付**：建立簡單 ETF 核心＋現金的 2017–2025 同風險連續美元費後帳，對 SPY、QQQ、SMH 與最強既有配置同表，交費後增量、風險匹配偏差與主動配置是否值得保留的結論。
- **Roadmap 對應**：004 C2 v3.4 美股核心兩路資格。前案固定額度的等權帳有 SPY 風險不匹配且 2024–2025 落後可比 SMH，歷史 ETF 輪動未取得資格。本單直接驗證更簡單核心的可交易配置與成本後差距。

## Roadmap Alignment PASS

復用 [固定額度比較](../us-fixed-equity-budget-frontier-20261122/REPORT.md)、[ETF 輪動負結果](../us-c2-etf-core-selection-rotation-20261112/REPORT.md)、[v3.4 路線](../../RESEARCH_ROADMAP.md)。以簡單持有作實際完整帳與既有最強帳配對，回答哪些淨增量可重現，以及是否已有同風險核心準備資格。

## 工作與驗收

1. 原 C_AIStock_11 沿同一執行緒，以既有核准股票型 ETF、可核現金收益及合規證據建立精簡、低換手基準。候選配比、過去資料可得的風險校準方法及允許偏差在看新結果前寫清楚，由 C11 依 v3.4 決定。優先比較簡單 ETF 持有＋現金與已驗最強固定配置，復用同口徑帳，避免重掃固定股票額度或既有輪動矩陣。
2. 主表並列 SPY／QQQ／SMH 未縮放長抱、同風險可交易版本，及簡單核心與既有最強配置。2016 暖機、2017–2025 USD 100,000 連續帳，另報 2022–2025 承接與 2024–2025，既有 25／50 bps 費用情境加 10 bps 滑價與規費、整股、盤前買力、票數、交割、現金息。逐組交費後 CAGR、MDD、下跌尾部、回復、換手與匹配誤差，另列兩路資格與不能辨識之處。風險配不平或沒有穩健增量時，交簡單核心與精確差距，不把失配組當勝出。
3. 既有公開及允許資料優先，2026 封存，無付費、交易、帳本、排程或正式策略切換。保存完整帳、驗收、CI、來源與真實原生回執。

writer: C_AIStock_11
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a20367-7eed-7952-9b3f-dcd164780ec1
accepted_at_utc: 2026-11-22T13:18:29.4268718+00:00
completion_sha: ec2029b0a5104f8746ae7ed6d416f9aba729e73a

## 驗收與 Writer 釋放

completion_source_sha: ec2029b0a5104f8746ae7ed6d416f9aba729e73a
methods_frozen_commit: 738315e
ci_run_id: 45027287340
local_tests: 284_PASS
ci_conclusion: success
comparison_accounts_verified: 32
reused_accounts_verified: 14
new_accounts_reconciled: 18
daily_nav_rows_verified: 72384
new_ledger_rows_verified: 40716
new_simulated_fills_verified: 1522
metrics_sha256_lf: 263766f8c0c502522c417eddcca24b96589bfd5c81092082eebd7f840346e636
absolute_return_gate: NOT_MET
same_risk_robust_adoption: NOT_MET
holdout_2026_opened: false
broker_real_performance: UNKNOWN

SPY70／SMH30 年度同風險帳留作低換手研究對照。主成本全期費後年化 16.56%、最大回撤 −27.41%，落後同風險 SMH 1.11 個百分點與同法限幅等權 4.50 點。承接窗亦落後同風險 SMH 1.51 點，2024–2025 領先 2.05 點。兩成本均未取得兩路資格，維持 C2。原 Writer 釋放鎖，宿主仍在同一回合產出結案回覆。
completed_at_utc: 2026-11-22T13:25:02.7273022+00:00
