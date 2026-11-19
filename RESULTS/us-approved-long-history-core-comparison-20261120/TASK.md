# us-approved-long-history-core-comparison-20261120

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

## 發布與接手

使用者於 2026-11-20（台北時間）授權三線並行長工單。Roadmap Alignment PASS，當前階段與驗收依據見上及[前案已驗成果](../us-approved-universe-weight-risk-frontier-20261119/REPORT.md)。原 C_AIStock_11 核對固定 INPUT 與真實原生身分後直接受理。允許讀本專案既有研究與必要合法來源，寫入本單成果、必要程式與測試、原任務生命週期紀錄。沿同一任務保存實際請求、實際觀測的模型與驗證結果。

## 研究與驗收

1. 固定 QQQ、SMH、SPCX、LLY、ETN、VRT、BNTX、AMGN 與前案參數。本單以已知名單回播，僅用各日相符發行人、依法可用的已上市交易日、當時已知企業行動、足夠暖機。SPCX 同碼異物不能接續，其他年中上市亦不能回填。優先重用自有既驗資料、免費合法歷史來源與美股交易／交割日曆，必要時補早期股息、分拆與核准標的身分。目標 2017–2025，按當時可用標的作連續帳並列各檔可交易日期；固定共同覆蓋窗口另比較。局部缺資料交可核最長區間、影響及敏感度，其他年份照跑。
2. 先固定三個候選：原逆波動按月、逆波動＋原 3 個百分點無交易帶、相關性＋同一無交易帶；精確復用 2022–2025 舊帳曲線。對照同成本單持 SPY／QQQ／SMH、兩檔核准 ETF 的固定各半配置、月等權，以及前案保守計息／零息。先釘舊規則與計算，再讀新回報。以 2017–2021、2022–2023、2024–2025、起訖日可核的完整窗，分列年報酬和長期獨立連續資金帳；較早區間是回溯檢驗，名單及近年資料曾曝光。保留前案從 2022 重新起始的核對帳與長帳 2022 的實際承接差異。
3. 以月首盤前可知的過去波動、相同資料窗及既定估計構造可交易的風險對照，例如用前案估計器計算本月候選與對照的預期波動比，將基準曝險限制於 0–100%，其餘現金按同成本與利息。前案事後波動匹配只用於復核。比較實際曝險、實現波動、年化、跌幅、回補、費用與換手；保留佣金單邊 25／50 bps 各加 10 bps 滑價、整股與買力限制。用自有美元資料匯出逐日淨值及匯率比較所需欄位，供總管對照 0050；跨幣績效須另以同日可驗匯率統一口徑。
4. 無論前一段支持何臂，繼續做個股與 ETF 貢獻。按核准名稱、時段、牛跌及反彈列淨貢獻、集中風險及現金。用同額回配兩檔核准 ETF 的可執行完整帳，分離持有這些個股和調權規則的效果；如簡單 ETF 組已完成且口徑一致則復用。若優勢只靠少數股或單一年，逐一移除主要貢獻者做壓力對照並保留原核准名單，不追著贏家改參數。若早段資料不齊，已可驗的 2022–2025 同風險與 ETF 比較、排除主因及對帳仍在本單完成。
5. 交各帳 CAGR、終值倍率、MDD、恢復時間／尚未回復、換手、費用、可用現金、逐年及風險配對的樣本與差距。列兩種成本是否改變排序，原逆波動、較低回撤配置、固定 ETF 各在什麼歷史情況占優。無穩定增量時明確保留最佳可支持的研究對照。新名單、正式配置變更與實盤均保留使用者決策，2026 封存。

## 接續到決策點

沿同一張工單執行到完整帳戶、交叉比較與可驗結論。取數、單一假說失敗、條件無作用、可修復的程式或核帳差異直接處理並接下一臂；已驗且等價的機制精確復用。同一區間的分支採事前固定條件，禁止看驗證成績後反覆調參。中間進度記在原 TASK，已完成步驟可斷點續跑。僅在必須改目標、股票名單、使用付費來源或新權限、採用正式版本，或所有獨立路徑都被具體外部條件擋住時提出決策。研究完成後照原流程測試、提交並核驗實際來源 SHA 與 CI。如只有 CI 延誤，據實記錄並完成其餘驗收。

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

[研究報告](REPORT.md) · [CI 回執](CI_RECEIPT.json) · [GitHub CI](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/44625926577)
