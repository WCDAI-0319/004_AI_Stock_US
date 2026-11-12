# us-c2-etf-core-selection-rotation-20261112

task_id: us-c2-etf-core-selection-rotation-20261112
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: a65cc829339442a217f7faea323f3460a3e15581
predecessor_task_id: us-c2-on-idle-cash-etf-matched-20261112
predecessor_status: SUPERSEDED_BY_USER_DIRECTION
predecessor_input_blob_sha: 3d51c1f97dc1b863cfa4d10eaf689e093e779bef
predecessor_state_blob_sha: 33eb6766d92a9d543f46db71d980558dacbfff9c
predecessor_task_blob_sha: f72e1dd4cc5d1c6e790bc760de9ca6b9240b4b9f
predecessor_native_execution_status: UNKNOWN
last_observed_predecessor_publication_status: NATIVE_ACCEPTED
roadmap_reference_sha: fae14bd87668c245bed297f8b039a9721ca0f141
spec_reference_sha: 16640284b089b68915489c6d18c820f0a9668113
dispatch_contract_sha: 0f5a25e964af86e2f826a850b86c4fa331501a2f
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
research_window: 2017-2025
holdout: 2026_SEALED
research_budget_twd: 0
reuse_decision: ORIGINAL_C11_SINGLE_WRITER_REUSED
roadmap_alignment_publisher_review: PASS_C2_ETF_CORE_FULL_ACCOUNT_SELECTION_ROTATION

publication_status: NATIVE_ACCEPTED
status: DECISION_READY_NEGATIVE
native_codex_started: true
native_routing_status: ORIGINAL_THREAD_DIRECT_RECEIPT
writer: C_AIStock_11
completion_sha: e6732c8455d4d260a65a0c41d6421d177a4555e4
ci: SUCCESS

- **預計交付**：ETF為主體的完整策略與2017–2025連續帳戶，歷史可交易ETF池、篩選方式×續抱／輪動方式交叉比較、淨輪動增益與穩健性、現金／交易成本／風險歸因，以及可採候選或直接ETF替代的具體結論。
- **Roadmap 對應**：現行v3.4 C2美股核心／ETF雙重資格。使用者本輪明確改為ETF主力，先研究選擇與持有機制；前案固定九股ON僅為條件式歷史對照，前案混合池同時改規則之負結果不足以否定ETF。新單直接交ETF主體的完整帳戶及同口徑基準，並非只盤點或繼續修補九股ON。

## 發布者審核及完整範圍

Gate PASS：使用者明確ETF主力方向直接對應既有v3.4美股核心／ETF驗收，本單以完整帳戶檢驗ETF篩選和輪動，保留三事前基準及同風險資格，並非為過關改階段。九股ON降為歷史對照，舊ON現金獨立派工被使用者新方向取代，原INPUT固定保留。固定規格：[INPUT](INPUT.md)，本單狀態：[STATE](STATE.md)，中央入口同身分。以下為完整執行規格，不另造Plan或registry。


## 使用者授權與交接

使用者：「我還是覺得etf應該是主力 且需要有效輪動 有問提的是篩選方式 怎麼可能九個個股紅九年」，並以「Go」授權前一則建議：把ETF篩選方式×續抱／輪動方式做成完整帳戶交叉比較，先找有效選擇機制，再優化閒置資金。故撤回舊ON現金工單作為獨立主線，保留其固定INPUT及歷史記錄；ON現金拆分僅有必要時在本單作診斷，不是本單前置。

剛讀Git中央STATE與同TASK均PUBLISHED_NOT_ADMITTED、writer=null，沒有原生受理記錄；這不證明宿主未在執行。協調端依使用者明確新方向撤回舊派工，並不偽稱已停止宿主。原C11接收時先核原thread／本機與遠端：若舊單已在途，先保存已做結果、在舊TASK／STATE記實際停止及本次轉向，再接本單，不能雙跑或另開Writer；若未啟動，記取消後直接受理本單。原生狀態未確定時只阻擋相衝突的啟動，不阻擋本次固定規格正式發布。

## A：ETF主體與候選資格

