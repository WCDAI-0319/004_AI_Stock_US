# 004｜一張工單完成派工契約防偏航 + 目標導向 Roadmap v3.0 + 跨年度批次研究

task_id: us-v3-goal-driven-batch-research-20261109
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
task_type: bounded_integrated_governance_roadmap_and_research
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
publication_status: PUBLISHED_NOT_ADMITTED
native_codex_started: false
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
task_path: RESULTS/us-v3-goal-driven-batch-research-20261109/TASK.md
report_path: RESULTS/us-v3-goal-driven-batch-research-20261109/REPORT.md
predecessor_task_id: us-2025-xli-odfl-sec-comparable-20261109
predecessor_status: DECISION_READY
predecessor_writer_stopped: true
scope_resume_authorization: THIS_SINGLE_TASK_ONLY

- **預計交付**：本單一次交付(1)004發布前Roadmap Alignment Gate的欄位硬檢查、回歸測試及手工語意判定證據；(2)目標導向Roadmap v3.0及CENTRAL入口順序一致化；(3)一份有新計算/新實驗的2017–2025多年度70/30核心＋衛星×G防禦／再入場配對研究報告，含同成本年度NAV、CAGR、MDD、至少一個新的可重現候選與控制組、資料可信度及候選淘汰判斷。若資料確實阻擋新比較，仍要交可重播的未受阻全期基準和具體阻塞對該比較的量化材料性，不能只交文件、CI或單股補洞。
- **Roadmap 對應**：發布前 v2.2 的 R2「70/30基準」與 R3「同標的防禦 vs 不防禦」：本單必須直接交付新增或重新公平配對的2017–2025跨年共用帳戶比較（逐年NAV、CAGR、MDD、換手／交易成本、反彈錯失）；R4「進攻衛星品質選股」則以同資本品質選法對照提供可核增量。先前受限池/固定九檔與G負結果是已知基準，不是本單交付；僅在本單拿到新量化差值/基準或確定證明該基準無法重算並量化關鍵阻塞時才符合Roadmap。本單所做的v3.0改版不能反過來做為本單PASS理由。
roadmap_alignment_publisher_review: PASS_ON_PREPUBLICATION_V2.2_R2_R3
roadmap_alignment_current_reference: RESEARCH_ROADMAP.md@f25ee00830382156b982e5e53cd4760d9a5fe0ef
roadmap_alignment_note: v3_rewrite_is_NOT_basis_for_this_task_PASS

## User mandate and ordering
使用者最新明確決議：「下一張單一起處理 派工契約修正 + Roadmap 修正 + 實質研究」。本單合併實做，不能拆成三張新工單或只寫改版計畫。使用者先前要求004暫停研究，本次**僅授權此張新工單**在原 C_AIStock_11 Codex原生 do job 後恢復執行，不是長期自動開新研究任務。

**本單順序**：原生接手與鎖定公開前v2.2 R2/R3直接交付 → 必要的最小發布前檢查與測試 → Roadmap v3.0最小重寫（保留所有研究限制） → 立即使用可用既有資料做真正跨年度多策略比較，研究期間不可被治理工作佔滿 → 同一成果/測試/CI/決策點一次收尾。不得卡在單股或單日補資料，也不得在前兩項完成後停下要求另派研究。

