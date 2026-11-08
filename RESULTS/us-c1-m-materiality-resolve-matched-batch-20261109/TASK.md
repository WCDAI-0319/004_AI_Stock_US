# us-c1-m-materiality-resolve-matched-batch-20261109

task_id: us-c1-m-materiality-resolve-matched-batch-20261109
status: DECISION_READY_SOURCE_LIMITED
publication_status: NATIVE_ACCEPTED
native_codex_started: true
writer_stopped: true
repo: WCDAI-0319/004_AI_Stock_US
branch: main
writer: C_AIStock_11
executor: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
input_path: CENTRAL/CODEX_INPUT.md
input_blob_sha: fbf320ef869080bdf4676818426a69fda16ed1a8
state_path: CENTRAL/CODEX_JOB_STATE.md
report_path: RESULTS/us-c1-m-materiality-resolve-matched-batch-20261109/REPORT.md
work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
predecessor_task_id: us-c1-second-pit-satellite-pool-m-crosscohort-20261109
predecessor_status: DECISION_READY_SOURCE_LIMITED
predecessor_writer_stopped: true
predecessor_completion_sha: f9813b24bd97d8a7e9791f387bf872eb0fe001a3
predecessor_task_blob_sha: bccfcf1f075d7511b29ff7dcb7d6bf2b7fcef5dd
completion_sha: abd3234938823dfaaf52dabacdf18f02abb37190
research_budget_twd: 0
research_continuation: ACTIVE_C1_COORDINATOR_CONTROLLED
success_gate: US_C1_M_MATERIALITY_RESOLUTION_BATCH_DECISION_READY

- **預計交付**：本張工單以 2020/01/30 PIT 母體 111 檔、2020/01/31–2025/12/31 六年同窗，完成「M 基本面品質 × SEC 季報缺值 × 歷史退出/權益」的整批材料性分析及至少一組新的匹配帳戶重算；交年度 NAV／CAGR／MDD／成本／交易／現金、M 對同池等權／流動性／產業 ETF／QQQ 的差額、財報與退市缺口對差額的可計算影響及最終 C1 保留／淘汰／不可識別關閉決策。若已知免費資料無法提供完整 111 檔權益或合法可交易價格，仍須以增量、可重播的組合級反事實／資金曝險壓力及有界可觀測部分直接作出 C1 是否繼續發展這套 M 的決策；不得只產 coverage、單檔核對或重複上輪 NO-GO。
- **Roadmap 對應**：Roadmap v3.0 現行 C1「跨年度同帳戶策略候選實證」：上輪已有 30 組各 1,488 日配對，2020 子池 101/111，M 終值 USD250,405，對流動性優勢 USD26,179；但財報缺失保守回退使 M 終值減少 USD28,563（足以翻轉優勢），另有 10 檔缺連續歷史價格與退出權益、GE／EXC 分拆翻轉跨池比較。這些是已確認且可能改變 C1 M 保留／淘汰判斷的實質阻塞。本單必須以整批財報PIT/權益材料性和新的匹配帳本直接縮小或封閉該不確定性，交付 C1 候選決定；未來可能另派的資料補洞不構成當前工單 PASS。

## Publisher Roadmap Alignment Gate — PASS
發布者已按發布前 Roadmap v3.0 C1 和既有 SPEC／STATE／TASK 確認：前案 2020 同池 M 對流動性優勢 USD26,179，已證的 SEC FCF 缺值保守情境令終值減少 USD28,563，另十檔歷史價格／權益未核；這些是足以改變目前 M 是否有效的已證阻塞。**本張交付本身**要以新資料與配對帳本、材料性差額、C1保留/淘汰/不可識別關閉作出決策；不得借「下張會補」過關。依契約兩欄各一次、非空，由發布者確認本單語意PASS，Roadmap/SPEC未為本案改寫。研究標的為M基本面，不含002/003動能M。
Roadmap blob SHA before publication: `165b845c080df7bcaeaa791baabed127d85d8b9f`. Dispatch contract blob: `0df3c6d7a57c07058ad6c76013a89448b7a835db`. Predecessor STATE: `eb0c1c088673c81bf4d07ccfd0a6b02491734d6a`, TASK: `bccfcf1f075d7511b29ff7dcb7d6bf2b7fcef5dd`。