第一輪主策略採ETF-only以識別ETF機制；這是本次研究設計，不等於使用者永久禁止個股。個股衛星之後只有證明在ETF主體之上有淨增量才加入，不預配固定比例、不用原九股作主力、不把ON當必須維持的框架。原ON與前案混合方案只精確復用作歷史對照，不能以固定名單證明當年選股能力，也不能無證宣稱九股年年上漲。

按當時可交易資格建立廣泛市場、科技／半導體及其他產業ETF的可追溯母體；候選資格與持倉輪動分開。可先使用前案合法封存12檔建立可跑基線，但不能把12檔當永久硬限制；依歷史上市／終止、流動性、資料及投資類型證據合理擴展，晚成立不得回填。不得依未來報酬或全期資料完整才保留代碼，無法避免的存活／來源偏誤明列。槓桿／反向不混現金多頭主比較，SOXX不納入；不強制2017已有今日熱門主題。候選形成日、可用價格／分配、缺值及被排除原因可重算。來源缺口只限制相關比較，不以補齊全美股ETF歷史為所有研究前置。

## B：先註冊篩選×持有交叉矩陣，再跑完整帳戶

沿同TASK記原碼／資料hash、假說與參數協定後計算，至多3個有區別的篩選機制×3個續抱／輪動機制，最多9個主要設計；重用已有精確設定而非改名。需要比較：
- 篩選：價格動能水準作基線；訊號變化如多期相對強弱／加速度的增量；必要一個風險或持續性修正。具體視窗／權重由原C11按機制與既有負例事前固定，不能看2026或按年選參。風險修正與level/change若同時改變須有配對，不能把低波動或低曝險效果冒稱選擇能力。
- 持有：固定低換手續抱／再平衡基線；排名緩衝或優勢差額才換；必要一個持續確認／趨勢失效機制。輪動不等於每日換股，不能用固定5／10／20天預設勝出。
- 同池無擇時等權／低換手配置、單ETF長抱與前案原ON作對照，SPY／QQQ／SMH事前固定全部報告，不能事後改選較弱基準。

先用一致可執行的分配／風險與現金規則隔離兩軸，再對有支持機制做至多一組必要配置／風險交互。持股數、權重、更新頻率是原C11的研究變數，依少量事前理由決定，不預硬套70/30、3槽或單一ETF。ETF高度重疊時用當時可得相關／共同下跌及直接曝險辨識，成分穿透缺來源保持UNKNOWN。先前0.85相關剔除並非使用者硬限制，不能只照舊三槽重跑後判定所有ETF無效。

## C：證明輪動的增量，而非靠頻繁交易或歷史贏家

決策只用前一已完成session及更早可得資料。輪動觸發先定可計算的優勢／排名緩衝與預估雙向成本條件；若使用預期報酬需有只用過去資料的校準及誤差，不能拿實現未來報酬作篩選依據或宣稱動能分數就是預期收益。比較換入後與原標的繼續持有的5／10／20／60交易日相對表現、不同市場時的失誤率、錯過反彈與大趨勢保留；重疊樣本／依存性明列。這些事件診斷不是可直接加總的策略收益，最終仍看完整連續帳戶。

每個設計交同期間／相同費稅與成交／權益口徑的淨報酬、CAGR／終值、逐年、12／36月滾動中位數／正報酬比例、MDD／恢復／尾部、集中／曝險、換手／實際票與同股去重操作數、成本／滑價、已交割買力／未成交、現金分解和ETF貢獻。選擇×持有的主效應與交互並列，防止單點調參。顯示淨輪動增益及摩擦損益兩平成本；直接長抱或低換手方案勝出時如實保留，不強行追求輪動頻率。

## D：穩健性、現金與完整交付

按v3.4原始報酬優勢／同風險核心優勢兩路分開驗收，不能用低回撤自稱報酬贏SMH。事前風險方法／預算沿前案作可比基線，有新研究預算須在看新結果前寫理由，使用者尚未正式選定硬風險值。資料已反覆看過，不稱全新OOS；用時間先後分段／只用過往的滾動選擇，與固定全期結果分列，保留成本／持有期／相鄰參數敏感度及負例，避免事後挑全期唯一winner。不可按每年最佳拼接NAV。

