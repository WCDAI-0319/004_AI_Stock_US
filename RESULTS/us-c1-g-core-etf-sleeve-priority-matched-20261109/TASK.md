# us-c1-g-core-etf-sleeve-priority-matched-20261109

task_id: us-c1-g-core-etf-sleeve-priority-matched-20261109
status: DECISION_READY_NEGATIVE
publication_status: NATIVE_ACCEPTED
native_codex_started: true
writer_stopped: true
repo: WCDAI-0319/004_AI_Stock_US
branch: main
writer: C_AIStock_11
executor: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
input_path: CENTRAL/CODEX_INPUT.md
input_blob_sha: f63084c83220b0624ff57509c028102fcd185a64
state_path: CENTRAL/CODEX_JOB_STATE.md
design_path: RESULTS/us-c1-g-core-etf-sleeve-priority-matched-20261109/DESIGN.md
design_blob_sha: c9feed53cf496472f25a27104b1d18feb8efb487
report_path: RESULTS/us-c1-g-core-etf-sleeve-priority-matched-20261109/REPORT.md
work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
predecessor_task_id: us-c1-m-materiality-resolve-matched-batch-20261109
predecessor_status: DECISION_READY_SOURCE_LIMITED
predecessor_writer_stopped: true
predecessor_completion_sha: abd3234938823dfaaf52dabacdf18f02abb37190
predecessor_task_blob_sha: 08882daa173fa1313e35fe7a7ef762f514705e34
research_budget_twd: 0
project_research_status: ACTIVE_C1_COORDINATOR_CONTROLLED
completion_sha: 5909b1fee7e0853c72afe231ab5a57e7a0bb89e9
success_gate: US_C1_G_CORE_SAT_PRIORITY_MATCHED_DECISION_READY

- **預計交付**：事前固定並同一任務實際完成2017–2025多年度「G同燈號／同總曝險，優先減衛星 vs 等比例 vs 優先減核心」在70%QQQ+30%長期產業ETF代理之美元現金帳戶比較。交A無G長抱、B衛星先縮、C等比例、D核心先縮、QQQ/SPY長抱及SPY核心預登錄敏感度，逐年NAV/報酬、CAGR、MDD、修復期、費率、換手、平均現金、實現曝險誤差、反彈損失與明確保留／淘汰決策；只交設計、GitHub CI或既有高頻ETF輪動結果不算完成。
- **Roadmap 對應**：現行 Roadmap v3.0 C1『預先登錄並公平比較不同策略機制，交逐年NAV、CAGR/MDD、成本、曝險和反彈損失並決定保留/淘汰』。a996ced已關閉111檔原M完整母體；已有QQQ長抱與核心減碼/全帳戶G的負面複利證據，但尚未在相同G訊號和總曝險下檢驗『哪個袖套先減碼』。本單用固定2017–2025同引擎的新ETF配對及同曝險消融直接完成C1一部分，拒絕靠未來工單承諾、修改Roadmap、補單股M或增測試數過關。

## Publisher Roadmap Alignment Gate：PASS
發布前已讀現行 `RESEARCH_ROADMAP.md` v3.0 C1、`CENTRAL/SPEC.md`、`CENTRAL/DISPATCH_CONTRACT.md`、前案完成 STATE/TASK 與已存 ETF核心/G負例。這張工單交新增跨年度配對績效和投資研究保留／淘汰結論，直接滿足 C1 多機制比較，不是補資料以期待將來進展。兩欄都位於首個二級標題之前且各一次非空；語意PASS由發布者依現行 C1 親自判定，不是單靠欄位檢查。Roadmap SHA `165b845c080df7bcaeaa791baabed127d85d8b9f`，契約SHA `0df3c6d7a57c07058ad6c76013a89448b7a835db`。

## 預先登錄（同一發布Commit）
`RESULTS/us-c1-g-core-etf-sleeve-priority-matched-20261109/DESIGN.md` 的固定假說H1/H0、主要／次要ETF池、G相同燈號、G cap 100／87.5／75、減碼順序A/B/C/D、費用、歷史期間、風險/效益判斷和停損條件已在新結果之前封存，Git blob `c9feed53cf496472f25a27104b1d18feb8efb487`。**不得先跑結果後再改假說**；已見前例，沒有新盲OOS。原M完整111股票分支維持關閉。

