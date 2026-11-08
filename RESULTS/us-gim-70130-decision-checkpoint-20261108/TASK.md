# us-gim-70130-decision-checkpoint-20261108

task_id: us-gim-70130-decision-checkpoint-20261108
repo: WCDAI-0319/004_AI_Stock_US
branch: main
status: DECISION_READY
publication_status: NATIVE_ACCEPTED
native_codex_started: true
writer_stopped: true
executor: C_AIStock_11
writer: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
work_class: L3
requested_main_profile: SOL_HIGH
task_path: RESULTS/us-gim-70130-decision-checkpoint-20261108/TASK.md
report_path: RESULTS/us-gim-70130-decision-checkpoint-20261108/REPORT.md
success_gate: GIM_EVENT_TO_ALLOCATION_DECISION_READY
completion_sha: 8ee23f9e9141ca7f099a30fdb3fa3588b9ceea02
research_budget: NT$0
predecessor_task_id: us-cb-dual-sleeve-factorial-20261108
predecessor_status: RESEARCH_CHECKPOINT
predecessor_writer_stopped: true
predecessor_input_blob_sha: a296882254582bc2e2e3009aac86771c792f70ca
predecessor_report_blob_sha: 32d0ddbcee44b32820b47a262896141c7bae156e

## 使用者授權

2026-11-08 使用者明確批准「Ok 派工到下個決策點」。**本工單不只要求討論、規格文件或查資料；要求原 C_AIStock_11 沿同一原生 Codex thread 實作、測試、比較與發布真實的 GIM→Allocation/Trading 研究證據，持續完成至下列 DECISION_READY 門檻才停。** 不因普通 data gap 或首個候選失敗而停下要求反覆GO。外部工具未提供原生跟進能力時，發布者不得自稱已啟動 Codex；同一 thread 主Writer在宿主真正接受後才可填 native receipt/RUNNING。舊 C+B 任務仍保留完整歷史部分證據，不改其原TASK和REPORT，不復活舊高頻 ETF 輪動研究。

## 研究目標及權限

**單一 GIM 決策（只有三個投資判斷模組）**：

- G — 總市場風險、總曝險上限、危機減碼與退出／恢復。
- I — 個股／產業重大資訊，公開政策/選舉/監管/公司事件，區分推測/提案/確證/生效/撤回，推導對持股及ETF間接暴露的可能影響，記錄信心、下次覆核。
- M — 個股基本面品質與長期投資價值：成長、獲利/FCF、槓桿/資本效率、估值、必要時研發型現金跑道；**不是動能、不是市場風險訊號**。

GIM 決策後 **Allocation 與 Trading 僅做下游運算**（權重求解、預算、股數/費率/買力/交割、買賣/持有/停泊建議及未成交原因），**不引入第四/第五層獨立評分/交易訊號**。研究正常配置70%核心ETF/30%衛星品質股，市場危機時 G 可減少總資金投入；004可提名但真實投資池由使用者核准，研究池若使用當代熟知龍頭須標 `RETROSPECTIVE_CONDITIONAL`。公開富邦複委託一般網路佣金單邊25bps為情境、非個人已驗成本；USD100000單一連續帳戶，2016暖機、2017–2025研究、2026 SEALED；CAGR嚴格>50%是雄心研究目標非本階段驗收承諾。禁止槓桿/放空/付費新資料/實盤交易/放行2026/自動Champion、Freeze、LIVE及擅自改002或003。

## 下一個決策點 = 「GIM資訊閉環可行性 + 科學材料性」有證據交付

需完成**四項互相關聯、但有獨立子責任的實質工作**：

### A｜I訊息證據及維護閉環（不得只交新聞摘要）

承接已完成的 `SVB 2023-03-08` SEC 8-K -> 下一交易日 -> Nasdaq 3/10 停牌研究，不重抓已核驗原件。再選至少**一件不同類型、具有可查首次發布時間的2017–2025歷史重大公司/政策事件**，並選**一件同期或同類無負面後果的對照/假警報案例**；前者以SEC Filing、政府/監管正式公告、公司IR及可讀原始資料為首選。記錄 `event_id/issuer/published_at/available_at/status/source/raw_hash/affected_tickers/relevant_etfs/causality/quality/confidence/decision_reason/next_review`；不得用事後資料決定當時何時可以警示。設計可增量更新和 supersede/closed 的狀態，區分高影響、高可信與未確認/過期；確證個股嚴重事件可以在 G 非 Red 時要求降單股風險；政策/監管只是提案不得當實施。2026 使用者提及的選舉和資料中心事件只允許做**已曝光的決策流程案例**，不可加入參數選優/OOS績效。

