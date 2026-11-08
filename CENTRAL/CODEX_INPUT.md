# 004 C1｜I半導體政策公告 × QQQ／XLK共同曝險：多年事前登錄配對研究

task_id: us-c1-i-semiconductor-policy-qqq-xlk-overlap-20261109
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
task_type: bounded_i_event_time_etf_overlap_research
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
task_path: RESULTS/us-c1-i-semiconductor-policy-qqq-xlk-overlap-20261109/TASK.md
design_path: RESULTS/us-c1-i-semiconductor-policy-qqq-xlk-overlap-20261109/DESIGN.md
report_path: RESULTS/us-c1-i-semiconductor-policy-qqq-xlk-overlap-20261109/REPORT.md
predecessor_task_id: us-c1-g-core-etf-sleeve-priority-matched-20261109
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
continuation_authorization: COORDINATOR_CONTROLLED_ACTIVE_RESEARCH

- **預計交付**：本單以既有官方首次公開時點的半導體／AI晶片出口政策事件，預先登錄兩種 I 產業/發行人共同曝險限制及反事實對照，在 2017–2025 連續 USD100,000、70%QQQ＋30%既有XLK/XLI/XLU衛星ETF研究帳戶實際完成多年配對；交每年NAV/報酬、CAGR/MDD、成本/換手、現金/總曝險、QQQ/XLK 同向因子與能核的歷史持股穿透、事件首次公告時鐘與交易後材料性、回撤及反彈錯失、同曝險無事件/常態低配/日期placebo比較，判斷I是否產生超出常態產業低配與已知G的增量。不能只交事件覆蓋、短事件窗、檔案或未來工作；若合法時點/ETF成分不足，量化受影響帳戶與經濟不確定性後作可驗收的C1拒絕或來源受限決策。
- **Roadmap 對應**：現行Roadmap v3.0 C1要求預登錄有本質差異的策略機制、2017–2025同帳戶逐年NAV/CAGR/MDD/成本/曝險/反彈損失與保留/淘汰。前案2215759已完成G減碼袖套26組，該機制淘汰；已完成I短窗研究只驗事件時鐘與單公司/SPY風險上限，未驗QQQ/XLK共同曝險在連續多年帳戶的財務增量。本單直接完成C1新的『I公告後控制QQQ/XLK共振』多年消融（含無I、固定低配及日期placebo），或用實際配對與經濟材料性給出不具可識別性的負結論。不能靠下一單、只增CI/coverage或修改Roadmap通過。

## 前案與研究定位
已讀 2215759 原 C11 26組G減碼先後皆已完成，最強衛星先減CAGR17.87%但MDD/後段不支持晉級；已關閉111檔原M完整母體，不重開。最新Roadmap v3.0 C1、Spec、CURRENT_STATUS、DISPATCH_CONTRACT皆已核。已讀此前 `us-gim-cross-sector-blind-audit-20261108`（四事件短窗）、`us-gim-70130-decision-checkpoint-20261108`（I到持倉流程）及主ETF匹配帳本研究。**本案不是重複短窗或G策略調參，而是讓I首次公開政策狀態獨立觸發QQQ/XLK曝險限制，在2017–2025不重置連續帳戶中做反事實驗證。** 既有已驗2025短窗仍是歷史證據，不能冒稱全期I獲利。

## 發布前預先登錄
`RESULTS/us-c1-i-semiconductor-policy-qqq-xlk-overlap-20261109/DESIGN.md` 與 INPUT/TASK/STATE 在同一GitHub發布commit，固定事件列表與來源最早公開時鐘、未知時分一律延至**下一美股交易日**、兩種I約束B(5pp)/C(10pp)、無I A/固定低配U/提前63交易日placebo P、20交易日限制窗、70%QQQ+10%XLK/XLI/XLU基準，並標明相關/穿透未知限制。**研究結果產生前，禁止改任務設計來優化本次2017–2025成績**。2025/01 AI Diffusion 已有短窗研究，原I僅驗證單股減碼，不表示本案有新完整事件樣本外。

