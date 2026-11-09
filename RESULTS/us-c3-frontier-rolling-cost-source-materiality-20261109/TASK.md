# us-c3-frontier-rolling-cost-source-materiality-20261109

task_id: us-c3-frontier-rolling-cost-source-materiality-20261109
status: DECISION_READY_SOURCE_LIMITED
publication_status: NATIVE_ACCEPTED
native_codex_started: true
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1bdb0-b6dd-7bd3-a341-9647c970b071
native_started_utc: 2026-11-09T00:23:57.000Z
native_source_thread_id: 01a1bd57-62a8-7430-91af-eb35141570f2
accepted_input_blob_sha: 3e4fe25df22b53fbc3b69af005127c00f6b4ea6e
writer_stopped: true
repo: WCDAI-0319/004_AI_Stock_US
branch: main
writer: C_AIStock_11
executor: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
input_path: CENTRAL/CODEX_INPUT.md
input_blob_sha: 3e4fe25df22b53fbc3b69af005127c00f6b4ea6e
state_path: CENTRAL/CODEX_JOB_STATE.md
design_path: RESULTS/us-c3-frontier-rolling-cost-source-materiality-20261109/DESIGN.md
design_blob_sha: be54891f6b0bb9dab9ed57271ee0ec0bd4763f2b
report_path: RESULTS/us-c3-frontier-rolling-cost-source-materiality-20261109/REPORT.md
work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
predecessor_task_id: us-c2-soxx-g-frontier-interaction-20261109
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
predecessor_completion_sha: 0779bd93224b4386e9a90c885729b90fdc84c0cf
predecessor_task_blob_sha: bbe98c15ad8cae4c16e58c6b54d708095c15b663
research_budget_twd: 0
project_research_status: ACTIVE_C1_COORDINATOR_CONTROLLED
completion_sha: 83fbf3012d1ad63cd1beea1bc1f714f6542b3f20
success_gate: US_C3_FRONTIER_ROLLING_COST_SOURCE_MATERIALITY_DECISION_READY

- **預計交付**：本張按原Roadmap C3直接交2017–2025 USD100000連續帳戶四個現有風險報酬前緣A0/A1/C0/QQQ的固定252/504/756交易日rolling勝負/區間MDD/回復、年度NAV/CAGR/MDD、固定保守50bps/side佣金＋10bps滑價新增帳本與舊0/10/25bps滑價成本交叉檢查、2017–2020及2021–2025行情/公司行動/配息來源差異之經濟翻轉門檻、最大回撤和重大反彈、風險報酬Pareto及各候選穩健保留／不穩健／未能正式鎖定的決策。僅資料缺口能翻轉前緣才補，不重跑既淘汰G/I/M或C1/C2矩陣，不自動採納/Freeze/開2026。
- **Roadmap 對應**：現行Roadmap v3.0原C3『穩健性與鎖定』明列前後期與滾動驗證、按材料性驗行情/公司行動/交易成本及交風險報酬前緣。C1/C2已完成且C2最新75b365e明確淘汰SOXX×G，仍保留四個具有不同經濟回撤取捨的歷史代理非支配帳戶：A1 17.54%/−30.25%、A0 19.29%/−30.88%、QQQ 20.76%/−35.12%、C0 22.43%/−38.39%。此工單直接在既存組合上新增固定滾動穩健性與高費率及權息材料性壓力，回答是否維持Pareto而不創新C1微變體或重寫Roadmap；純文檔/coverage/下一張承諾不能通過Gate。

## Roadmap Alignment Gate：PASS（發布者格式與語意審核）
已fresh讀現行Roadmap v3.0 SHA `165b845c080df7bcaeaa791baabed127d85d8b9f`、Spec/CURRENT_STATUS/Contract `c26a05a6a32f12cc89aa5ad755c9a517ca8bace7` 及前案75b365e REPORT `a3d0701e7891826501991c683070da84dacee2c2`、STATE `7f9cff3c24d6478192e312bb07e0d75157ba94da`、TASK `bbe98c15ad8cae4c16e58c6b54d708095c15b663`。原C11 completed/idle、Writer停止，研究0779bd9 CI42538551087 success、結案無額外CI。此張直接交原C3的多年度滾動績效、成本/權息材料性與前緣去留，不能只交coverage或下單補洞。兩欄在首個H2前各一次/非空且與固定INPUT同範圍。手工GitHub發布，未聲稱已在C11端執行Python CLI。

## 同commit預先登錄
`RESULTS/us-c3-frontier-rolling-cost-source-materiality-20261109/DESIGN.md` blob SHA `be54891f6b0bb9dab9ed57271ee0ec0bd4763f2b` 固定A0/A1/C0/QQQ、252/504/756交易日rolling、成本壓力（50bps單邊佣金+10bps單邊滑價）、原0/10/25bps場景、資料翻轉門檻、風險前緣判定；不得事後改基金、G訊號、MDD上限、rolling窗口/費率、期間或資料來源。現行Roadmap文件不修改；本單是原C3研究包，不代表已正式FREEZE。