## 本單一次性實質交付
1. 以相同ETF資料身分與舊 `shallow_path` G路徑，在正式跑之前核舊結果/資料hash並封存新方案/帳戶驗收。
2. 2016暖機，2017–2025 USD100,000一個連續帳戶：主 `70% QQQ＋XLK/XLI/XLU各10%` (研究替代，不是批准實盤名單)，一組無G和三組完全相同G信號、總風險目標一致而減碼袖套不同的新策略；另SPY/QQQ長抱與SPY核心對照。
3. 全部主組逐年NAV／年報酬、CAGR/MDD／修復、期末NAV、成本/換手／現金、交易日/股票/權益來源、G退出後的反彈錯失、ETF重疊、已實現/目標曝險匹配；若資金交割使組間風險暴露不一致，須做曝險分解，不可當alpha。
4. 以主情境10bps滑價和0/25bps，2017–2021／2022–2025已曝光兩段、SPY核心固定敏感度，判斷新假說能否穩健改善CAGR/MDD。**G-only研究，無I事件、無M股票品質重開；不讓Allocation/Trading產生擇時訊號，不重開B高頻動能ETF輪動或舊G搜尋。**
5. 交 `RESULTS/us-c1-g-core-etf-sleeve-priority-matched-20261109/REPORT.md`、`METRICS.json`、`SOURCES.json`、必要本次研究程式/回歸測試/可核CI和讀回SHA。結果三選一：KEEP_C1_G_SLEEVE_PRIORITY_CONDITIONAL / REJECT_C1_G_SLEEVE_PRIORITY / C1_G_ETF_SOURCE_LIMITED。無量化結果不可以只交文件或下一單承諾結案。

## Runner與邊界
原C11唯一 Writer、唯一同帳戶計算者，原 native thread `01a1ac22-3621-7291-ac3e-3f6bf34c5f8a`；GitHub發布≠Codex受理。執行需C11原生do job與同 INPUT／DESIGN SHA核驗，更新真STATE/RUNNING，方得研究。最多2位真實宿主可驗且獨立的唯讀代理（ETF資料／回測驗收），不得共享Writer或自行創建另一TASK。

2016暖機、2017–2025研究、2026 SEALED；單帳戶USD100,000，全額複利，零預算，無借貸、槓桿、放空、真實委託，公開富邦25bps/side＋已列滑價非實收證明，研究最高EXPLORATORY_PROXY，無自動Champion/FREEZE/LIVE、正式持倉替換、無修改002/003。結案只停本TASK的Writer，004仍 ACTIVE_C1_COORDINATOR_CONTROLLED，由總管讀回後依原授權續派。

accepted_input_blob_sha: f63084c83220b0624ff57509c028102fcd185a64

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1bd2d-8d60-7622-bbb1-67ef0c3e1a03
native_turn_started_at: 2026-11-08T22:00:41.000Z
native_source_thread_id: 01a1bce5-2192-7321-b900-5186a7d9d01f

原 C_AIStock_11 本機回合 inProgress，收到指定工單的 Do job。已核發布 HEAD a2149d1、INPUT／STATE／TASK／事前 DESIGN、Roadmap v3.0 C1 與前案 Writer 停止。實際模型及 effort 為 UNKNOWN。

ci: SUCCESS
ci_run_id: 42528658006
research_executed: true
decision_gate: US_C1_G_CORE_SAT_PRIORITY_MATCHED_DECISION_READY
validation_result: EXPLORATORY_PROXY
c1_decision: REJECT_C1_G_SLEEVE_PRIORITY
next_dispatch_owner: COORDINATOR
research_checkpoint_report_blob_sha: 1ceaa9f10cbe43b3b0ed3ed516815d39213f60e4
research_checkpoint_metrics_blob_sha: d4a8b9dc73a74cdbc7e0cce7792a8a47ac47c6a8
metrics_sha256: e21d71ae1ae3fb16c9640d3a21bc2520f3032741d788eb822e4b03f053b78d75
local_ledger_sha256: 781165ac0b0a680e5da7d94d141940af199cbe66868dae727aac158c28248e55
frozen_G_path_sha256: 56858a9c022ef819bda5b1ed973c33937de9df8d656be2738cce49ca824a76a7
matched_accounts: 26
sessions_per_account: 2262
local_tests: 118_PASS

QQQ 核心衛星優先全期年化 17.87%，高於等比例 17.54% 與核心優先 17.37%，但後段略落後、最大回撤亦較深。全期差主要來自袖套組成。保留數字，淘汰穩健優先假說。C11 結束本工單，004 C1 維持 ACTIVE_C1_COORDINATOR_CONTROLLED，由總管依派工契約接球。2026 封存。

[GitHub Actions 核驗](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42528658006)