## 當張必交實際C1多年研究
1. 先檢核既有合法公開事件源原件及有日期之首次公告，沿既有 `RESULTS/us-gim-cross-sector-blind-audit-20261108/{SAMPLING.md,EVIDENCE.json,REPORT.md,SOURCES.json}`、`RESULTS/us-gim-70130-decision-checkpoint-20261108/REPORT.md` 的原回執；2022 NVDA SEC 8-K、2022/2023 BIS政策、2025 Diffusion／H20／取消執行以DESIGN固定。**時間僅有日期時絕不可推定盤前知道**；保守下一交易日開盤，2025 H20 4/9政府通知是未公開事實，不作4/9交易；2024政策澄清作MONITOR/NO_TRADE，CEG、一般財報做非適用事件控制。只在事前類別與可公開證據滿足時交易，不用已知當年漲跌決定事件入選。
2. **ETF歷史穿透材料性**：核每個事件決策日以前公開之 QQQ/XLK 分別的基金持股文件（SEC N-PORT/N-CSR 或ETF原正式披露）日期/公開時間及NVDA/相關受限制標的權重；算出原70%QQQ+10%XLK 的可觀測合計曝險和B/C減少多少，若存在披露滯後標 stale/unknown 不用後續文件倒灌。若未取得完整穿透，仍可作清楚標 `SECTOR_PROXY_ONLY` 的配對研究，但不能宣稱確認減少NVDA個股風險、正式I Alpha或完全匹配；量化該缺口對研究決策的重要程度。注意QQQ＋XLK是固定基金名義80%不是股票NVDA 80%，不把名義重疊冒稱持股穿透。
3. **相同帳戶的全期新績效**：復用已核美元現金帳與合法ETF調價/開盤代理及舊QQQ/SPY基準hash；2016暖機、2017–2025連續同一USD100000，B/C I 事件日才調XLK→XLI/XLU、到期依原固定規則返回，原核心QQQ70%不動，總股票曝險100%（用整股現金/交割後實現曝險/交易延後獨立揭露）。A無I長抱，U全期固定低配，P日期前置63交易日placebo，同樣費率交易時鐘。所有帳戶同日曆、同價格/費率/股息語意，禁止現金比率差/事後持倉名單影響因果。至少要 A/B/C/U/P 及 QQQ/SPY主結果，0/10/25bps滑價及前後子期/事件年度結果。
4. **本張直接產出數字與決策**：逐年2017–2025每帳NAV及年收益、全期CAGR/MDD/最大修復期、費率/換手/資金/平均曝險、每次事件起/止/持倉變化/退出與20天後反彈錯失，原始 I 時鐘較首次交易日延遲造成多少NAV敏感度（不能以當日不可得新聞模擬正式績效）；至少2個彼此不同之事件年度2022、2023、2025結果，無2024不合法負面事件不得硬加；曝險匹配後與U、P的差別、對產業beta常態低配歸因及現有2025短窗結果偏差，最終三選一 KEEP/REJECT/SOURCE_LIMITED。若可交易歷史持股權重不足，按最高可能風險暴露/ETF持股過期長度做材料性，不可只交「待補」。
5. **保存結果**：`RESULTS/us-c1-i-semiconductor-policy-qqq-xlk-overlap-20261109/REPORT.md`、`METRICS.json`、`SOURCES.json`（含官方 URL／發布時點／讀取與SHA及結果可信度）、必要新程式/相關回歸測試及真CI。新I策略不得靠加碼/選股或短線ETF排行製造CAGR；不得修改曾關閉完整M分支、已失敗CFTC/舊G假說或歷史成果。原始資料若受使用權限制留local並發布受允許的聚合/來源校驗。
6. **決策及回執**：`KEEP_C1_I_ETF_OVERLAP_CONDITIONAL` / `REJECT_C1_I_ETF_OVERLAP` / `C1_I_EVENT_CLOCK_OR_LOOKTHROUGH_LIMITED`。不能只交coverage/流程/短期事件分析，也不能把少數2022–2025事件在2017–2025無事件五年的全期CAGR當作可重複Alpha。C11真原生結案與相關CI SHA都保存；單張Writer停止不暫停整體004，維持 `ACTIVE_C1_COORDINATOR_CONTROLLED`，由總管讀回後才發布下一TASK。

## 執行身分、財務與權限
原C_AIStock_11 thread `01a1ac22-3621-7291-ac3e-3f6bf34c5f8a`；本 GitHub 發布**尚未**原生執行。需使用者在原C11 `do job` 後 fresh核HEAD/INPUT/STATE/TASK/DESIGN SHA及前Writer停止，按既有程序記真RUNNING／native接受／來源。C11唯一repo Writer與唯一同帳戶計算者；最多2位真正可查的獨立唯讀helper，不盲spawn/不雙寫，不拆新TASK。

2016暖機、2017–2025研究、2026 SEALED；USD100000已交割現金、正常70%核心ETF＋30%衛星，不借貸/槓桿/放空，不花錢、無實單/私人憑證/外部權限改變，公開富邦25bps單邊佣金只是可重算情境、Section31及滑價另列，正式SIP及券商實收權益仍UNKNOWN；不修改002/003、正式名單、已關閉日/晚報風控、Champion/FREEZE/LIVE。不讓Allocation/Trading另行獨立擇時、不要將B ETF高頻輪動偷渡為I。
