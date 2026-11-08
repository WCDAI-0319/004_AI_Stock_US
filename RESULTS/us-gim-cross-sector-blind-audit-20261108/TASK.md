# us-gim-cross-sector-blind-audit-20261108

task_id: us-gim-cross-sector-blind-audit-20261108
repo: WCDAI-0319/004_AI_Stock_US
branch: main
task_type: research
status: DECISION_READY
publication_status: NATIVE_ACCEPTED
native_codex_started: true
writer_stopped: true
executor: C_AIStock_11
writer: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
work_class: L3
requested_main_profile: SOL_HIGH
requested_model: gpt-6.1-sol
requested_reasoning: high
research_budget_twd: 0
success_gate: GIM_CROSS_SECTOR_INCREMENTAL_VALUE_DECISION_READY
predecessor_task_id: us-gim-70130-decision-checkpoint-20261108
predecessor_status: DECISION_READY
predecessor_completion_sha: 8ee23f9e9141ca7f099a30fdb3fa3588b9ceea02
predecessor_writer_stopped: true
predecessor_report_blob_sha: 67453af1147b2add28f3ec5e45149d746da3d80b
input_path: CENTRAL/CODEX_INPUT.md
state_path: CENTRAL/CODEX_JOB_STATE.md
report_path: RESULTS/us-gim-cross-sector-blind-audit-20261108/REPORT.md

## 授權、範圍與單一決策點

使用者 2026-11-08 在已閱上一輪 `DECISION_READY` 後明確要求「Go next」。依上一輪報告推薦，**本輪走合法免費窄池資料路線、跨醫藥以外產業擴展I事件樣本，補最小成交/基本面資料，持續做至可作有證據的下一個決策點才停**。可在004 repo內研究、取得免費公開資料、寫程式、測試、commit/push，無須每個一般checkpoint重問。禁止實盤、付款/註冊商業資料、權限修改、借款、放空、使用2026挑參、變更002/003或自升Champion/Freeze/LIVE。

**G/I/M是唯一三個投資判斷模組**：G市場總曝險/防禦/再入；I個股及產業消息/政策、來源與事件生命周期；M公司基本面品質及估值，非技術動能。Allocation與Trading僅將GIM結果轉權重、可交易股數/價格/成本/買力及交割，禁止另造獨立擇時或選股分數。正常核心ETF 70%、衛星30%，市場G可降低全體曝險。2016暖機、2017–2025研究、2026封存；USD100000唯一連續帳戶；公開富邦網路單佣金25bps/side僅情境，滑價/交易所費分項。CAGR嚴格>50%是研究志向，不能以短事件窗成果聲稱達標。

## 先繼承上一輪的負結果與優先級（不能重跑）

- 上輪 `RESULTS/us-gim-70130-decision-checkpoint-20261108/REPORT.md` 已有 LLY/XLV、Mounjaro/Donanemab/Ozempic反例/Kisunla解除和SVB時序；**不得把同例重包裝成跨產業證據**。
- 上輪G單獨SPY 126日均線＋VIX25防禦研究，2022–2025 CAGR比持有低約6pp而MDD只略改善，**淘汰該既有規則的主方案身分**；可作歷史負對照，不要細調參復活。
- 曾發現 I `event_cap`不當把限制套整個衛星；上輪已修成發行人直接+ETF間接曝險限制。這輪不能退回錯誤全衛星限額，也不能忽略ETF間接暴露的UNKNOWN。

## A｜跨產業I事件：先定抽樣規則，再看收益（避免事後挑案例）

1. **預先寫可重現樣本抽取規格與候選名單時間戳**：除已有醫藥之外，至少涵蓋兩個非醫藥產業族群，例如AI/半導體與電力/資料中心。可選來源以SEC accession及實際受理時間、公司IR原件、具日期/時間監管政策發布為先；不要預設今天成功的股票於2017即必能選中。受限診斷池必標`RETROSPECTIVE_CONDITIONAL`。
2. 對兩個族群各至少選1件可事前辨認、可能有重大影響的事件（例如出口限制/訂單或成本承諾/監管政策），另選至少2件**同族群在事發時看似同類但中性、撤回、未實現或未達明顯負面結果的對照/偽警報**。優先以同一種抽樣規則連續取樣，不許先看隔日漲跌才選贏家的事件。至少4個新增事件且兩族群；證據不足可減少但必如實標`EVIDENCE_LIMITED`、不得改為已驗alpha。
3. 每個事件記發布時間、實際首次可知時點、文件SHA/發行人、受影響證券、ETF下層穿透資料時間、事件分類(傳聞/提案/確證/實施/解除)、影響機制、可信度、下一次覆核日期與`supersedes`。政策可能是跨產業，落到個股/ETF的實質相關性要有證據。更新/撤回/解除不能只有建檔沒有下次維護與持股重新檢查。
4. 完成當時所能得資訊 vs 後見之明的判讀差異；**2026最近選舉與資料中心新聞不得用作回測選參或獨立OOS證據**，可另作非績效的流程示範。

## B｜M基本面、ETF穿透與可交易資料最小補缺