### B｜G最小可靠訊號 + M當時基本面（獨立校驗資料可得性）

G優先少量來源（例如2017–2025時間有效QQQ/SPY或標普指標價格、CBOE波動/期限、當期可得信用利差/廣度代理），比對無防禦/低頻防禦/退出與重入，不把老美股風險表67感測器、7池、002台股G當全域前置。僅相互獨立訊號做確認，輸入缺價/逾時保留UNKNOWN和允許的安全降級；負面新聞不會直接觸發G全市場Red。

M需對研究標的盡力取首次可得的SEC報表/公司IR，構建最少能被測的fundamental quality變化、現金流/估值依據，和I是否影響Thesis的**明確差異**；不要使用2026公司名單回填2017候選、2026結果回推舊年份，當時未上市/披露資料未存在就無法做正式選股。若完整PIT產業個股池不可驗，限制在已可驗的小池做診斷，並列限制，不因全市場資料缺失停止已可交的事件案例。

### C｜同一 GIM-> Allocation/Trading 功能測試（主Writer整合/唯一帳戶計算）

直接用有真日期的事件測**同一事件前後**投資決策（G狀態、I企業/ETF事件狀態、M品質與判定信心、GIM合成原因、可持比例、70/30可行權重、加減碼/退出/重新進場或 no-trade 原因）。至少涵蓋 `G Green + I severe confirmed + M high`、`G Red + I neutral + M high`、`I unknown/stale`、`G recovery but I company not cleared`、`ETF+衛星同公司重疊` 五種不同互動，含 regression tests。對2023 SIVB，必須区分當期可做出的風險建議、不能知道的後續結果以及當期能否成交，不為事後避災造假。

Allocation和Trading不能私設投資訊號（例如獨立均線重新進場訊號）；若需要訊號須放回G/I/M並明示。主Writer同時核單一美元資金與交割、現金、不重複ETF/單股曝險、買力與下單票數、成本與回彈機會成本；使用既有帳務程式與報表做最小工程回歸，若真正歷史成交資料欠缺，標可運算模擬而非券商認證。

### D｜材料性與跨模組交叉驗證（不要為湊50%掃參）

有PIT證據與可重現收益資料的子池，固定同一日期/標的/資金/成交模型做 `G baseline` vs `G+I` vs `G+M` vs `G+I+M`；下游使用**完全相同**Allocation/Trading轉譯，並檢查 `G×I` 市場/產業共振、`I×M` 好財報/壞事件衝突、`G×M` 市場避險/長期品質，以及 `G×I×M` 聯合情形。必須列出「I資訊先於價格/財報」、「資料非因果/事後」、「錯誤或遺漏警示」、「是否少虧或錯過反彈」等正反案例；若完整歷史新聞PIT不夠，**以短完整事件窗的實際數值案例+不可驗原因交付科學負結果**，不宣稱全期間GIM alpha或已達50%。

研究使用 2017–2021 決定少量規則，2022–2025只作封存規則後的評價，如案例曾被看過，揭露選例/模型選擇偏誤並另做後續盲樣本。每個數值都留來源/日期和程式/測試SHA/CI狀態；無法完成正式全年回測可以交可信的工程-事件材料性結論，但不能把這一限制當完整GIM績效驗收。

## 對使用者的唯一新決策 Gate

交付 `RESULTS/us-gim-70130-decision-checkpoint-20261108/REPORT.md`，必須先用簡潔結論回答：
1. **GIM→配置／交易的資訊閉環是否已驗證可運作？** 用具體時間戳、事件、權重和買賣/無交易實例證明，不可只答架構合理。
2. **I 是否相較只有G和M有可驗的增量決策能力？** 已完成多少正負事件、可得時點與誤報；是否實測經濟改善？不足則明寫`DECISION_FLOW_VERIFIED_ALPHA_NOT_ESTABLISHED`。
3. **實務資料及持續維護的最小方案是否可行？** 主/備來源、更新增量及事件追蹤、過期/缺資料fallback、需/不需商業資料、ETF間接曝險缺漏。
4. **下一研究路線二選一**：若具真PIT與可比賬務才建議完整GIM 2017–2025同池回測；若無則建議先以可證狹窄核心/衛星+逐案事件研究擴展，標明無法估計50%可信度與尚需補哪個材料性欄位。使用者只需決定是否**採用此GIM實證方向**及是否接受付費/縮限資料（如需），不必反覆批准一般研究步驟。

