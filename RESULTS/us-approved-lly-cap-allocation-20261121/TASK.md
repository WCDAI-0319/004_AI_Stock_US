# us-approved-lly-cap-allocation-20261121

同一 LLY 上限下的等權與動態配置

task_id: us-approved-lly-cap-allocation-20261121
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 3bf4b088c4f6afebfef6c2e329509f58defbb72b
predecessor_task_id: us-approved-etf-frontier-value-20261120
predecessor_state_blob_sha: 4c6561b2ce4f22800370ba4bc4c0bee197ee80cf
predecessor_task_blob_sha: 69384e83d04afe2621b17f97041cc622f73aa232
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: b82c1e245da1f043f44bd4523e796414ad8c4afe
publication_guard_central_state_blob_sha: 4c6561b2ce4f22800370ba4bc4c0bee197ee80cf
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

- **預計交付**：用相同 LLY 目標上限、總風險、期間與成本的完整美元帳，比較月等權、逆波動及相關性交易帶；若動態調權缺乏穩健增量，交 ETF 核心配現金的可驗證替代與前提調整建議。
- **Roadmap 對應**：004 C2 核准名單部位管理與 v3.4 三個美股基準、絕對和風險相當雙路。前案交易帶對 ETF 的優勢受 LLY 影響，同風險月等權對相關性交易帶 19.74% 對 19.54% CAGR。本單以共同上限判斷動態配置的獨立價值。

publication_status: NATIVE_ACCEPTED
status: COMPLETE_LLY_CAP_RESEARCH_WITH_LIMITATIONS
native_codex_started: true
native_host_status: FINAL_RESPONSE_PENDING
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT
writer: C_AIStock_11
writer_stopped: true
accepted_input_blob_sha: dfb0bb5a0be9e6278d16876bfe5a38a31960e4a1
input_blob_sha: dfb0bb5a0be9e6278d16876bfe5a38a31960e4a1
research_executed: true
ci: SUCCESS
input_path: RESULTS/us-approved-lly-cap-allocation-20261121/INPUT.md
task_path: RESULTS/us-approved-lly-cap-allocation-20261121/TASK.md
report_path: RESULTS/us-approved-lly-cap-allocation-20261121/REPORT.md

## 發布與接手

Roadmap Alignment PASS。前案[結案工單](../us-approved-etf-frontier-value-20261120/TASK.md)與原執行緒均已停止。原 C_AIStock_11 核對本單固定 INPUT、STATE、TASK，依原程序受理。

## 驗收與研究

採原 C11 草稿的對照設計。固定核准名單 QQQ、SMH、SPCX、LLY、ETN、VRT、BNTX、AMGN；股票需有當時足夠的來源與可交易證據，沿用同發行人與歷史可用性，不回填。續用 us-approved-etf-frontier-value-20261120/PROTOCOL.md、已完成帳與校準。比較原月等權、逆波動交易帶、相關性交易帶，三者使用同一 LLY 月首目標上限與同一超額分配（QQQ 與 SMH 各半）、同總股票預算。先依前案 2017–2021 目標權重檢查 10% 草稿值在各臂是否確實約束；若缺乏跨臂實際差異，僅用前段目標分布／觸發覆蓋定一個共同且會生效的替代值。先記選值與覆蓋再看該輪收益，整項只跑一個上限，不按歷史報酬挑上限。釐清目標上限優先於交易帶、月間漂移及不可成交情形；保留原帳與排除 LLY 的相關對照，補齊等權的配對控制。列限制觸及日、目標和實際曝險、其他持股與 ETF 補位的變化。