- 只對小池的研究核心QQQ／SPY（可用XLV舊例當診斷參考）、少數可證當期已上市的兩族群衛星，補可合法取得的原始未調整日線OHLCV、除權息、拆股、公司行動與退市/停牌處理。使用先前Stooq調整價須明示PROXY，不可把開盤成交性當券商可成交確證。
- 免費官方SEC/XBRL/公司IR構建首個可得時間的品質與估值證據；若沒有點時估值則M=PARTIAL，不得因新聞利多直接提升M。只補決策材料性會翻轉的欄位，避免全市場PIT工程。
- ETF持股穿透用當時已公開的快照與發行人映射，區分`KNOWN_ZERO` / `KNOWN_WEIGHT` / `STALE` / `UNKNOWN`；不能用今天的持股填過去，也不能假定缺資料等於0。

## C｜交互/帳戶數值驗證與負對照

- 共用一套GIM→Allocation/Trading及美元帳本，在**每一事件相同標的、基準日、初始持股、成本、滑價、現金/交割**下比較 G、G+I、G+M、G+I+M；檢查 G×I、I×M、G×M 互動，至少包含事件先於財報與市場恢復但I尚未解除的衝突。
- 每個新增事件輸出逐日G/I/M狀態、事件前後目標和實際模擬持倉、ETF重疊曝險、買賣/不交易理由、費用、成交/未成與可用買力；報避免損失與錯過上漲兩面，不可只挑增益事件。
- 列誤報、漏報、覆核延期、修正及過期狀態；區分**事件時點有可操作資訊** vs **證明有股票超額收益**。至少比較未考慮I、正確I、過度反應I的同事件結果。
- 不將多個獨立重設的短窗收益相加冒稱單一帳戶CAGR；若資料可驗，再建**連續**2017–2025小池代理帳本與對照，完整揭露樣本池受限/存活偏誤；若不可，報本階段無法判定CAGR和具體缺口，不能冒稱>50%。

## D｜來源長期維護和驗收交付

- 留可執行的**增量事件監測最小流程**與測試：新事件、同事件更新、來源衝突、時間過期、發行人/ETF映射變動、撤銷/正式解除、缺資料/網路錯誤均有狀態與動作回執。若目前僅能人工維護，標記`MANUAL_ONLY`並估需要的最小人力檢查點；**不能聲稱已自動上線**。
- 報告必先列結論：新增跨產業事件/負對照是否完成；I有無淨成本後**跨事件**增量，證據是已證實/受限/負結果；G/M/I在不同情境的交互是否有經濟材料性；資料/歷史持股/維護缺口；用下一輪最小擴展可否檢驗穩健性。交`REPORT.md`、實際計算表/逐事件資料、代碼/回歸測試、manifest及可核SHA/CI，不虛構績效。
- **單一終止條件 `GIM_CROSS_SECTOR_INCREMENTAL_VALUE_DECISION_READY`**：兩族群真時點事件及反例、同帳本可重跑交叉結果、維護方案、事件與獲利限制已實證且交下一個具體科學決策。若免費來源/工具阻礙，留下能交的真實部分工作和兩條可行路徑後才標`EVIDENCE_BLOCKED_WITH_CONCRETE_OPTIONS`。研究中途報告不能改稱完成。

## Agent／原生受理規則

- **Coordinator/唯一 Repo Writer/唯一帳本**：沿原C_AIStock_11，同一004原生執行緒優先重用。原本前案已`DECISION_READY, writer_stopped:true`，適合考慮原host `followup_task`，但實際宿主Agent狀態、可用followup工具、完整observed model/effort和mapping權限**目前未由這個發布端驗證**。不得把此文件當派工receipt。
- 可拆的兩個**唯讀工作包**：①I跨產業原件/PIT/負案例抽樣；②M財報/ETF持股與免費OHLCV/公司行動盤點；Coordinator整合G、事件及唯一帳務。先確認同一資料不重讀及host有真可分工Agent才分派；否則主Writer單線跑。無需3個agent互相改同一組檔案。每名實際agent需正確身份、配置、scope、receipt與回收；不可假派。
- 原生工具未連線、automatic_routing_enabled=false，**本發布僅能把完整新工單寫到main，初始`BLOCKED_NATIVE`。** 只有宿主真實受理後，在本TASK/STATE附真thread, tool receipt, observed model等證據，才可改`NATIVE_ACCEPTED/RUNNING`。用戶不需為一般研究階段反覆GO；本次Go授權到本工單的下一個決策點，但不繞過原生接手。

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a

native_turn_id: 01a1b996-46b6-7e90-89aa-703337b8e8cb

accepted_input_blob_sha: 31ac65d876f9a2903d86b389e5a768cde9f1d17d

native_turn_started_at: 2026-11-08T05:16:35+00:00

completion_sha: 8d3d34d3a813b6f6d5d5d6b5954a0b153bb07269

research_checkpoint_report_blob_sha: 24a0e90a71ac80c8fe70546fbf26f24b3993b9f4

已完成四件事先抽樣、同帳戶交互與事件狀態測試。I 保留為個股風險控制，跨事件報酬增量未成立。