## 1｜派工契約與發布前檢查（只做既定兩欄）
- 既有 `CENTRAL/DISPATCH_CONTRACT.md` 已有 Roadmap Alignment Gate 兩欄與人工 PASS/FAIL，**不重建治理**。在現有最合適的入口（優先既有 `tools/governance.py` 或最小可測的發布前 helper）補**下一張工單**的只讀欄位結構檢查：TASK首個 `##` 前 `- **預計交付**：...` 及 `- **Roadmap 對應**：...` 各一次、非空；必要時核新task與原INPUT scope/當前ROADMAP版本；缺欄/空白/重複時 FAIL；已完整則標 `PUBLISHER_SEMANTIC_REVIEW_REQUIRED`，不把字面非空當語意PASS。正式 GitHub 手工發布需依同一契約由發布者判斷「本單交付直接完成當前階段部分或驗證/解除已證阻塞」，不能拿後續任務過關、不能臨時改Roadmap為了自己通過。可參考003相同效果但**不得修改/讀入003正式金融資料或代碼**；最小新測試涵蓋能PASS、只改文檔、單股無材料性、僅承諾下一單、確有已核阻塞的負結果、重複/空白欄位。保持所有原派工/原生回執/Writer生命週期不變，不覆寫舊工單；此本案 TASK兩欄已在派工發布前按舊v2.2完成人工檢查。
- 這是用戶唯一新增的治理要求，不擴充審批鏈/Agent層/模板欄位；如果存量工具目前沒有發布前程式入口，只加最小可呼叫唯讀檢查並明示手工GitHub發布無法由本機函式強制，勿假稱覆蓋所有客戶端。

## 2｜Roadmap v3.0 與入口對齊（快速可執行）
- 將 `RESEARCH_ROADMAP.md` 改為可執行目標導向v3.0，`CENTRAL/ROADMAP.md` 保留為簡短權威入口並與v3.0一致，必要時**僅**調整 `CENTRAL/SPEC.md` 的過時指向文字而不改實際金融約束；保留舊 v2.2 歷史/來源的連結，不造新的策略採納。
- 003式工作方式：使用者固定目標與硬護欄；C11可以自行設計、選擇、比較並淘汰2–4種具本質差異的研究假說（選股M／G市場風險與再進場／I重大事件／配置交互），不必先把G/I/M各自做完，也不必先補完整全美股資料；**G市場曝險、I個股重大事件、M基本面品質是唯一決策模組**，Allocation/Trading只是帳務/權重/成交計算，非第四/第五訊號。
- 簡化成決策導向階段：當前C0既有基準與缺口盤點→C1跨年度同帳戶策略候選批次實證（本單直接交付v2.2 R2/R3的一部分，並視數據驗R4）→C2公平交互消融與復原→C3樣本外/成本/公司行動認證及候選鎖定→C4 2026只在正式FREEZE後獨立評估→C5紙上建議／實盤另授權。R0–R8保留歷史映射與未完成事項，避免兩套同時宣稱當前階段。**本單發布時仍依v2.2 R2/R3通過 Alignment Gate，不能以本單編輯的v3.0回頭幫自己過關**。
- 主目標維持2017–2025同一USD100,000、現金複利、不入出金、不借款/不放空、2016暖機、扣公開佣金25bps/side及明示滑價/其他費、對照SPY/QQQ與70/30、CAGR>50%雄心而非假定已達、MDD和年度穩健性、常態70%核心ETF+30%衛星、2026封存、候選不能自動變正式名單、實盤/LIVE不可自動開啟。
- 訂出偏航護欄：**當期研究工單的量化交付本身**推進當前階段；資料修補只有直接解除已證明會影響目前批次比較的阻塞才獨立值得做，否則收在同一批研究內；CI/測試數/coverage上升不等於策略進展。不重新開排程、治理表、審批鏈或變成逐股修復。