ETF主體建立後，現金拆成防禦預算、無合格機會、已交割可用、在途／預留、整股／未成交等同時鐘欄位；只對證據顯示有材料性的可用現金試必要改進，不能優先回到九股ON無限補位。不強制滿倉；停泊ETF的價差、費稅、分配扣稅、出場交割及再進場延遲都實算。

完整結案須交最強可信ETF主體帳戶及規則、所有主設計／淘汰原因、三固定基準原始及同風險表、與九股ON差距、資料與選樣限制、下一步採用或負結論；不能以覆蓋率、測試數、CI或單一局部訊號結果替代完整帳戶。遇單機制失敗，在同單自行沿已登錄矩陣續做，普通checkpoint不等一般Go；不無限掃參找必勝。個股衛星不是必交前置，ETF未驗收前不加原九股掩蓋問題。

## 執行、範圍與驗收

2016暖機、2017–2025 USD100000已交割現金起始且全額連續複利；2026封存。盤前一次一批、每日15實際票、適用T+3／T+2／T+1與已確認買力、004自身富邦分項費用／最低費／監管費／滑價／商品費／股息扣繳代理標示不變。去重僅操作統計，不漏算逐票成本；003取消票數研究不自動移植。主策略不借款／放空，不預支未成交賣款；調整價代理與實際股息不可重算兩次。合法來源、PIT／上市資格、原始與還原價差、容量及權益材料性按信任政策；探索能做先做，未知不填零。0050、台股行情／費率／原策略及跨repo現金不當004輸入。

原C11唯一Writer／共享帳戶計算者。重用原thread，宿主讀取／啟動工具不可用時維持BLOCKED_NATIVE，不盲spawn或冒稱RUNNING。讀回固定INPUT blob後記真實受理及requested／observed配置。新程式及有限計算用獨立工作版本；原已完成結果精確復用、原INPUT／FREEZE／正式配置不倒改。新研究保存逐日候選、排名、持倉、訂單／成交、現金、NAV及來源hash；測試檢查篩選與持有配對、公平風險／成本、缺資料與上市前拒絕、PIT、槽位／買力、現金與交割守恆、反覆觸發及不漏費；完成必要核帳／測試、來源CI、推送及遠端讀回。資料／研究負結論與CI各自驗收。禁止付費、券商、LIVE、Library／排程修改、正式Champion／FREEZE及002／003寫入。

| 工作包／依賴 | 接球與配置 | 交付 |
|---|---|---|
| 交接、復用與ETF池／協定 | 原C11，L3 SOL_HIGH | 舊單處置真回執、母體資格、矩陣與hash |
| 篩選×持有完整帳戶，依賴協定 | 同C11唯一計算者 | 最多9主設計與公平對照、效應及交互 |
| 輪動與現金診斷／穩健性，依賴主帳 | 同C11 | 成本後增量、錯誤／重入與分段壓力 |
| 驗收與交付，依賴前項 | 同C11 | 候選或負結論、三基準表、來源CI及遠端讀回 |

建議單線：共用資料、同一帳務與順序依賴，避免多Writer並算。獨立唯讀review如有需要，依原契約明確範圍，不能另立計算Writer。預估tokens／牆鐘UNKNOWN。新設計若超出本次有界矩陣，原C11按既有runtime分類在同TASK記錄理由與配置，不自動升級本輪或請求L6。

## 發布回執

僅正式發布，尚無原C11原生受理；無法從PUBLISHED_NOT_ADMITTED推定宿主idle。依本單交接條款先處置舊scope再接新單。原thread唯一Writer不變，observed配置UNKNOWN。完成後在本TASK追加真實證據。

## Original native admission and bounded calculation protocol

Original sole Writer C_AIStock_11 admitted fixed INPUT blob3a8f5f9d3e291005916223c78d3846ece7b12541 atHEADfc59cf7. Native thread01a1ac22-3621-7291-ac3e-3f6bf34c5f8a, turn01a1cee8-3bb2-79a0-981c-8eab71592643, user receiptmsg_01a1cee8-3d37-7bb2-b46d-d603172d308e,2026-11-12T08:38:08.585Z. Old ON-cash task verified not started and cancelled in its own TASK/STATE. Original C11 reused as sole calculator/Writer. Requested SOL_HIGH/gpt-6.1-sol/high retained, observed UNKNOWN.

