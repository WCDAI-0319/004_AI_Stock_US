# us-gim-exit-reentry-timing-20261108

task_id: us-gim-exit-reentry-timing-20261108
status: DECISION_READY_NEGATIVE
publication_status: NATIVE_ACCEPTED
native_codex_started: true
writer_stopped: true
repo: WCDAI-0319/004_AI_Stock_US
branch: main
executor: C_AIStock_11
writer: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
input_path: CENTRAL/CODEX_INPUT.md
input_blob_sha: 8463cfe971583fb793de2b5d1b635d10a33d1ab0
state_path: CENTRAL/CODEX_JOB_STATE.md
report_path: RESULTS/us-gim-exit-reentry-timing-20261108/REPORT.md
work_class: L3
requested_main_profile: SOL_HIGH
requested_model: gpt-6.1-sol
requested_reasoning: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
predecessor_task_id: us-fubon-buyingpower-gim-replay-20261108
predecessor_status: DECISION_READY
predecessor_writer_stopped: true
predecessor_task_blob_sha: fb6a3acd9c29963e5270ab2fd0eca02e96df7295
success_gate: EXIT_REENTRY_TIMING_DECISION_READY
research_budget_twd: 0
completion_sha: 557de18b1ee94eff922ffc7e0e024d12ce4e515c

## User question
為什麼 004 的 G 防禦沒有帶來更高複利？使用者提出「退場延遲，止跌/回升後仍不敢重新進場」的假說。要拆出：訊號第一可得、G判定、委託成交、真正減倉與重新投入之間的時序，計算損失與可改善性，不能以事後峰谷直接定交易日。

## Scope and materiality
1. 沿前案 `us-fubon-buyingpower-gim-replay-20261108` 43既有帳及81券商情境的成功/負例，精確復用數據/計價，不再做交割等待調參；現行信號 M/G/I、70%核心/30%衛星、2017–2025美元連續帳戶、25bps佣金與滑價敏感度、2026 sealed 均不變。
2. 先做原G每個主要危機/反彈與假警報事件的事前可得時序、收益歸因，分別標籤：未觀測風險、觀測但確認太慢、已決策但委託未成、風險已解除卻恢復太慢、仍無新M候選、確有反轉但早回補會止損再損失。
3. 再預宣告**有限**早防禦/分段防禦與快速/分段回補G候選，必要兩兩交互；不能針對2020、2022等年份特化，不以後見底部建立預言家策略。只有G產生市場總曝險決策，M負責選股，Allocation/Trading不能自作訊號。
4. 交同帳戶 `舊退/早退 × 舊入/早入` 2×2 加無G長抱、資金A/B必要敏感度，維持同池同成本；逐年CAGR、MDD、drawdown/recovery、反彈捕捉/假警報/換手與現金拖累，差中之差或log終值交互，若無增量保留否定結論。
5. 每輪只做有支持的假說及穩健性，符合三級研究證據；2026前瞻封存不可擅自打開。若無官方PIT版本，明示 proxy；不用2026事後新聞/價格、退市漏算或分拆缺資料冒稱正式績效。

## Ownership, native admission and handoff
| 工作 | 現有主責 | 寫入 | 驗收 |
|---|---|---|---|
| 原G危機警報、退場與回補延遲的日級歸因 | C11，必要時唯讀 helper | 唯讀資料；C11保存新報告 | 分類、主要損益、實際與可得時點 |
| 因果性G候選/有限事前設計 | C11 | 004本TASK/新DESIGN | 無事後峰谷、確認/反轉延遲、假警報 |
| 單帳戶公平交叉回測、成交費率與券商買力 | C11唯一帳本Writer | 004 CODE/tools/tests + 本TASK | 2×2＋長抱+A/B、完整逐年/成本與守恆 |
| 驗證、整合、結論與決策 | C11 coordinator | 新REPORT、SOURCE/EVIDENCE、同STATE/TASK | 原版parity、進退場分別貢獻和下一個真正決策 |

不因 task 發布自稱執行；收到原 user do job 後先用本 TASK/INPUT/SHA 及真host受理回執更新 STATE RUNNING，所需帳本只有C11 Writer。最多可用兩個真實相容唯讀helper，無host工具則單線，絕不盲spawn。CI與本機測試獨立證據。不得改別人Repo或持倉、券商帳號/權限、實際交易、付費/借款/放空、報表排程、Champion/Freeze/LIVE。

accepted_input_blob_sha: 8463cfe971583fb793de2b5d1b635d10a33d1ab0

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1bb12-c337-73b1-a965-7489d531ed20
native_turn_started_at: 2026-11-08T12:12:11+00:00

原生 read_thread 核對 local C_AIStock_11、Do、inProgress。主模型與 effort 實際值 UNKNOWN。

research_checkpoint_report_blob_sha: 7c669a1fe4cee5a31dc681ee910f0e5ee24f07ac
local_tests: 67_PASS
a_b_archived_controls_exact: 4
original_defense_windows_audited: 19
timing_replay_accounts: 50

早退與分段再入改善舊 G 的成本後複利及最大回撤，所有預登錄條件下仍落後無 G 長抱的複利。維持研究負結果。C_AIStock_11 已完成並停止此工單研究寫入。2026 封存。

[GitHub Actions 核驗](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42479696210)
