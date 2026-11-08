# us-gim-satellite-defense-matched-20261108

task_id: us-gim-satellite-defense-matched-20261108
status: DECISION_READY
publication_status: NATIVE_ACCEPTED
native_codex_started: true
writer_stopped: true
repo: WCDAI-0319/004_AI_Stock_US
writer: C_AIStock_11
executor: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
work_class: L3
requested_main_profile: SOL_HIGH
requested_model: gpt-6.1-sol
requested_reasoning: high
input_path: CENTRAL/CODEX_INPUT.md
input_blob_sha: 6a918a3a7c3c92a9846facf2893f8318fb194e16
state_path: CENTRAL/CODEX_JOB_STATE.md
report_path: RESULTS/us-gim-satellite-defense-matched-20261108/REPORT.md
predecessor_task_id: us-gim-cross-sector-blind-audit-20261108
predecessor_status: DECISION_READY
predecessor_writer_stopped: true
predecessor_task_blob_sha: 66da3099403fa16a301111e74d118eb2167bbf3d
success_gate: MATCHED_GIM_SATELLITE_G_DEFENSE_INCREMENTAL_VALUE_DECISION_READY
research_budget_twd: 0

## Objective
從上一輪跨產業I事件決策點接續，不重跑既有四事件／LLY/XLV/SVB。固定最新G/I/M唯一決策層、下游權重/交易僅作實現；以 2017–2025 相同資產池、同一已交割USD100000帳、70%核心ETF/30%衛星，拆解**M品質增量、G防禦與再進場增量、I的風險約束副作用**。研究的>50%CAGR只是使用者期望，不得將短窗或受限幸存者池結果當實證達標。2026從未解封。

## Scope and checkpoints
- A 事前定 candidate pool、PIT財報與上市身份、匹配ETF/Beta/買力、控制與最小驗證，原 Stooq 調價代理/SEC來源在正確語義下可精確復用，不自建整個美股市場；先檢查2017本來是否可投資。
- B 同池同費率的M品質/成長/FCF/估值衛星與等曝險被動對照，不能以今天成功股票當歷史發現。
- C G跨趨勢/波動/廣度/信用多訊號，減碼與解除再進場做同帳戶回放，舊 SPY126D+VIX25 研究負結果不微調重跑。
- D 交叉矩陣、消融、年回報、復利、MDD、反彈錯失與費用/交割守恆；I事件只作 issuer/ETF風險限制，不自動賦予增持。
- E 最小有效的source/身份證據、CI/本機測試、完整負例、研究的成功/否決界線與下一個真正決策點；資料受限保留UNKNOWN。

| 工作包 | 角色/Agent | 寫入 | 驗收 |
|---|---|---|---|
| 衛星PIT/M來源與同Beta控制 | 可復用合法唯讀 helper；主C11也可單線 | 唯讀 | 前置可用日期/證券身份/失敗案例與資料完整度 |
| G來源與再入防禦資料 | 可復用合法唯讀 helper；主C11也可單線 | 唯讀 | 信號發布時點與反例/假警報 |
| 同帳戶 G×I×M 配對與成本 | C11唯一計算/Writer | 只004 | 可重播 NAV/成本/現金交割/交互增量 |
| 整合、必要測試及決策 | C11唯一 Writer | 本TASK/REPORT及必要碼 | 同池對照、負結果和下一決策點 |

原生開工時：核 HEAD、已發布INPUT blob、STATE和本TASK，採 reuse-first 規範，存本次真native tool/target/thread/accepted_at；初始一次同步RUNNING而後研究。無host capability不得聲稱派出或自動spawn。可在同一已受理TASK做到上述真實研究決策點，不每個內部checkpoint重問。禁止超範圍修改、費用/真實股票交易、2026性能使用、跨003/002與自動Champion。

accepted_input_blob_sha: 6a918a3a7c3c92a9846facf2893f8318fb194e16

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1ba31-109e-78a1-b886-b51ad78d5e6c
native_turn_started_at: 2026-11-08T08:05:40+00:00

原生 read_thread 核對 local C_AIStock_11、Do 與 inProgress，沿原 thread 執行。觀測 model／effort 仍 UNKNOWN。

completion_sha: c9073763503abbd858a12f126035a097ca97edfe

research_checkpoint_report_blob_sha: 05f592e5d793bd65caf7b363cebc6596827168a0

已完成 43 個配對帳戶。M 增量不穩健，G 的回撤改善伴隨複利折損，I 保留發行人風險限額。2026 行情持續封存。
