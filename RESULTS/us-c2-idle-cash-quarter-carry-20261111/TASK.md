# us-c2-idle-cash-quarter-carry-20261111

## 2026-11-12 協調端取代指示（優先於下方原待執行敘事）

使用者本回合：「之前有未受理派工？還需要嗎 roadmap都調整了」，接續前回合核准新分工並分別派工。協調端據此撤回已被取代的獨立待辦，避免重複研究。

dispatch_instruction_status: WITHDRAWN_SUPERSEDED
superseded_by: us-core-etf-relative-return-risk-validation-20261112
native_execution_status: NOT_STARTED
writer_stop_confirmed: true

本舊案不再作獨立必做工作，也不是新單必須先完成的前置。若原Writer核實尚未受理／未開始，直接保存本案取消及未執行事實，再接受[新工單](../us-core-etf-relative-return-risk-validation-20261112/TASK.md)；不為了結舊案而先跑舊研究。若已有本機受理或在途工作，由原Writer保存已有成果與狀態、在安全checkpoint停止並同步真實停止回執，然後接新單，不開第二Writer。協調端沒有宿主原thread控制工具，本段只證明撤回舊派工指示，不能冒稱已停止原生執行。

閒置資金及季首延續只保留為新單可選優化方法；由C11按對核心與ETF驗收的實質價值決定是否測，沒有硬性先跑要求。

舊INPUT與原STATE／受理身份不改寫，原始範圍留作歷史證據；原Writer核實後才記真正CANCELLED／writer_stopped及實際計算情況。


task_id: us-c2-idle-cash-quarter-carry-20261111
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
publication_status: PUBLISHED_NOT_ADMITTED
native_codex_started: false
native_routing_status: BLOCKED_NATIVE
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
task_type: c2_idle_cash_and_quarter_budget_carry
task_path: RESULTS/us-c2-idle-cash-quarter-carry-20261111/TASK.md
report_path: RESULTS/us-c2-idle-cash-quarter-carry-20261111/REPORT.md
predecessor_task_id: us-c2-strong-holdings-capital-reallocation-20261110
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
predecessor_state_blob_sha: b5ac4e7602d5580bfd4246b87ea9f145428ffa56
predecessor_task_blob_sha: 83d0a2c33e56ca3fc7afe78af5fed68a09e231bb
predecessor_research_sha: b7abe8318bbb8e19882a50fa47ef7391c0a6b6c7
predecessor_completion_sha: b4f3be6b0710c1acb34ea9818e3553ed951ccd95
predecessor_ci_run_id: 42811965899
continuation_authorization: USER_DIRECTED_IDLE_CASH_AND_QUARTER_CARRY_2026_SEALED
research_budget_twd: 0
research_window: 2017-2025
holdout: 2026_SEALED
roadmap_alignment_publisher_review: PASS_C2_CASH_ATTRIBUTION_AND_MATCHED_FULL_ACCOUNT
roadmap_alignment_predecessor_reference_sha: 3b7525ba9cea112a0aefc2e3df02dbbe0ad5e8d5
roadmap_alignment_reference_sha: 3b7525ba9cea112a0aefc2e3df02dbbe0ad5e8d5
roadmap_alignment_contract_sha: 59a5668cf6ab9230fb651d2b219b4e01e6047a3c
reuse_decision: ORIGINAL_C11_ONLY_PENDING_NATIVE_RECEIPT

- **預計交付**：逐日可用資金與閒置原因、金額乘天數歸因，以及季首額度清零／延續的同口徑完整帳戶、SMH 比較、逐筆核帳、壓力測試與可重播證據。
- **Roadmap 對應**：v3.3 C2 報酬探索。承接已驗強勢再配置候選，檢驗已交割資金的季首額度規則能否提升完整帳戶的扣成本複利，明確回報 SMH 升階門檻及 50% 研究目標差距。

發布者判定 PASS。現行 Roadmap v3.3 的 C2 已授權按帳戶證據研究現金及資金再配置，交最強可信完整帳戶。前案 ON 同口徑年化 23.74%，SMH 為 30.18%；有效退出淨賣款累計 USD 2,247,400.41，其中季首失效標籤累計 USD 1,094,103.74。標籤含未交割部分及跨期周轉，不代表當日閒置現金或可直接動用的資金。本單先拆其狀態，再以完整帳戶配對季首清零／延續，直接完成 C2 的資金效率研究。[前案報告](../us-c2-strong-holdings-capital-reallocation-20261110/REPORT.md) · [前案規則](../us-c2-strong-holdings-capital-reallocation-20261110/RULES.md) · [Roadmap](../../RESEARCH_ROADMAP.md)

