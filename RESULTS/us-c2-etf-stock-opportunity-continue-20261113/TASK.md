# us-c2-etf-stock-opportunity-continue-20261113

task_id: us-c2-etf-stock-opportunity-continue-20261113
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: e93e1a37842cdcca9c0e93752ab0f735588a4a9d
predecessor_task_id: us-c2-on-price-rights-materiality-20261113
predecessor_state_blob_sha: ac0cf56150bbac4d02fc1db8501854d81b304c81
predecessor_task_blob_sha: c4620febdb05068b5645d2331523a7ba9fad49b2
predecessor_writer_stopped: true
roadmap_reference_sha: bef7e8d42b62e6869cbd515973fab66050a0494a
spec_reference_sha: 1bf9fc2567b9e02506c9ec74b594ca36e1bdcdfe
dispatch_contract_sha: 0f5a25e964af86e2f826a850b86c4fa331501a2f
runtime_mapping_blob_sha: df56e7a803aab99cc4eb3154452b438bf6537434
work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: gpt-6.1-terra
observed_main_effort: high
research_window: 2017-2025
holdout: 2026_SEALED
research_budget_twd: 0

- **預計交付**：復用合法既有資料與帳本，交ETF主體及個股機會的具體改進／完整連續帳戶、三ETF比較與可核負結論，並只補材料性資料缺口。
- **Roadmap 對應**：004 v3.4 C2美股核心ETF主線；既有ETF-only及個股門檻均未達優勢，ON權益及價格門檻已證材料性。本單在合法代理資料上直接推進可比策略，不把完整來源補齊當開研前置。

publication_status: NATIVE_ACCEPTED
status: DECISION_READY_NEGATIVE
native_codex_started: true
native_host_status: ORIGINAL_THREAD_COMPLETED
writer: C_AIStock_11
writer_stopped: true
input_blob_sha: 8c44fbbba0386296c9b32e650950d83a7954b751
accepted_input_blob_sha: 8c44fbbba0386296c9b32e650950d83a7954b751
completion_sha: ec95a5f1c3b0abf3f5b081aeb36e4232699ce124
research_executed: true

## 使用者授權與研究內容

使用者對前述003、004下一步明示「派工吧」。原C_AIStock_11單一Writer，同repo研究與帳本不分拆，與另一repo獨立。

先復用及核hash：ETF-only 16.18%／-22.77%、ETF＋個股9.91%／-34.82%、ON 23.74%／-25.99%（重大權益／價格限制）、SPY／QQQ／SMH及既有輪動、個股機會、警報矩陣。列已測／未測及淘汰原因，不能把126日相對強弱或原警報換名重跑。以當時可得訊號及已保存帳本，先拆ETF落後與個股拖累中持有、選股、進退場、現金及摩擦的交互，提出有證據的少量新假說，完整連續帳戶驗證；正常失敗自行調整至有用結論，不逐小步等GO。
以既有合法Stooq與其他已授權代理研究；標示來源、PIT、調整、權益、存活及成交限制。GE／GEHC、EXC／CEG與NVDA價格資格只按已確認材料性做可合法取得的針對補證，任何不足不得堵住不依賴該缺口的ETF與個股研究；已知可能影響的具體比較標受限，不拿代理冒充修正後績效。禁止只交找數據清單或把重找全市場資料當前置。
保持2016暖機、2017–2025、USD100000、004自身富邦成本及當期交割／買力、股票型ETF及個股、現金可用、原15票與無槓桿；2026封存。交逐年／全期CAGR、MDD／修復、成本、現金／曝險、集中及交易，並列同口徑SPY／QQQ／SMH原始與可行同風險比較。明示2017–2025已曝光，無合格改善即誠實交負結論；不自動升階。

## 交付與執行

交REPORT、PROTOCOL、既有實驗覆蓋、完整帳戶與逐年指標、來源／帳本hash、必要測試及獨立核帳。核PIT、費稅、資金、交割及NAV；保留可精確復用的既有證據，source CI與遠端讀回如實列。資料缺口標影響，不把未知補零。前作已完成且停止，原Writer受理前核當前main、同repo在途、固定INPUT blob及原thread；先記真實受理及RUNNING後計算，普通問題自主完成、驗收與推送，不等一般GO。
只寫本repo，不交叉引用另一市場的行情、費率、策略及帳務；不改正式紙上帳、排程、FREEZE／Champion，不付費、不實際下單。2026封存。新研究設定只作候選。

## 發布者檢查

Roadmap Alignment Gate: PASS；兩個必填欄各一次且位於首個二級標題前，手工核對，未執行本機publication-check。前案同TASK與STATE已核停止，宿主即時狀態及完整配置UNKNOWN，原端再核。reuse_decision: ORIGINAL_WRITER_ONLY_PENDING_NATIVE_CHECK；spawn_reason: NONE。本環境無原thread啟動工具，發布不等於受理／執行。L3／SOL_HIGH為請求，observed UNKNOWN，不自動升級。時間與tokens UNKNOWN。

## 原生受理

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1d3ab-3b6b-7113-bed7-0a52c91b6a77
native_receipt_item_id: 01a1d3ab-3db8-7321-800b-854406ef6092
accepted_at_utc: 2026-11-13T06:49:37.457Z

實際 turn_context 為 terra/high；與發布請求 SOL_HIGH 分列，不另啟 Writer。

## 研究結果及驗收中

先提交固定 PROTOCOL，完成兩種季度QQQ核心／個股模型及其風險帳，各五個成本／容量共20連續帳。逐日重建訊號、持倉、淨值、費率與交割共45,240帳戶日通過；兩候選均未達兩路資格。事件限制、既有比較、原始與逐年數值詳 REPORT；不自動升階。2026封存。202 tests 與governance PASS，精確研究commit CI待核。

## 完成與驗收

completed_at_utc: 2026-11-13T07:03:27Z
ci_head_sha: ec95a5f1c3b0abf3f5b081aeb36e4232699ce124
ci_run_id: 43382914212
local_tests: 202_PASS
accounts: 20
account_days: 45240
decision_gate: C2_NO_QUALIFIED_QUARTERLY_SATELLITE
evidence_scope: RETROSPECTIVE_CONDITIONAL_EXPLORATORY_PROXY
holdout_status: 2026_SEALED
report_md_blob_sha: def750ca1d61d965e501c98564488eebd1679ba8
protocol_md_blob_sha: 41cba4bcaab49e732890c920945b2e8f36006842
metrics_json_blob_sha: 3f9088aec6f47ba10db84337e7462ea853b44979
sources_json_blob_sha: 135c41299602f426c7cc87f6ea435dc473a9f2ef
audit_json_blob_sha: 82fca1cf2aaf096a5f66ffa459a3c9bffacccfc2
account_comparison_csv_blob_sha: 4c52da6be542ee4ac283dd7547ab3bd535f7a96f
annual_metrics_csv_blob_sha: d01a51e157bb1d65b4092452011fdfb2d61838ee
qualification_json_blob_sha: a07d7c504b6d7b941bc6746d193c5dfbd19f1f45
candidate_event_exposure_csv_blob_sha: 7f592bf4a7f03e5335a11df881b952dec90636ea

原C11完成兩候選五種成本及風險帳、原始／12v三基準比較與獨立日帳核對；均未通過兩路資格。未升階，來源、權益與樣本偏差限制保留。
