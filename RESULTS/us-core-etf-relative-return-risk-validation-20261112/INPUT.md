# 固定派工輸入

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

使用者已核准兩專案分工及雙重驗收，指示「OK，go，分別派工下去」。

承接已完成再配置候選及前單閒置資金／季首延續結果；若前單尚未交付由原C11依原範圍保存證據後再銜接本單，不重跑精確帳戶。建立SPY、QQQ、SMH同引擎基準及原004候選，檢驗絕對報酬／同風險報酬兩路徑，至少交完整可比帳戶和明確資格判定，而非只更新門檻。風險匹配方法、研究風險預算、回看期間及現金資產、再平衡和選參流程在新比較前登錄；只用當時資料並對全部臂計成本，未縮放帳戶與風險匹配帳戶同時交。選股／ETF配置、持有／退出、防禦再入和資金效率可按證據自選，不限定現有候選或硬70/30；同帳戶配對看主效應，必要時才交互。2017–2025 USD100000、盤前一批15票與適用交割／真實分項費稅；個人折扣、滑價及歷史適用性未知標情境，不冒稱券商實收。2017–2018設計／暖機、2019–2021研究、2022–2025時間保留檢查，歷史已看不能稱全新OOS；2026不讀。逐年／滾動CAGR、淨終值、回撤／恢復、下行與集中、費用／換手、年度與12／36月淨報酬中位數／正報酬比例均交，交易勝率及中位數按可比樣本另報。每條通過或未通過及資料限制具體量化；沒有優於ETF的主動候選就交ETF基準方案，不為結案硬稱勝出。美元NAV、成本／股息／時鐘／來源與匯率元資料匯出供協調端台幣統整，不讀入003行情／費率／193帳本。

先fresh核原thread、固定INPUT／STATE與us-c2-idle-cash-quarter-carry-20261111，發布不等於原生受理。若舊案RUNNING或狀態不能證實，保留原案，不同時開始本單計算或改寫原中央回執；由同一原Writer在保存前案終態／停止證據後，以本單固定INPUT blob接受並早同步真實回執。舊任務已交付部分精確復用，單一計算者；不新增Writer，不因Roadmap更新自動切換舊已接受配置。常規研究選路、失敗轉向、核帳、必要測試、CI、push和遠端讀回在同TASK完成，不逐checkpoint請使用者批准。正式採納、付費及LIVE仍按既有界線。
