# us-approved-core-etf-risk-parity-20261120

task_id: us-approved-core-etf-risk-parity-20261120
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 37cba0c8d6dd3e75522e1ec3dac68c5512487726
predecessor_task_id: us-approved-long-history-core-comparison-20261120
predecessor_state_blob_sha: c3be2f0b1610adf861d010bdac695d772d0ce26f
predecessor_task_blob_sha: 60d11faf832753676ca12814abca166ccad14750
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: f6bb026f76aecc498d48d78814647151b6037f5b
publication_guard_central_state_blob_sha: 3d22691b75eadf8051fd90f21b95d2b305dc7c82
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

- **預計交付**：用同一連續美元帳戶、歷史可得風險資訊與兩種成本，交原配置、SPY／QQQ／SMH 及簡單 ETF 配置的原始與匹配風險績效；交 LLY 在場／排除壓力、實現風險差距及配置研究的保留或淘汰結論。
- **Roadmap 對應**：004 C2 核准名單部位管理及 v3.4 三基準雙路驗收。前案已交固定 ETF 各半的事前風險配對與排除 LLY 的原始績效，未交三個單獨 ETF 的同風險完整帳，以及同風險下的排除 LLY 交叉。本單直接補上兩項證據，用以判定配置是否有可保留的費後增量。

publication_status: NATIVE_ACCEPTED
status: COMPLETE_THREE_ETF_RISK_PARITY_WITH_LIMITATIONS
native_codex_started: true
native_host_status: FINAL_RESPONSE_PENDING
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT
writer: C_AIStock_11
writer_stopped: true
accepted_input_blob_sha: 5f465a2222fb9c4021295391f07d46612f36a991
research_executed: true
ci: SUCCESS
input_path: RESULTS/us-approved-core-etf-risk-parity-20261120/INPUT.md
task_path: RESULTS/us-approved-core-etf-risk-parity-20261120/TASK.md
report_path: RESULTS/us-approved-core-etf-risk-parity-20261120/REPORT.md

## 發布與接手

使用者於 2026-11-20（台北時間）授權先派 004。Roadmap Alignment PASS。範圍直接完成 C2 的 [v3.4 三基準雙路驗收](../../RESEARCH_ROADMAP.md) 尚缺比較，證據是[前案長帳報告](../us-approved-long-history-core-comparison-20261120/REPORT.md)的月首風險與排除壓力兩節。發布不代表原生受理。

原 C_AIStock_11 為唯一 Writer。前案 GitHub 已結案且明載釋放 Writer，前次有效配置為 gpt-6.2-sol／high。本次原生讀取失敗，桌面可見同名釘選但無法開啟，故當前宿主狀態與新回合模型均待證。由原 C11 在原執行緒核前案停止、當前遠端 HEAD、固定 INPUT、STATE、TASK 與實際模型後受理。請記錄原生 ID、回合、配置、時間及固定 INPUT blob。研究交付可更新同單 STATE、TASK、中央入口與必要研究程式、測試及報告；資料留既有合法 004 來源與本機忽略路徑。

## 研究與驗收

1. 復用前案 2017–2025 連續帳、2020-09-01 七檔共同窗及 2022 重啟對照。沿用核准八檔與各自可交易日期，保留公司行動、上市暖機、資料版本、整股、歷史交割、盤前買力與單邊 25／50 bps 佣金加 10 bps 滑價的原口徑。舊曲線、固定 ETF 各半的配對及已跑原始排除帳若等價按雜湊復用。SPCX 同碼不同發行人的資料不拼接。2026 封存，研究預算為零。

2. 固定原逆波動按月、逆波動加原交易帶、相關性加帶與月等權。列同引擎未縮放的 SPY、QQQ、SMH、QQQ／SMH 各半和原候選。按 v3.4 先登錄共同事前風險標準，優先沿用前案月首可知估計窗，新增三單一 ETF 可實作的調曝險與現金對照。必要時讓候選與基準按同一事前風險預算調節，現金與交易也計成本。0–100% 曝險，無槓桿及放空，不以事後全期波動或最大回撤反推比率。列當時目標與事後實現波動、曝險、截頂與配對誤差，無法形成可比風險的行明示限制，不把較低回撤直接判作勝出。