報告最少含可核事件表、GIM互動案例、實際Allocation/Trading狀態及diff、可重跑小測試、缺口/負結果、哪個控制改善/惡化與下一個**明確決策**；推送GitHub code/results，標`DECISION_READY`或`EVIDENCE_BLOCKED_WITH_CONCRETE_OPTIONS`，任務到這個實質checkpoint才把Writer停下。不可因缺完整全市場PIT就自稱全期GIM驗收。

## Agent分工／執行實況

主Executor/Coordinator/唯一Repo Writer與共享帳務計算者：原 `C_AIStock_11`；優先原 thread `01a1ac22-3621-7291-ac3e-3f6bf34c5f8a` 重用。可依宿主真正可查的可用配置，最多委派**2名唯讀Agent**：一名專注 I 歷史事件及source-time資料，一名專注G防禦/恢復與M可得財報；主Writer整合A/B的資料、C/D的互動實測、唯一寫repo和決策報告。若沒有可靠的原生 `followup_task`/`spawn_agent`工具或真ID/config/receipt，**不假派、不等待子Agent**，主Writer依當前可合法做的研究單線推進；不得因單一支線受阻就停下。資料取得成本0元、L3=SOL_HIGH；不因重大問題自升L4/L5/L6，必要時在下個決策點說明理由。所有正常合法研究/code/test/commit/push已授權，無需再逐階段GO。

**本GitHub任務文件/INPUT/STATE只是發布，不等於宿主原生受理或Codex已執行。若發布工具無真正Codex followup，本工單初始標 `BLOCKED_NATIVE` 且 `writer_stopped:true`，宿主接手取得真receipt後才改狀態。**

原 C_AIStock_11 已開始執行本次事件與權重原型研究，證據尚未達成功門檻。 [報告](REPORT.md)

research_checkpoint_report_blob_sha: 67453af1147b2add28f3ec5e45149d746da3d80b

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1b952-5280-7ef3-b7f7-55202b49a130
native_turn_started_at: 2026-11-08T04:02:22Z

## 續行確認：研究中途結果不構成使用者決策點（2026-11-08）

使用者再次澄清：**專案 Agent 主責研究與判斷，Codex 是可透過工作區/API 使用的執行環境，不是只會寫程式、或只做一分鐘資料蒐集便交還使用者的受限角色**。原 C_AIStock_11 有權自行調查當時可得背景資料、判定證據品質、決定合法可行研究路徑、完成交叉實驗、查核負例、產出可採納的結論。研究、計算、程式與驗收不以人／工具能力做人工切割。原工單 scope 和限制不變。

首輪 `28d42251e468` 為 `PARTIAL_EVIDENCE`，**不是** `GIM_EVENT_TO_ALLOCATION_DECISION_READY`：目前G防禦配置假說被原型隱含設成核心優先，I的`event_cap`對整個衛星部位施限而非單一issuer，均需交叉比較/按issuer修正及實際持股/ETF穿透驗證。技術證據已併入原 [REPORT](REPORT.md)，不另保留重複的Coordinator審查檔。

**只有達到原決策驗收、實質不可跨越的合法來源／金錢／權限阻擋（附可選方案），或真正的宿主工具／運行資源限制，才可將工單交回使用者作下一步決策。** 一般的缺資料、原型測試完成、資料品質不佳、策略候選落敗、一次push或`PARTIAL_EVIDENCE`，都應作為同一任務內部checkpoint、保留進度後自主選路續行。若宿主有回合邊界，須將未達驗收的同任務續行狀態與下一段精確動作交回可執行流程，**不可聲稱已有使用者決策點或自動背景執行**；沒有原生續行工具時不得偽造續派回執。禁止單憑最低執行分鐘數認定成功。原`CODEX_INPUT.md`已受理版本不改。

latest_verified_native_turn_id: 01a1b971-8be7-7093-98f5-7f882f66104f

本輪結論為 DECISION_FLOW_VERIFIED_ALPHA_NOT_ESTABLISHED。詳見同一工單報告。
