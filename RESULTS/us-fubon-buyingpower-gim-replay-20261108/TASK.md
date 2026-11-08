# us-fubon-buyingpower-gim-replay-20261108

task_id: us-fubon-buyingpower-gim-replay-20261108
status: DECISION_READY
publication_status: NATIVE_ACCEPTED
native_codex_started: true
writer_stopped: true
repo: WCDAI-0319/004_AI_Stock_US
branch: main
executor: C_AIStock_11
writer: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
input_path: CENTRAL/CODEX_INPUT.md
input_blob_sha: 28702a5b3f72fd20cd2035b1c1db77d347d73a0e
state_path: CENTRAL/CODEX_JOB_STATE.md
report_path: RESULTS/us-fubon-buyingpower-gim-replay-20261108/REPORT.md
work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
predecessor_task_id: us-gim-satellite-defense-matched-20261108
predecessor_status: DECISION_READY
predecessor_writer_stopped: true
predecessor_task_blob_sha: 33af27484d8f276e8a41e4b3b58cbb0edf3efe97
success_gate: BUYING_POWER_GIM_INTERACTION_DECISION_READY
completion_sha: a9a7276e6a2b25866d49236b5e0c3fc7cbfcab26
research_budget_twd: 0

## Goal
按固定 INPUT，量化富邦在途款及今日已成交賣出款的可用買力（與市場交割/客戶扣撥雙時鐘分離）如何改變004原小池G防禦恢復與M再配置的連續帳戶收益。以前案DECISION_READY為證據，不當作新工單已受理。原43帳戶/逐年/研究負例不得刪改，2026維持sealed。

## Minimal work packages
| 包 | Owner | 寫入邊界 | 驗收 |
|---|---|---|---|
| ①富邦可用買力/銀行時鐘/歷史適用 | C11或有真宿主證據的唯讀助手 | 唯讀，來源證據只由C11提交004 | 現行條款、歷史UNKNOWN、短效/長效、同日/隔日、雙時鐘 |
| ②獨立核原CashLedger根因/46?不沿用猜數 | C11或合法唯讀助手 | 不直接修改共享帳本 | 列每次因結算現金缺少的訂單及影響，可覆核 |
| ③可替換買力介面及同帳戶A/B/C回播 | C11唯一計算者/Writer | 004的CODE、tools、tests、DATA/local、RESULTS本TASK | 原A精確parity、B合規、C需以既有GIM投資訊號驅動 |
| ④必要交互、年度與壓力證據、結論 | C11統整 | 004 TASK/REPORT/證據與必要程式 | paired CAGR/MDD、回撤&反彈成本、settlement&NAV守恆、結論可審 |

**特別 guard**：已成交賣單與未成交意圖必分；早盤買單不能使用稍後賣出的回款；today-sold可用只依有效成交時間；扣除同一在途款已圈存及費用，防重複購買力；客戶賣款T+2入帳不等於交易市場T+1；2017–2025依實際可證歷史條款分級。若歷史券商在途規則無法證明，僅研究情境與上下界，不稱實盤已可成交或真淨CAGR。GIM三模組唯一投資決策，Allocation/Trading只落實，不能偷增擇時訊號。

開始時：原C11由native host驗同工單、原執行緒與當前requested完整配置；先記本次accepted_input_blob_sha及native receipt並同步RUNNING，後做研究；不存在真工具則標 BLOCKED_NATIVE，不能用Git commit冒充。完成附REPORT、測試指令/exit、CI、內容hash、原A對照/新B/C結果、科學決策及 Writer 停止事實。保持原INPUT bytes。禁止跨002/003、實單、金融權限、資料費、2026解封及自動Champion。

accepted_input_blob_sha: 28702a5b3f72fd20cd2035b1c1db77d347d73a0e

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1bac6-235b-70c2-92de-71721770f02e
native_turn_started_at: 2026-11-08T10:48:29+00:00

原生 read_thread 核對 local C_AIStock_11、Do job 與 inProgress。觀測 model／effort 仍 UNKNOWN。

research_checkpoint_report_blob_sha: f2f226f017f137fc76c80ec0e6ed2299f347a876
decision_gate: BUYING_POWER_GIM_INTERACTION_DECISION_READY
local_tests: 64_PASS
a_accounts_verified_byte_parity: 9
prior_accounts_funding_audit: 43
broker_replay_accounts: 81

富邦在途買力減少資金不足訂單，未扭轉 G 防禦的複利折損。以現有免費代理完成固定訊號配對；個人帳戶與歷史可用規則仍 UNKNOWN。C_AIStock_11 已完成並停止本工單研究寫入。2026 封存。

[GitHub Actions 核驗](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42474038622)