## 必須完成同單實算與驗收
1. 唯讀核C1 `us-c1-quality-semiconductor-riskbudget-batch-20261109`、C2 `us-c2-soxx-g-frontier-interaction-20261109` 已核REPORT/METRICS/SOURCES、C11原日帳本SHA、2016基金資格、SOXX2021指數及2024拆股。四組常態 70%QQQ+30%衛星（QQQ單獨長抱為原基準），A1只用原凍結G 100/87.5/75，不再重算全部C1/C2研究矩陣；QUAL三日已證NON_MATERIAL_NO_REPAIR。
2. 在原2017–2025同一 USD100000連續帳戶（2016暖機）既有日NAV及累積費用上固定252/504/756個交易日計算rolling報酬/區間MDD/回復/峰谷、四組同窗相對增益與跌後反彈、最差窗、勝出比例；2017–21/2022–25僅是已曝光時間切分，重疊窗不當獨立OOS。必交2017–2025逐年NAV/報酬與CAGR/MDD並和封存帳本精確對齊。
3. 只新增固定50bps佣金/side+10bps滑價、原Section31、整股/富邦B_PHASE現金/交割T+3/T+2/T+1的四前緣新實驗帳本；舊25bps/side+0/10/25bps滑價只查已封存結果與必要parity，不調參。每年NAV、CAGR/MDD、總成本/票數/換手、現金/已實現曝險、最長修復和費率×rolling比較，僅是保守費率情境非富邦實收。
4. C3價格/權息驗證先計C0相對QQQ期末USD約71,907優勢、MDD多3.28pp之break-even；以既存可合法免費取得issuer年度總報酬對SOXX/QQQ/XLK/XLI/XLU調價代理逐年核材料性，先量化2017–2020未核的回報/配息/拆股/交易口徑須有多大差才翻轉C3前緣。只有可證成材料性才同單補必要資料。不得將UNKNOWN=0或用調價當已實際收現；正式SIP、券商股息/稅與個人費率仍待驗。
5. 逐組決定 `C3_FRONTIER_ROBUST_PROXY_ONLY` / `C3_FRONTIER_NOT_ROBUST` / `C3_SOURCE_LIMITED_NOT_LOCKABLE`，分開說明「代理中是否非支配」和「是否正式可鎖定」，不自定硬MDD門檻、不把未證alpha視為經濟無效、不自動Champion/FREEZE或讀2026。沒有任何必要可翻轉的缺口時，交 `NO_REPAIR` 結論，不再以補資料作工單。
6. `RESULTS/us-c3-frontier-rolling-cost-source-materiality-20261109/REPORT.md` / `METRICS.json` / `SOURCES.json` +最小新的研究程式/測試/真CI和SHA，完成後在同原STATE/TASK同步真終態及writer stopped；原始受限價格只留local。004整體繼續 `ACTIVE_C1_COORDINATOR_CONTROLLED`，總管接球研究下一個決策點而非自動續發。

## 原生身分與硬限制
原 C_AIStock_11 thread `01a1ac22-3621-7291-ac3e-3f6bf34c5f8a` 為唯一Repo Writer/美元帳本計算者，GitHub發布不是native執行。使用者在原C11 `do job` 後 fresh核本HEAD、INPUT/STATE/TASK/DESIGN blob與前案Writer已停，真宿主接收後才更新RUNNING。預設單線，不另建平行Writer；如真有權限獨立唯讀helper最多2人。2016暖機、2017–2025研究，2026 SEALED，USD100000現金連續本金、正常70%QQQ核心/30%衛星、NT$0、無付費/實單/借款/槓桿/放空/正式採納、不得碰002/003/總表/終止風控。G/I/M唯一判斷、Allocation/Trading只做舊權重/成本/成交交割，不生新擇時。

## 原生受理回執

宿主讀回原 C_AIStock_11 本回合 inProgress。已核發布、固定 INPUT／STATE／TASK／DESIGN 及前案 Writer 停止。發布文字保留為歷史，實際模型與 effort 為 UNKNOWN。

## 終態驗收

DECISION_READY_SOURCE_LIMITED。原 C11 本單 Writer 已停止。2017–2025 四組各 2,262 日，已完成固定 252／504／756 日滾動驗證、原滑價讀回、固定 50 bps 佣金壓力、45 筆年度發行人總報酬核對與翻轉門檻。A0、A1、C0、QQQ 均為 `C3_FRONTIER_ROBUST_PROXY_ONLY`，正式鎖定判定均為 `C3_SOURCE_LIMITED_NOT_LOCKABLE`。本單來源判定 `NO_REPAIR`。

研究 SHA `83fbf3012d1ad63cd1beea1bc1f714f6542b3f20`。[GitHub CI 42541216595](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42541216595) SUCCESS，132 項本機測試通過。[報告](REPORT.md) blob `44b1d8f5260ac99acbab5e9e0434eba56ece3f8a`。[數值](METRICS.json) 與 [來源](SOURCES.json) 雜湊見 [STATE](../../CENTRAL/CODEX_JOB_STATE.md)。004 由總管接回，2026 封存。