3. 預先固定 LLY 原樣／診斷移除的交叉，移除後沿同一候選規則處理權重，配對用同風險標準與相同歷史窗。主要看三個原配置候選在兩成本、各單一 ETF 對照及分期的差距是否翻轉，並把月等權和未縮放 ETF 各半併列。壓力組只供集中風險判讀，無須改核准名單。已被判定無效的組合照表留存，不另開廣泛掃參。

4. 交每帳身份、逐日淨值與帳務核對、全期與分期費後 CAGR、終值倍率、MDD、回復時間、逐年及 12／36 月滾動績效、費用、換手、現金與風險差距。按 v3.4 分別裁定絕對報酬與同風險核心配置，逐一列 SPY／QQQ／SMH 的差額。若優勢跨基準、成本或排除檢驗不穩定，給簡單 ETF 對照、差距及可支持用途，結束本配置比較。若優勢成立，保留有限候選並列出之後的進出場問題。正式採用另由使用者決定。

5. 在同單做到完整帳、研究結論、測試、提交及來源 SHA 對應 CI 的讀回。普通 checkpoint、負結果及可回復錯誤直接續處理。資料缺口只標記受影響的臂與能查的區間。只有需改目標、加標的、付費、開 2026、切正式策略，或已核所有獨立路徑都受具體外部條件阻擋，才回本對話決策。

## 原生受理

input_blob_sha: 5f465a2222fb9c4021295391f07d46612f36a991
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1f7aa-f471-76e2-8398-17abb30a9b9a
accepted_at_utc: 2026-11-20T06:37:04.902122+00:00
completion_sha: 5a3455f595b9f34537083c5f16033a5bcc6bcffc

Codex Desktop 當前原回合 inProgress，上一回合 01a1f5ce-5399-77d3-b216-aa6a29106130 completed。宿主 2026-11-20T06:35:38.509Z 啟動，06:35:39.233Z 的 turn_context 讀回 gpt-6.2-sol／high。原宿主查詢阻塞已由同一原執行緒的本回合證據解除，原 C11 單線寫入。

## 歷史研究實算

三起算窗口、兩成本完整交 132 組帳，54 組原帳雜湊復用，78 組新帳。202,620 筆逐日 NAV、115,368 筆新增帳務列、23,800 筆新增模擬成交及 60,400 筆滾動觀察已驗。絕對報酬未通過。保留 LLY 的相關性加交易帶在全期、兩成本通過三個實現波動配對與報酬差；2024–2025 與排除 LLY 的 2022 重啟結果反轉，未達穩健核心採用門檻。配置比較收尾，保留簡單 ETF 與原有研究對照。2026 未讀。256 項本機測試與來源 GitHub CI 通過。

## 最終驗收與 Writer 釋放

completion_source_sha: 5a3455f595b9f34537083c5f16033a5bcc6bcffc
ci_run_id: 44689952869
ci_conclusion: success
local_tests: 256_PASS
comparison_accounts_verified: 132
reused_verified_accounts: 54
new_accounts_reconciled: 78
daily_nav_rows_verified: 202620
new_account_rows_verified: 115368
new_simulated_fills_verified: 23800
rolling_observations_verified: 60400
absolute_return_gate: NOT_MET
robust_core_gate: NOT_MET
holdout_2026_opened: false
broker_real_performance: UNKNOWN
adoption_status: NOT_ESTABLISHED
completed_at_utc: 2026-11-20T06:45:30.794698+00:00

原 C11 同回合以 gpt-6.2-sol／high 完成。保留 LLY 的相關性加交易帶在兩成本通過長帳全期同風險三基準，分期和排除 LLY 壓力不足以支持採用。配置比較結束，保留 ETF 及原候選研究對照。

本收尾提交後釋放本任務 Writer。原回合宿主最後回覆待完成。

[研究報告](REPORT.md) · [CI 回執](CI_RECEIPT.json) · [GitHub CI](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/44689952869)
