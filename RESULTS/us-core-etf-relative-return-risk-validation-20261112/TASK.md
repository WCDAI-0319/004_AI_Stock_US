# 004 美股核心：ETF相對報酬與風險雙重驗收

task_id: us-core-etf-relative-return-risk-validation-20261112
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: d9c7662461117eb1bca7561b427069fa08a13496
predecessor_task_id: us-c2-idle-cash-quarter-carry-20261111
predecessor_execution_status: UNKNOWN_NATIVE
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
reuse_decision: ORIGINAL_WRITER_ONLY_PENDING_NATIVE_PREDECESSOR_CHECK
research_budget_twd: 0
research_window: 2017-2025
holdout: 2026_SEALED
roadmap_alignment_publisher_review: PASS_USER_APPROVED_ROLE_AND_ACCEPTANCE_UPDATE

status: DECISION_READY_NEGATIVE

- 預計交付：SPY／QQQ／SMH與004候選同成本完整帳戶、同風險與原始報酬雙表、跨時段及成本穩健性、資格判定及標準化績效匯出。
- Roadmap 對應：004 v3.4 C2美股核心與ETF雙重驗收，直接交可比較帳戶、實質差距與採用建議；不只交資料／治理檢查。

## 範圍及驗收

承接已完成再配置候選及前單閒置資金／季首延續結果；若前單尚未交付由原C11依原範圍保存證據後再銜接本單，不重跑精確帳戶。建立SPY、QQQ、SMH同引擎基準及原004候選，檢驗絕對報酬／同風險報酬兩路徑，至少交完整可比帳戶和明確資格判定，而非只更新門檻。風險匹配方法、研究風險預算、回看期間及現金資產、再平衡和選參流程在新比較前登錄；只用當時資料並對全部臂計成本，未縮放帳戶與風險匹配帳戶同時交。選股／ETF配置、持有／退出、防禦再入和資金效率可按證據自選，不限定現有候選或硬70/30；同帳戶配對看主效應，必要時才交互。2017–2025 USD100000、盤前一批15票與適用交割／真實分項費稅；個人折扣、滑價及歷史適用性未知標情境，不冒稱券商實收。2017–2018設計／暖機、2019–2021研究、2022–2025時間保留檢查，歷史已看不能稱全新OOS；2026不讀。逐年／滾動CAGR、淨終值、回撤／恢復、下行與集中、費用／換手、年度與12／36月淨報酬中位數／正報酬比例均交，交易勝率及中位數按可比樣本另報。每條通過或未通過及資料限制具體量化；沒有優於ETF的主動候選就交ETF基準方案，不為結案硬稱勝出。美元NAV、成本／股息／時鐘／來源與匯率元資料匯出供協調端台幣統整，不讀入003行情／費率／193帳本。

## 2026-11-12 現行方向：美股核心與ETF雙重驗收（v3.4）

使用者已核准003／193作進攻基準、004研究較穩定的美股核心，並授權分別派工。本節覆蓋下方v3.3「SMH唯一升階」及>50%CAGR作主線要求；舊終態、舊已發布INPUT及已受理快照仍沿當時範圍，不能倒改其結論。004目前仍在C2探索；尚未達門檻或正式定版。

基準事前固定為SPY（不再重複加入同指數VOO）、QQQ、SMH，均同期間／成本／權息／成交引擎完整帳戶。每次全部報告，不看完結果挑基準；SOXX不納入。50%只留進攻雄心歷史參考，不作核心策略硬門檻。核心不限ETF，個股可在證據支持時加入，避免退回固定比例或先選現今贏家。

C2有兩種明確且分開標記的C3準備資格：
- 報酬優勢：同口徑淨CAGR嚴格超過三基準最高值，且在事前登錄的可接受風險預算內；公布逐年／時間保留／滾動、成本及容量敏感度，不保證每年必勝。
- 核心配置優勢：候選與三基準各自用事前、僅過去資料可得的同一風險標準校準，候選在同風險下淨報酬優於三者；同時揭露未縮放的原始CAGR差、最大回撤、尾部及回復時間。不能用事後全期波動／最大回撤倒推最佳槓桿，也不能把低風險比較勝出寫成絕對報酬超過SMH。風險匹配本身也要可交易、計費，現金收益有來源；無槓桿現金多頭作主比較。硬風險數值尚無使用者指定，由C11在看新結果前登錄研究預算及理由，必要時交少量預設前緣供協調端決策。

勝率及單筆中位數作交易品質附表；ETF長持無足夠已平倉筆數時，不用其交易勝率冒充風險優勢。共同比較年度及12／36月滾動含息淨報酬中位數、正報酬比例、回撤、恢復及壓力時共同下跌。不存在合格主動增益時，明確交直接持有ETF的方案及差距，不以無限調參取代結論。

2016暖機，2017–2025 USD100000連續現金帳戶；盤前一批、每天15實際票、當期交割及已確認買力、真實分項費稅／公開費率情境、資料／PIT／容量限制不變。2026封存，不付費、不自動Champion/LIVE。跨幣別比較匯出美元NAV、報酬和費用元資料，協調端另依可信匯率統一台幣再與0050／193比；004不讀入003台股原始資料、成本或策略。台股資料僅在各自repo計算，兩地不共享Writer、現金或原生回執。

