# us-c1-g-downside-volatility-gate-20261109

task_id: us-c1-g-downside-volatility-gate-20261109
repo: WCDAI-0319/004_AI_Stock_US
branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
publication_status: NATIVE_ACCEPTED
native_codex_started: true
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
task_path: RESULTS/us-c1-g-downside-volatility-gate-20261109/TASK.md
design_path: RESULTS/us-c1-g-downside-volatility-gate-20261109/DESIGN.md
report_path: RESULTS/us-c1-g-downside-volatility-gate-20261109/REPORT.md
predecessor_task_id: us-c3-shared-price-extrema-joint-materiality-20261109
predecessor_status: DECISION_READY_SOURCE_LIMITED
predecessor_writer_stopped: true
continuation_authorization: ACTIVE_C1_COORDINATOR_CONTROLLED
research_budget_twd: 0
design_blob_sha: f10160c95e0c51b24775f41f4616c8243ce650a5
status: DECISION_READY
writer: C_AIStock_11
writer_stopped: true
completion_sha: 3d97e96455e60701c149a92df76686d1c83d42d4
roadmap_alignment_publisher_review: PASS_C1_MATCHED_CANDIDATE_REPLAY

- **預計交付**：事前固定 A0/A1/V/D 四臂的 2017–2025 同帳戶比較，以相同 ETF、成本與成交，交逐年 NAV、CAGR、MDD、曝險、反彈、費用與保留／淘汰決策。
- **Roadmap 對應**：v3.0 C1 跨年度同帳戶候選實證。以前案 A1 同池淨複利落後為已證問題，比較總波動與下行波動能否改善原 G 減碼時機。直接交有界配對結果。

## 發布與接手
Roadmap alignment PASS，依 [Roadmap](../../RESEARCH_ROADMAP.md) C1 候選實證與 [Spec](../../CENTRAL/SPEC.md) G 的決策邊界。前案 STATE 與 TASK 均為 DECISION_READY_SOURCE_LIMITED、Writer 停止，研究 29dcb902d99b709d1b05199a19cc66902598596c 對應 CI 42543539956 success。重用原 C11 單線計算，控制、面板、帳務共享，沒有獨立寫入工作包。原生即時狀態與本次實際 runtime 待宿主核驗，無原生回執前保持未受理。固定 DESIGN 與三檔同次發布。

## 工作與交付
1. 原 C11 在真實接手後讀回 HEAD、INPUT blob、TASK、DESIGN，先保存受理證據，再執行。
2. 按 DESIGN 固定四臂與對照，先核舊帳本與行情資料的身分、覆蓋及時鐘，再做配對研究。
3. 交 REPORT、數值、來源雜湊、可重現命令、帳務核對、必要測試、成果 SHA／CI 及停止紀錄。保留已結案 C3 來源限制，2026 依原封存條件。

## 原生受理

accepted_input_blob_sha: 26a81fec5a72274a89ab5dce6a38f595bb4f6f18
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1bf77-e6fa-7391-b46e-1c9981ebba18
native_started_utc: 2026-11-09T08:41:08.000Z
native_source_thread_id: 01a1bd57-62a8-7430-91af-eb35141570f2
native_receipt_item_id: fco_01a1bf77-e6fb-76a2-b08f-40c7be62f96b

前案回合 completed、Writer 停止，固定發布四檔與治理雜湊已驗。原 C11 本回合 inProgress，沿用 L3／SOL_HIGH；實際 model／effort 仍為 UNKNOWN。無額外 Writer。

## 終態驗收

`DECISION_READY`。2017–2025 每帳戶 2,262 日，15 個封存對照與 9 個新重播。D 年化 17.73%、最大回撤 −30.11%，原 G 為 17.54%／−30.25%。D 相對 A1 四種成本均通過，保留研究。V 回撤加深，淘汰。D 在前段落後 V，方向性增益未通過。原 C11 本單 Writer 停止，004 保持 `ACTIVE_C1_COORDINATOR_CONTROLLED`，前案 C3 停止結論及 2026 封存保留。

研究提交 `3d97e96455e60701c149a92df76686d1c83d42d4`。[GitHub CI 42588635647](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42588635647) SUCCESS，138 項本機測試通過。[報告](REPORT.md) blob `86065ab09dc5671d4a202b5f7ddf80895255fc64`，帳本、數值與訊號雜湊見 [STATE](../../CENTRAL/CODEX_JOB_STATE.md)。
