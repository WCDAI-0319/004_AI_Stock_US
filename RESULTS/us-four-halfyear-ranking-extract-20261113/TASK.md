# us-four-halfyear-ranking-extract-20261113

task_id: us-four-halfyear-ranking-extract-20261113
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 947e2361bebb69f36ba55e18721258c4663d8965
predecessor_task_id: us-c2-etf-stock-opportunity-continue-20261113
predecessor_state_blob_sha: b1ed87a71d7f4622bf7d41ba0d3c4a0bd47fa315
predecessor_task_blob_sha: 917cc7cc94db11a5a242997e4f67072bb4519e91
predecessor_writer_stopped: true
roadmap_reference_sha: 26f1efcf3f1880bba86dc655e305966df5941188
spec_reference_sha: cd48e007e48f597cfa79390e1435360a4e065e4d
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

- **預計交付**：提取2024上／下半年及2025上／下半年四期既有ETF／個股候選排名及策略實際選入，交可直接供使用者選擇的表。
- **Roadmap 對應**：004使用者選擇半年投資重心、策略負責名單內配置；先復用已保存排名／帳本，讓使用者檢視可選標的。

publication_status: NATIVE_ACCEPTED
status: COMPLETE_HISTORICAL_RANKING_EXTRACT
native_codex_started: true
native_host_status: ORIGINAL_THREAD_COMPLETED
writer: C_AIStock_11
writer_stopped: true
input_blob_sha: f6e4cc316bb72bb4d03bcc27bfb7c6ca1ed568cc
accepted_input_blob_sha: f6e4cc316bb72bb4d03bcc27bfb7c6ca1ed568cc
completion_sha: 864e0fb4cf964ef95c7f3624b88f50e6139200e6
research_executed: true
ci: SUCCESS

## 使用者要求與四個截面
使用者要求「近兩年共四期」並明示「派工003 4」。在2026封存下固定2017–2025研究中最近四期：2024 H1、2024 H2、2025 H1、2025 H2；每期以開始日前最後一個有效美股交易日為資料截止，列精確交易日與決策日。
原C11唯一Writer，優先直接讀既有本機已保存排名與當日名單／持倉／成交，核來源hash、當時策略與池定義；不重新回測、不修改舊成果。原排名若是每日而不是半年，提取半年首交易日可用的原排名並標示；同日資料可用時間不能越界。

## 表格與不得混淆的三種名單
每期分開列ETF與跨產業個股（含半導體）的原候選排名前20，實際可用不足20即列全並報分母／缺口。每列需日期、類型、ticker、名稱如可得、原排名及模型分數／依據，並顯示原模型排名前10與該策略當期實際選入／持有／成交（明確區分選入和成交）；若原策略只選Top3／Top5／一檔，不冒稱實際選了10檔。列產業／主題、候選池、排序頻率和模型身份，不能把XLI工業股或半導體單一子池說成全市場總表；SOXX若存在舊歷史模型保留為歷史紀錄，標現行研究排除，不靜默刪除。
若原每日排名池僅11ETF＋7個股，精確列出並明言覆蓋不足；必要時以既有資料另產「前6個月歷史報酬」的ETF前20／個股前20供人工挑選，須單獨標記新算、來源、候選範圍／退市與權益限制，僅用每期截至前一交易日資料，不得冒稱原模型排名或原策略實際持股。前3／6／12個月報酬與流動性可列，缺項留空；歷史實際使用者當期並未決定的名單不得冒稱已選。相似排名与实际选入同时呈现，半導體ETF及個股不要因單一產業表被遮蔽。
完整本機明細缺失時列出可復用文件、具體路徑與哪期缺失，能交幾期先交幾期；不得以歷史資料有代理限制而要求先重找全部資料。產出可讀REPORT含四期表和CSV明細供使用者檢視，明示資料截點、舊／新排名、實際選入與限制。讓使用者之後決定每期重心；本單不代使用者選10檔、不憑後見資訊假裝當時決策，也不自動開始新策略回測。

## 執行、驗收及邊界
交REPORT及可核明細／來源和帳本hash；僅驗新增分析與必要測試，未執行CI明記。原C_AIStock_11沿原thread，接手前核本機在途、main、INPUT blob及來源；同步真實受理後工作；普通缺口及負例自主做完、驗收並推送，無需再等一般GO。本環境無法直接喚起原thread；Git發布不代表受理／開算。
2017–2025研究，2026封存；不改正式紙上帳本／排程／FREEZE／Champion、不付費、不下單；兩repo資料、費率、帳務與Writer不混用。
## 發布者檢查
Roadmap Alignment Gate: PASS；本單直接完成當前已授權研究需求，預計交付與Roadmap欄各一次且在首個二級標題前，手工檢查未執行本地publication-check。前案STATE／TASK均核停止，宿主即時狀態及配置UNKNOWN，原端核對；reuse_decision: ORIGINAL_WRITER_ONLY_PENDING_NATIVE_CHECK；spawn_reason: NONE。L3/SOL_HIGH為請求，observed UNKNOWN；不自動升級。

## 原生受理

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1d459-8423-76d3-8e1f-515ae0cdc982
native_receipt_item_id: 01a1d459-8627-7b92-b8d8-23611c2fa6fc
accepted_at_utc: 2026-11-13T09:59:59.262Z

實際 turn_context 為 terra/high，與要求 SOL_HIGH 分列，原 C11 單線執行。

## 資料提取與驗收中

原 C11 以原帳本及凍結資料完成四期ETF／兩種個股原模型排名、另算ETF六個月報酬及實際持倉／委託。既有ETF排名與重建分數對回，個股分數取自已保存帳；每期 cutoff 為前一交易日，原始ETF池不足20及財務股不足20明列。未重跑策略、未讀2026、不代使用者選股。原帳／來源hash、204 tests及governance已核；精確分析commit CI待核。

## 完成與驗收

completed_at_utc: 2026-11-13T10:08:44Z
ci_head_sha: 864e0fb4cf964ef95c7f3624b88f50e6139200e6
ci_run_id: 43406796917
local_tests: 204_PASS
periods: 4
ranking_rows: 274
actual_position_order_rows: 35
strategy_replay: NOT_RUN
holdout_status: 2026_SEALED
report_md_blob_sha: d9c3261d0624a35c79c4a56591c7c932bf49b02f
rankings_csv_blob_sha: 4fe3eef95df1183b10214a842326d502837cf4f8
actual_positions_orders_csv_blob_sha: 86c74d35706146fa08d691483fa4b3372fa752b1
sources_json_blob_sha: 6152b3c1b8d169a83f332259226974818d8db564

原C11完成四期候選與當日模擬選入／持有／成交提取，ETF既有排行與重建分數核回原帳；另外算的ETF 126日歷史報酬獨立標記，資料母體限制及不到20檔均列明。未替使用者選股，未重跑策略，不解封2026。