接續工單：[us-core-etf-relative-return-risk-validation-20261112](TASK.md)。原C11核舊工單真狀態後沿原回執完成／停止並銜接，不原地改寫舊INPUT，不重開Writer；現有精確帳戶直接復用，只重算口徑所需差異。


## 原Writer接續與復用

先fresh核原thread、固定INPUT／STATE與us-c2-idle-cash-quarter-carry-20261111，發布不等於原生受理。若舊案RUNNING或狀態不能證實，保留原案，不同時開始本單計算或改寫原中央回執；由同一原Writer在保存前案終態／停止證據後，以本單固定INPUT blob接受並早同步真實回執。舊任務已交付部分精確復用，單一計算者；不新增Writer，不因Roadmap更新自動切換舊已接受配置。常規研究選路、失敗轉向、核帳、必要測試、CI、push和遠端讀回在同TASK完成，不逐checkpoint請使用者批准。正式採納、付費及LIVE仍按既有界線。

## 工作包與交付證據

| 工作包 | 負責 | 範圍／依賴 | 驗收 |
|---|---|---|---|
| 原生受理與復用 | 原C_AIStock_11，L3/SOL_HIGH | 原thread與前案固定輸入，先核真狀態 | 原接受blob、實際thread／turn、前案保存及停止證據 |
| 帳戶與材料性 | 同一Writer及共享計算者 | 僅本repo合法資料、成本及新研究身份 | 相同基準／候選核帳、差異和限制，不重算精確成果 |
| 比較與結案 | 同一Writer | 依完整帳戶證據，必要測試及CI | 報告、設定／來源／輸出hash、逐年及滾動表、source SHA與遠端讀回 |

建議單線，避免共享資料重讀及帳務衝突；原runtime mapping來源CENTRAL/AI_RUNTIME_LEVELS.json，請求L3 Sol high，實際模型及tokens UNKNOWN，受理者按當時映射保存快照。宿主原thread無可用原生followup工具，協調端只能發布，不能宣稱已啟動。研究零新增費用；本單不動正式模型／紙上帳本／排程／LIVE。fix_priority: 必修；fix_reason: 落實本回合核准目標與驗收；governance_impact: 新方向接續，不熱改已發布或已受理工作。


## 2026-11-12 接續優先序澄清

使用者本回合：「之前有未受理派工？還需要嗎 roadmap都調整了」，接續前回合核准新分工並分別派工。協調端據此撤回已被取代的獨立待辦，避免重複研究。

前案 us-c2-idle-cash-quarter-carry-20261111 的獨立派工指示已撤回並由本單取代。前案檢查只防止在途雙寫，不要求前案先完成回測。未開始則直接記取消並接本單；已執行則原Writer保存後停止並核實回執。成本／資料／帳戶的可用精確成果直接復用，季首延續不是必要前置，策略選路依ETF雙重驗收而定。固定INPUT保留，本次較新使用者優先序留TASK；不重開Writer、不偽造原生停止。

## 原 C11 受理

accepted_input_blob_sha: 7a916a55da13bca3155390373bac9686fc39149e
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1ce0c-2264-7191-9153-3dd1f504f1c5
native_receipt_item_id: msg_01a1ce0c-2758-7811-83dd-ed5b8292ff35
writer: C_AIStock_11
writer_stopped: true

舊案核實未執行並取消，本單為唯一計算方向。

## 結案

research_executed: true
ci: SUCCESS
decision_gate: C2_NO_ROBUST_ACTIVE_ADVANTAGE_ETF_OPTIONS_DELIVERED
completion_sha: e46ee9e79a80e9b20a9246f9b545bd3ff6a6442b
ci_head_sha: e46ee9e79a80e9b20a9246f9b545bd3ff6a6442b
ci_run_id: 43156969474
evidence_scope: RETROSPECTIVE_CONDITIONAL_EXPLORATORY_PROXY
accounts: 60
account_days: 135720
risk_decisions: 7070
local_tests: 163_PASS
report_blob_sha: 15137cdbdbe78256253ad630c63cf7616b43745b
metrics_blob_sha: a0df092a7f7c5d28e1ee6f9961d0c68ba77d6dee
sources_blob_sha: 9f6fb13585c1078fc5d4d58d5f969b95efd82fb9
audit_blob_sha: 661c9507dec1afae552f9eb63be78c47a5eda06c
metrics_sha256: b5632e3eab59871e8982e881042acc76aa5483677a40ff3b4603b568becd1e23
local_ledgers_sha256: dc9cc83c9fc4a82588d8569cd2d7606a9e1e18ff83cc3e4ad07a388d4bb9f575
usd_export_sha256: acaaafa52b7f4b10035aedcaaf08b96c4d72e184a2c3fa79862893c8691c1cec

v3.4 雙重驗收完成，兩條主動資格均未通過。原始 ON 年化23.74%低於SMH30.18%；12%目標波動主情境13.90%高於ETF，但50bps佣金及2019–2021／2022–2025檢查未通過。60組帳戶、美元匯出及精確CI通過，原C11停止本單寫入，2026封存。 [報告](REPORT.md) · [CI](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/43156969474)