Protocol before performance calculation, no separate plan/registry. Use existing execution, TDD and verification procedures in this same TASK.

- Economic category source set21: original12 equity ETFs plus real estateXLRE, communicationXLC, small-capIWM, developedEFA, emergingEEM, TreasuryBIL/IEF/TLT, goldGLD. No SOXX, leverage/inverse, duplicateSPY/VOO or QQQ/QQQM. This is a finite source-category sample, not complete historical ETF listings or closure coverage. Identity/inception evidence from issuers; current product metadata only, no2026 performance input. XLC cannot exist before2018-06-19 and source starts2018-06-21. XLRE misses2016-01-25/02-16 in the archive; retain it after252 valid consecutive past sessions, do not reject its entire history. No full-period completeness selection. Unknown missing held prices stop only the affected account; no invented fills/quotes.
- Daily admission uses prior252 consecutive observed closes, prior close>=USD5 and prior20 average close*volume>=USD10m. Signal candidates also require positive126-session return and prior close above200MA. Signals use only completed sessions; no lookahead. Asset names enter as their history becomes eligible; liquidity changes affect membership.
- Nine main designs,3 selectors x3 holding rules. L=126-session return. C=.5*R126+.5*R63+.25*(R21-R63/3), a multi-horizon/change score, not predicted return. P=R126 times the fraction of positive21-session returns during the last63 completed sessions, a persistence adjustment without changing target exposure. No fitted score weights or expected-return claims.
- Common allocation uses at most2 selected ETFs, each half of G; two leaders chosen to test concentration versus a broad equal-weight control without importing old three-slot or0.85 exclusion rules. G stays the prior SPY200MA path1/.5 across all nine; no borrowing. Unused opportunity slots stay cash. Correlation is diagnosed, not an entry veto. Volatility matching for every design/benchmark uses the same prior63-session12% target method with actual trading/costs; MDD25% research budget unchanged. Raw and matched results separate.
- Q holds selected ETFs between quarter-first-session reviews; monthly sizing only for G changes is disabled by passing its explicit calendar, so holdings drift, not daily constant-weight churn. All designs exit lost historical trading qualification; Q does not exit merely on a negative score between reviews.
- B reviews monthly: keep ranks1-4, replace only an incumbent outside rank4 when a challenger leads by at least max(.05,4*estimated roundtrip friction), and fill vacancies. Roundtrip friction uses the scenario's two commissions+two slips, score gap is a conservative hurdle, not calibrated expected profit. B exits candidates no longer positive/trending at its monthly review.
- T reviews weekly with two consecutive top2 weekly confirmations, the same score/cost hurdle before replacement, and exits after five consecutive completed closes below200MA. It holds trends between these events. These are the three holding mechanisms; no daily forced rotation.
- Same-pool annual equal-weight no timing plus same-G annual equal-weight controls. Original ON and SPY/QQQ/SMH raw/12v source accounts reused byte-exact with source SHA verification. No new stock satellites.
- All main designs/controls run the prior five fee/slippage/capacity scenarios. Adjacent robustness, separate from the nine primary designs: L_Q monthly and half-year calendars, L_B gap.03/.07, at25c10s and50c10s, both raw/12v. These four diagnostics do not replace the registered matrix or authorize a new main design sweep.
- Past-only annual meta-selection: defaultL_Q in2017-18; each later year select the best prior two calendar years CAGR among the nine with historical MDD<=25%, otherwise the least drawdown design. Copy the chosen shadow's prior-day actual weights into a new traded continuous account, pay switching costs, no stitched annual winner NAV. All five scenarios, raw/12v.
- Report selection/holding main effects and their interaction, annual and12/36-month rolling, net PNL/fees, actual tickets and deduplicated symbol-days, tail/concentration, ETF contributions, correlations/co-decline, and raw/matched gaps to all three fixed ETFs. Preregistered primary qualification requires full and19-21/22-25 dominance plus budget under25c10s/50c10s; raw path strictly beats all three within budget. Existing history is exposed, no newOOS claim.
- Record each replacement signal and actual fills. Diagnose retained-old versus new ETF after5/10/20/60 sessions, both gross and hypothetical same-cost roundtrip. Ex-post forward returns are diagnostic only, overlap/dependence and incomplete end windows remain explicit. Report trend capture and failed rotations, not sum event returns into portfolio performance. Friction break-even is paired-account log benefit before direct modeled trading friction divided by normalized incremental notional, locally linear, not a claim of an independently replayed exact breakeven tariff.
- Cash uses the prior audited observer's separate bank-available, submission reserve, and end cash/pending clocks. Only if the best2017-21 main design has vacancy cash amount-days/NAV amount-days>5%, permit one BIL vacant-slot interaction at the existing risk cap; otherwise quantify nonmateriality and do not launch cash repair. Do not sweep defense or use unexecuted/unsettled sale proceeds.
- Complete saved-ledger and causal signal reconstruction, actual-cost and old-source identity audits, tests, one read-only final review per applicable skill, exact commit CI and remote readback, then close this same task. No next task, governance/spec goal change, paid source, LIVE,2026 or cross-repo writes.

