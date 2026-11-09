# us-c1-single-stock-return-signal-2017-2018-20261110

task_id: us-c1-single-stock-return-signal-2017-2018-20261110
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
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
task_type: bounded_c1_single_stock_forward_return
task_path: RESULTS/us-c1-single-stock-return-signal-2017-2018-20261110/TASK.md
report_path: RESULTS/us-c1-single-stock-return-signal-2017-2018-20261110/REPORT.md
predecessor_task_id: us-c1-pool-forward-return-ranking-20261110
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
predecessor_state_blob_sha: 583c4307c5f59ec4a5ac0982ec4238056d207580
predecessor_task_blob_sha: 8e3bbd9b088ccab205beef64db1ba6bc7e8b769c
predecessor_research_sha: e82006a844b492d6008a4371d6172ab7468fd565
predecessor_completion_sha: 1ff9937fc8e15c4de3c609e849d2288f6b883388
predecessor_ci_run_id: 42654207828
continuation_authorization: USER_REQUESTED_BOUNDED_C1_OPTIMIZATION
research_budget_twd: 0
research_window: 2017-2025
holdout: 2026_SEALED
roadmap_alignment_publisher_review: PASS_C1_PIT_STOCK_SIGNAL_ABLATION
roadmap_alignment_reference_sha: 165b845c080df7bcaeaa791baabed127d85d8b9f
roadmap_alignment_contract_sha: c26a05a6a32f12cc89aa5ad755c9a517ca8bace7
reuse_decision: ORIGINAL_C11_NATIVE_ACCEPTED
status: DECISION_READY_NEGATIVE
writer_stopped: true

- **預計交付**：用 2017–2018 年當時可得的單股資訊，建立 5／10／20 個美股交易日的報酬與期末倍數預測。配對比較動能、基本面、合併模型與簡單基準，交 2019–2025 按時間驗證、扣成本帳戶與可重現判定。
- **Roadmap 對應**：v3.0 C1 候選實證。前案的四格趨勢與相對動能排序未通過 5 日主測，10 日 ETF 毛排序訊號未通過同帳本驗收。本單固定資料邊界與交易口徑，直接驗基本面有無增量、合併後是否改善單股預測及扣費結果。

## 接手

發布者核對 Roadmap v3.0 C1、規格與前案終態，Alignment Gate 通過。前案原 C11 Writer 已停止，成果及 [CI 42654207828](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42654207828) 已核。本單以原 C11 為唯一預定 Writer。接手先核遠端 HEAD、固定 INPUT、同單 STATE 與 TASK，登記真實受理回執後開始。讀取限 004 合法資料及既有研究，寫入限本工單、直接需要的研究程式／測試、必要資料 manifest 與本單狀態。原始資料與大宗輸出留本機。

## 決策時鐘、訓練與驗證

- 每筆模擬決策在下一個可成交開盤前。輸入只用該股當時已知的自身歷史價量、截至決策時已公開的公司財務及申報時間。允許用多家公司過去樣本訓練共用模型，單股預測不依賴當天其他標的的資料、橫截面排名或後來修訂的數據。選股與配置時才比較不同股票的預測。
- 預測從模擬進場開盤到第 h 個美股交易日後開盤的美元含息總報酬與期末倍數。定義倍數為 1＋總報酬，配息與調整價不可重複計算。另報逐筆交易摩擦，不混入訓練標籤。三個週期各自產出預測、誤差區間及樣本數。
- 2016 只供特徵暖機。2017 年做初訓，2018 年按日期順序驗證、校準與選擇有限規格。完成後用 2017–2018 成熟標籤重擬，固定特徵、參數、門檻和比較法，再跑 2019–2025。2019–2025 分段列出，同時標明專案先前看過該期間，屬本單時間外驗證。訓練、驗證、測試切點排除橫跨邊界的標籤，誤差區間與顯著性用非重疊區間或日期區塊，避免多標的共享日期造成虛增樣本。2026 封存，2025 未成熟標籤保持 UNKNOWN。
- 先用前案當時可交易且能核身份與權益的個股。財報採 SEC 當時受理的原件與相同比較期，最早使用時刻需可核。未公布、口徑不一致或資料缺漏保持 UNKNOWN。三種模型的主結論用共同有資料的股票日期；另報純動能在更廣可用範圍的結果與分母。ETF 可作價格基準，ETF 基本面只有在有同期成分、權重及足夠覆蓋時另報，不併入單股主結論。不得為補足全市場延遲可比的小池結果。

## 同時比較訊號與週期

- 固定比較簡單歷史均值基準、動能、基本面及合併。動能候選限該股近 5／20／63 日報酬或趨勢、量能與波動。基本面候選限當時已披露的營收成長、獲利成長或現金流率等少數具可比口徑欄位。C11 先依覆蓋固定實際欄位與低自由度估計法，例如同一正則化線性模型搭配不同特徵；縮放、缺值及模型容量在 2017–2018 固定。合併臂須與兩個單訊號臂配對，避免把更多參數誤作增量。
- 主表列三種訊號 × 5／10／20 日，在同標的、同日、同標籤及同分段比較 MAE、樣本外 R² 或相對歷史均值的誤差改善、方向與排序能力、誤差區間覆蓋，以及預測最高組的實現報酬。2018 決定優先期間與規格；2019–2025 如實報全部預先登錄的臂，禁止以測試期最佳格回填為主模型。記錄同標的樣本數、有效非重疊日期、財報涵蓋率及不確定區間。
- 比較各模型的預測能力後，按事前登錄的小組 Top 3／Top 5 或固定換倉規則，用同一 004 帳本核扣費成效。核心、總曝險、衛星預算、集中約束、買力、交易時點、交割、權息與富邦公開成本情境共同固定，另列成本壓力。比同池等權、續抱被替換標的與既有長抱基準。交逐筆換倉淨差、換手、CAGR、MDD、恢復時間及分段。若小池或資料無法支持某臂，明列限制並完成可比臂。
- 交 REPORT、METRICS、SOURCES、預先登錄規則、預測樣例、逐筆輸出雜湊、重跑指令、測試、成果 SHA 與 CI 狀態。各臂分開判斷「能否改善預測」與「能否扣成本轉成可交易增量」，不足即保留負結果或 SOURCE_LIMITED。零新增費用，限 004 歷史研究與模擬，2026 封存。

## 原生受理

accepted_input_blob_sha: 6c4430fcbd861872221f75777e6ff7fc9b533cfd
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1c133-1f1e-73e1-9559-d2b660441181
native_started_utc: 2026-11-09T16:45:15Z
native_receipt_item_id: 01a1c133-1f5d-7563-b334-055e21234688

## 終態驗收

`DECISION_READY_NEGATIVE`。2018 選定 5 日優先。2019–2025 各帳戶 1,760 日，共 76 組，九個訊號臂均未通過預測或扣費驗收。合併 5 日 MAE 3.836%，均值 3.780%。合併年化 15.81%，同池等權 16.89%。結果限調價代理小池，2026 封存。原 C11 本單 Writer 停止。

研究 `5026a6f53a38940f57c0d0eb468854aed9db05f0`，報告 blob `704e05f520396948a80c8095cdc952f83a3bef2f`。146 項測試及 [GitHub CI 42658761050](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42658761050) 通過。見 [報告](REPORT.md)、[數值](METRICS.json)、[來源及本機輸出雜湊](SOURCES.json)。