## 3｜同單完成真正的研究（不得只做計畫）
- **優先盤點、復用而不重跑舊負例**：在開始前核已保存 `us-cb-dual-sleeve-factorial-20261108` 2017–2025受限ETF同帳本（包括各70/30、80/20等）、`us-gim-satellite-defense-matched-20261108` 固定九檔品質 vs長抱及G負效益、`us-gim-exit-reentry-timing-20261108`、`us-institutional-flow-g-reentry-20261108` CFTC負結果及 `us-m-historical-universe-quality-migration-20261108` 舊2020/2025 PIT身份診斷。以上結果只作引用或現有快取/基線，**不能重做CFTC、舊G時序、已失敗外部源、逐股J/ODFL/URI補洞**。
- **發現候選**：C11自主提出 **至少兩種與已知失敗方案有機制區別** 的全期/跨年研究候選，選股品質的延伸（如多標的分散/品質遷移）與防禦/再入或不同同曝險配置至少涵蓋兩類；不強制某一模型公式。先註冊研究假說、當時可得資料/交易時鐘、可支援的股票池和對照組，再看結果，不以2026回報或2025勝家調2017歷史。
- **必須交真正的新數字**：使用已合法可用的004研究資料/現有回測程式，至少完成**一組以前沒有做過的2017–2025多年度同本金配對策略實測**，在資產池/成交/成本/時間完全匹配下對比70/30長抱、SPY/QQQ與含G的防禦變體或同曝險衛星選股對照。每年度報策略與基準報酬、全期CAGR/MDD/期末NAV、主要成交成本、平均現金/曝險、重大下跌和反彈時的退出與恢復損益；至少一個研究候選 vs 相同市場曝險或相同衛星預算的消融對照，說明改善來自M選股/G防禦/現金或僅beta。若同資料不足以合法支持整段年度新候選，只能在現有可比子期間做真計算並**同時**提交已能重播的2017–2025被動/舊候選matched全期參考、期間缺口量化及「這個確證阻塞對當前R2/R3實際比較的影響」，不能把只有單股結果/欄位整理當成完成。任務達到明確資料/範圍阻塞時以 `DECISION_READY_SOURCE_LIMITED` 如實結案，不宣稱已完成全期新候選。不可用事後存活股票列表冒充當期動態選股alpha。
- **候選快速淘汰**：至少兩個候選都應有可檢證結果或有界的確證阻塞，做固定資料條件的風險/報酬/成本排行；不達50%明說、不能為追50%偷偷換成本、時段、存續池或用槓桿，失敗的結果保留。績效聲明分 `EXPLORATORY_PROXY` / `RETROSPECTIVE_CONDITIONAL` / `FORMAL_VALIDATED`，只在可信度足夠才使用後者。研究不得把既有已知失敗的CFTC或小池G變體改名當新實驗。所需三次及更多跨模組交互採同資金帳、不是串接年化與年度最佳。
- **交付**：單一 `RESULTS/us-v3-goal-driven-batch-research-20261109/REPORT.md` + `DESIGN.md` + `SOURCES.json`/manifest +必要程式與回歸測試（含費率/交割/資金、PIT、2017–2025日期、無2026、前案SHA／成果不變），表格列每年/策略CAGR/MDD、數據可信度、與基準差異、候選淘汰及下一個有證據的方向。對已有研究成果只引用原報告與SHA；新研究與舊結果明確標示，不重跑大量無關測試、只跑相關測試與可用CI。不可因整理v3版本而免交上述研究表。

## 原生執行及授權紅線
- 原 C_AIStock_11 thread `01a1ac22-3621-7291-ac3e-3f6bf34c5f8a` 唯一Repo Writer、回測帳本計算者與整合者；如真正有原生可查且同級/身份相容的Agent可分兩個唯讀包（歷史PIT資料與benchmark/舊成果獨立核驗），但不要盲 spawn，寫入/共用回測只能由C11。工作可拆，但此單**不拆新task**，三項交付同TASK/STATE閉環。
- 發布後須由使用者在原 C11 Codex對話輸入 `do job`。C11 fresh核GitHub HEAD/INPUT blob SHA/STATE/TASK，確認前案Writer停止及本次使用者有限恢復授權，真native receipt與accepted sha同步RUNNING後才改檔或研究。發布者不能宣稱已原生執行。若當前runtime不符合requested model/effort，按原政策判斷，不擅自升L4/L5/L6。
- 沿用RESEARCH_ROADMAP v2.2與SPEC所有既定研究護欄，2026 SEALED，不改002/003、任何真資產/實盤委託、私人憑證、付費來源、券商權限及已完成工單、後台自動排程；研究結案只向本主討論回報結果/下一步/接球人，不自動發新單、不自動Champion/Freeze/LIVE。CI通過≠市場Alpha成立。