## 單一工單直接交付清單
1. 前置完成材料性矩陣（財報缺值×24季度、歷史退市／公司權益10檔、GE/EXC、排名／10%袖套／NAV差）並記錄本輪可合法修復的批次範圍。
2. 使用現有SEC／CTA及本Repo已核來源跨多公司多季度核對材料性差異，禁止逐股開新工單，拒絕重訪已失敗付費/登入來源。
3. 至少一組**新增可重播 2020–2025 多年同本金帳本研究方案**，M與相同風險/時間/成本/股票池的等權/流動性/ETF/QQQ對照；給每年報酬/NAV、CAGR、MDD、成本、現金、集中/回撤、資料身分及新舊方法差值。資料無法正式入帳者只可用明示代理/情境，不能宣稱完整111檔正式實績。
4. 對目前這套 M 規則交 `C1_M_KEEP_CONDITIONAL`、`C1_M_REJECT_THIS_RULE` 或 `C1_M_UNIDENTIFIABLE_CLOSE_FOR_CURRENT_FREE_DATA` 之一，以量化證據說明；**重複前案NO-GO、只提高coverage或改寫歷史規則不構成驗收**。
5. 新 `REPORT.md/DESIGN.md/METRICS.json/SOURCES.json` + 必要程式/測試、實際CI與原生Writer收尾；不改先前成果。不修改Roadmap階段以讓工單PASS。
6. 整體004研究在本任務完工後維持 `ACTIVE_C1_COORDINATOR_CONTROLLED`；C11 Writer停止不代表004全面暫停。總管依已授權既有流程讀回後可新派符合兩欄Gate的工單，不由C11自行建立下一單。

## 固定限制
零預算；2017–2025研究，2020–2025同窗，2026 SEALED；USD100,000、70%核心ETF+30%衛星、無真實交易/槓桿/借貸/放空，不付費、不改002/003/Champ/FREEZE/LIVE/正式名單，正式SIP及富邦實際公司權益/成本仍待驗。C11在原native thread `01a1ac22-3621-7291-ac3e-3f6bf34c5f8a` 輸入do job才接手；GitHub發布不代表已native執行。最多2個真實原生唯讀helper，C11唯一Writer/帳本計算者。

accepted_input_blob_sha: fbf320ef869080bdf4676818426a69fda16ed1a8

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1bd0e-0b98-7df0-a312-11dddb783883
native_turn_started_at: 2026-11-08T21:26:16.000Z
native_source_thread_id: 01a1bce5-2192-7321-b900-5186a7d9d01f

原 C_AIStock_11 本機回合 inProgress，收到指定本工單的 Do job。已核對發布 HEAD 43f496f、INPUT／STATE／TASK、Roadmap v3.0 C1 及前案 Writer 已停止。實際模型與 effort 為 UNKNOWN。

ci: SUCCESS
ci_run_id: 42526375184
research_executed: true
decision_gate: US_C1_M_MATERIALITY_RESOLUTION_BATCH_DECISION_READY
validation_result: RETROSPECTIVE_CONDITIONAL
c1_decision: C1_M_UNIDENTIFIABLE_CLOSE_FOR_CURRENT_FREE_DATA
research_phase: C1
project_research_status: ACTIVE_C1_COORDINATOR_CONTROLLED
next_dispatch_owner: COORDINATOR
research_checkpoint_report_blob_sha: f8f015704a5d0ab33d750e724d5a8a878b96504d
research_checkpoint_metrics_blob_sha: 3b42e7d2457e201e2d77ed5326842b0723a8e48c
metrics_sha256: fdf3530166d270deab70a21de7294ce605a0b318b04718803770bcd2f303620c
local_ledger_sha256: 58c798d01f26a59761d29973f14a14982e5de2d9196ba2645657fb511d1a5a4c
new_matched_accounts: 19
sessions_per_account: 1488
validated_original_filings: 16
material_leader_changes: 6
local_tests: 114_PASS

已完成同窗材料性矩陣、跨公司同期財報核對、同預算新帳本與退出壓力測試。完整母體下的原 M 分支依現有資料關閉；C11 Writer 結束本工單。總體 C1 由總管讀回後依契約推進。2026 封存。

[GitHub Actions 核驗](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42526375184)