沿原 10 萬美元、整股、交割、配息與現金、單邊 25／50 bps 加原滑價規費。原始預算與同風險分開，2017–25 長帳、2022–25 原帳承接及同額重啟，另列 2022–23、2024–25。對照 SPY、QQQ、SMH 及原 ETF 核心配現金；可復用相同身份帳。比較費後 CAGR／終值／回撤與恢復／換手費用、LLY 對增量之貢獻；事前沿用原 PROTOCOL 各門檻（實現年化波動差 ≤1 個百分點才稱可比，複雜策略 CAGR 優勢至少 1 點且 MDD 不劣超過 2 點等），分列兩成本、三窗結果與兩年一段的弱點，未匹配如實列差。若部分窗落敗或去上限效應後優勢消失，在同單直接交付「ETF 核心＋簡單權重／總股票曝險與現金」的同成本同風險帳或核實等價既有帳；裁定改採此研究前提是否合理、保留或放棄哪個動態機制及量化代價。若有可識別且未做過的同範圍替代可自主驗至此裁定。此處為研究建議，調整正式前提留主對話。

使用 2017–2025 免費既有或合法資料，2026 封存。原指定執行緒一位 Writer 與一份固定 INPUT。研究期間對可回復錯誤、方法無差、負結果或資料局部不足，由原執行者核對開發紀錄、現行 Roadmap 與相同因果時鐘，自主選擇仍在本題範圍、確實改變決策的替代並執行。不得在第一輪無效、一般 checkpoint 或單一局部缺值時停工。篩選定義、候選及判準在看該輪績效前封存；2022 以後是已見歷史，避免事後調整門檻。結案為有可複核增量的明確勝出者，或足以改變下一個研發決策的量化 checkpoint，交差距、已排除路徑與唯一下一步。需改授權、付費、調整正式策略或解封才停報。限本案研究程式、必要測試、工單成果及原程序的狀態；正式帳戶、排程、券商、下單、擴股與自動升階均在範圍外。核實來源／成果 SHA、同帳資料窗、必要測試與對應 CI；分開保存發布、原生受理、實際模型／effort、執行及原 Writer 停止回執，無證據記 UNKNOWN。

## 原生受理

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1fdce-56ed-7231-a4ad-4bef7f1a0c39
accepted_at_utc: 2026-11-21T11:13:24.451182+00:00
completion_sha: ef36f46c17f605600e38f6e887ab9f6e40e5d06a

原 C11 本回合於 2026-11-21T11:12:00.769Z 啟動，11:12:01.185Z 讀回 gpt-6.2-sol／high。前案回合已結束且 Writer 已停止，沿原執行緒接手已發布工單。

## 研究與本機驗收

10% 月首目標上限按 2017–2021 的約束覆蓋凍結。144 組帳、112 復用及 32 新帳，核 235,080 筆 NAV、52,240 筆新帳務、2,496 筆月首決策及 15,190 筆模擬成交。長帳主成本同風險下，限幅等權年化 18.83%，高於限幅逆波動 18.11% 與限幅相關性 18.05%。動態未過穩健門檻，保留限幅等權與 ETF／現金作曝險研究比較。270 項本機測試通過，2026 未讀。

## 最終驗收

completion_source_sha: ef36f46c17f605600e38f6e887ab9f6e40e5d06a
ci_run_id: 44898491839
ci_conclusion: success
local_tests: 270_PASS
comparison_accounts_verified: 144
reused_accounts_verified: 112
new_accounts_reconciled: 32
daily_nav_rows_verified: 235080
new_ledger_rows_verified: 52240
preopen_target_checks: 2496
new_simulated_fills_verified: 15190
absolute_return_gate: NOT_MET
same_risk_robust_adoption: NOT_MET
holdout_2026_opened: false
broker_real_performance: UNKNOWN
adoption_status: NOT_ESTABLISHED
completed_at_utc: 2026-11-21T11:19:26.459849+00:00

共同 10% LLY 限幅下，兩種動態未達相對等權的穩健增量。保留限幅等權與已核 ETF／現金為研究對照，暫停動態優化。下一步只研究總曝險與現金管理。本次結案釋放原 C11 Writer，宿主最後回覆待完成。 [GitHub CI](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/44898491839)
