# us-c1-stock-event-increment-2017-2018-20261110

task_id: us-c1-stock-event-increment-2017-2018-20261110
repo: WCDAI-0319/004_AI_Stock_US
branch: main
task_type: bounded_c1_issuer_event_increment
task_path: RESULTS/us-c1-stock-event-increment-2017-2018-20261110/TASK.md
report_path: RESULTS/us-c1-stock-event-increment-2017-2018-20261110/REPORT.md
status: QUEUED_BEHIND_CURRENT_TASK
publication_status: QUEUED_NOT_ADMITTED
native_routing_status: BLOCKED_NATIVE
native_codex_started: false
writer_stopped: true
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
queued_behind_task_id: us-c1-single-stock-return-signal-2017-2018-20261110
queued_behind_state_blob_sha: 6a96786d4006d8bc4143063cbab264411bd3cf24
queued_behind_input_blob_sha: 6c4430fcbd861872221f75777e6ff7fc9b533cfd
queued_behind_task_blob_sha: c7de4f55fb632d953bf0d921840c30cbcfef3de9
roadmap_alignment_publisher_review: PASS_C1_PAIRED_ISSUER_EVENT_INCREMENT
roadmap_alignment_reference_sha: 165b845c080df7bcaeaa791baabed127d85d8b9f
roadmap_alignment_contract_sha: c26a05a6a32f12cc89aa5ad755c9a517ca8bace7
continuation_authorization: USER_REQUESTED_BOUNDED_C1_I_INCREMENT
research_budget_twd: 0
research_window: 2017-2025
holdout: 2026_SEALED

- **預計交付**：同一批股票、日期與帳本，驗證在動能＋M 基準上加入 I 是否改善 5／10／20 日預測，以及事件限額能否扣費後減少損失。交事件來源與時點、覆蓋率、配對結果及可重現的保留、淘汰或資料受限判定。
- **Roadmap 對應**：v3.0 C1 同帳戶候選實證。已有 I 的事件控制流程驗證，跨事件報酬增量仍未建立。本單直接比較 I 的預測與風控效益，固定前案基準及 G、帳務和成本。

## 接手

本單在 GitHub 排隊。動能＋M 前單的固定 INPUT 已發布，遠端尚待原 C11 受理。前單正式結案且原 Writer 已停止後，由 004 協調端讀回前單成果、遠端 HEAD 與原 C11 狀態，再依派工契約發布本單固定 INPUT、初始 STATE 和 TASK。原 C11 為唯一預定 Writer，核對並記錄本單原生回執後執行。讀取限 004 合法歷史資料與既有研究，寫入限本單、直接需要的研究程式／測試、來源 manifest 與本單狀態。原始資料與完整帳本留本機。發布者已核對 Roadmap v3.0 C1 與 [既有 I 事件驗證](../us-gim-cross-sector-blind-audit-20261108/REPORT.md)。

## 事前固定事件與樣本

- 以[前單](../us-c1-single-stock-return-signal-2017-2018-20261110/TASK.md)的單股池、同一預測時鐘和已固定的動能＋M 模型為錨點。前單即使判負，仍可用原規格做配對診斷。若前單未建立可重現的共同基準，標 SOURCE_LIMITED，完成能核的事件樣本與阻塞證據，保留對收益的未知。
- I 第一輪只用可查首次公開時間、來源原件及當時可歸屬到該股的重大事件。優先公司正式財測調整、重大訂單變動與正式生效的政策，須有可回放的歸屬證據。先按來源與類型登錄抽樣、有效期間與判定門檻，保留正負與中性事件。財報已實現數值歸 M，新增前瞻訊息歸 I。事件更新用同一身分，重刊與後來修訂不得重算為新事件。缺覆蓋記 UNKNOWN，與已核無事件分開。
- 2017 建立、2018 校準，用 2017–2018 成熟資料固定並重擬，2019–2025 只做按時間驗證。各 5／10／20 日標籤排除跨切點重疊，2026 封存。只用決策前可得資料，盤後公告從下一個可執行決策起生效。以事件及日期分塊，重疊事件標記並另做敏感度。5／10／20 日配對的分母、缺資料、發行人集中與未知按期列出。

## 配對與驗收

1. 預先固定並在共同股票日期驗三組：原動能＋M、同基準加入可核 I 事件特徵、同基準僅用 I 設風險限額。I 預測臂僅供研究，I 風控臂按既有規格對已確認重大事件測暫停加碼／降限額及有證據的解除條件。
2. 預測臂比較 MAE、相對基準的誤差改善、排序、區間覆蓋與事件樣本不確定性。風控臂比較事件窗避損、錯失上漲、再入、暴露、換手與費用。所有帳戶用共同 G、衛星預算、帳務、富邦公開成本與壓力情境。報扣費後 CAGR、MDD、分段、續抱差值與逐筆事件歸因。
3. 依共同樣本及事前固定門檻各自判定 I 是否改善預測或風險。資料不足時，交可驗的事件對帳與有限配對，結論標 SOURCE_LIMITED。提交 REPORT、METRICS、SOURCES、事前規則、重跑指令、測試、成果 SHA 與 CI 狀態。限歷史研究與模擬，零新增費用。