## Execution checkpoint and review reuse

First matrix completed but is rejected because a weekly confirmation review could remove an incumbent after one below-trend close, bypassing the registered five-close exit. Added a reproducing test, observed RED, retained incumbent measured scores independent of entry qualification, test GREEN. It may still be replaced by a confirmed superior challenger as registered. Rejected outputs retained in ignored pre-confirmation-fix; no strategy parameter changed. Full final run follows. Cash materiality selection is fixed to25c10s2017-21, not the loop's final capacity scenario.

Native agent inventory shows original root running and /root/review_dynamic_pool_cash completed with prior read-only review saved. Reuse that exact L3/SOL_HIGH/gpt-6.1-sol/high reviewer via followup_task; same004 read scope and no Writer/calculator authority. No new agent. Request final code/requirements review of this task only; observed model/effort remains UNKNOWN.

## Final computation and local acceptance checkpoint

Final176 accounts398112 account-days, max15 tickets;101790 candidate-days reconstructed;33576 causal risk decisions and35 annual meta selections. Saved-ledger, missing quote, cash/pending/position conservation and all398112 USD rows reconcile. All136 unrelated accounts unchanged by the confirmation fix. Reviewer completed one read-only pass; friction breakeven output, honest rebound labeling and missing-quote full-exit guard were corrected. No account changed while completing diagnostics. Full suite183 PASS; governance PASS.

All9 primary designs and walkforward fail v3.4 qualification. Best raw primaryL_Q10.94%/-25.65%, best12v primaryP_Q8.44%/-18.40%; direct rawSPY14.88%,QQQ20.76%,SMH30.18%, matchedSMH13.16%/-17.23%. Monthly/half-year and buffer adjacent diagnostics retained separately. Cash materiality0.6807% did not trigger the registered additional experiment; no ON-cash restart. See REPORT, DETAIL_TABLES, DIAGNOSTICS, REVIEW and VERIFICATION. Writer continues only commit/push/exact CI/readback/closure.

## Final acceptance and original Writer stop

writer_stopped: true
research_executed: true
ci_head_sha: e6732c8455d4d260a65a0c41d6421d177a4555e4
ci_run_id: 43188565831
completed_at_utc: 2026-11-12T09:07:41Z
decision_gate: C2_NO_ROBUST_ETF_ROTATION_ADVANTAGE

Research commit e6732c8 pushed and fetched. GitHub Actions43188565831 SUCCESS for this exact SHA; job131081820711 unittest and governance steps SUCCESS. All public metric, event, friction and meta decision byte hashes match the fetched remote.176 accounts398112days,183 local tests and complete causal/account/export audits PASS. All9 main designs and walkforward remain negative under both qualification paths. No cash branch triggered, old independent ON-cash task stayed cancelled and not started. Preserve ETF primary direction and directETF alternatives, do not promote ON or declare an ETF universe complete. Original C11 stopped this task; no C3 promotion,FREEZE,Champion,LIVE,next task or2026 validation. Source/data-cost limitations remain inREPORT.