## 現金與資金來源拆解

- 以可重播的 2017–2025 前案 ON 逐日帳本、原始票號與銀行時鐘核對現金、應收應付、已交割可用買力、已預留未成交委託、G 防禦預留、未交割賣款、基本單優先占用、額外額度與季首失效標籤。明確分母、時點、金額與幣別，避免把日終現金、待交割和盤前可用買力相加或重複計數。
- 按每日或資金來源紀錄金額乘可用天數，將可分辨原因依事前互斥優先順序拆為 G 限制、無合格受領者、單股／產業上限、價格／整股／成本門檻、委託未成交或部分成交、基礎單買力優先及其他可核原因。無法可靠辨識者列 UNKNOWN 並揭露重疊。季首失效逐筆分已交割與未交割、原單來源、後續是否由正常買單使用；不得將失效標籤直接認定為閒置損失或可回收報酬。
- 依期間、G 市場狀態及資格原因交叉分析，輸出各原因的可核金額、天數與占比，標明無法從現有帳本重建之欄位。診斷可用必要程式及合成案例，保持資金／曝險／委託的守恆。

## 季首額度配對

- **基線**沿用前案 ON，核對帳本及主情境年化 23.74% 的指紋；同引擎 SMH 長抱作唯一升階比較。
- **延續臂**只改季首對上一季已交割、尚未動用且未被正常單占用的額度處置。原額外股數與季首換位按前案重置。季首先按前案處理既有基本單與資金預留，再延續有對應已結算賣款的剩餘額度，動用時不得超過當日可確認買力。季首尚未交割的舊額度仍依原規則取消。受領資格、G 防禦、I 限制、個股／產業上限、票數與退出等先沿前案。前案已有的待清理餘額或有效性邊界若有歧義，由 C11 於回放前依守恆原則具體登錄，並用合成案例驗重複扣款、跨季及季首普通單搶用。
- 延續額度不得憑空產生現金或跨季重複使用。延續的上限、失效時點與跨多季的處置由 C11 在觀看新回測前明確登錄一套因果規則，逐筆記錄季首前後的已結算、占用、扣用與失效；G 降為半額時不得借額度突破防禦。若可用餘額為零，保存負結果。
- 預算／票數／現金來源一致，2016 暖機，2017–2025 各 USD 100,000 已交割現金起跑、連續多頭帳戶、無外部入金／提款。盤前一批，每天最多 15 張實際委託，BANK_ONLY、限價、部分成交、適用交割時鐘及原成本模型共用。主情境沿 25 bps 佣金／10 bps 滑價與已證分項規費，重跑前案五種成本／容量情境。2026 維持封存。
- 交基線／延續／SMH 的逐年與全期淨報酬、CAGR、NAV、MDD、恢復期、現金及可用買力、持股／產業集中、換手與成交成本，並比較按時序分段及相同 36 月窗。逐筆核額度由來源成交到交割、重複使用、委託、成交、季首重置及實際費用。將曝險、集中度和執行路徑變化與報酬同時呈現。依資料政策標明固定存活池、調價代理、權益、券商實收與成交深度等限制。
- 比較延續臂與基線、SMH 長抱及 >50% 研究目標。若結果未勝 SMH，保留最強可信帳戶及具體差距，留在 C2。僅當同口徑淨 CAGR 嚴格超過 SMH 且資料足以支持比較，才具 C3 準備資格；正式採納與實盤仍依原權限。

## 接手與交付

原 C11 為唯一預定 Writer 及帳戶計算者，先讀最新 INPUT、STATE、同 TASK 並保存真實受理回執。研究零新增費用。可讀 004 既有研究與合法資料，寫入限本 repo 必要程式及測試、同單成果、研究索引及接手／結案狀態。原始資料與大型帳本按政策留本機。例行 checkpoint 直接續行，完成報告、來源與帳本指紋、核帳、相關測試、CI、推送與遠端讀回。

## 原 C11 核實取消

final_status: CANCELLED_SUPERSEDED
research_executed: false

原執行緒歷史及本機無受理／研究輸出，依 7fbdf1d 撤回指示核實取消，未執行舊研究。2026 封存。
