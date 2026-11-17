# us-historical-database-leadership-selection-longrun-20261117

task_id: us-historical-database-leadership-selection-longrun-20261117
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: f321aad8dc8bcbb7bc98c5a2379ae39aba7b1491
predecessor_task_id: us-quarterly-quality-first-longrun-20261117
predecessor_state_blob_sha: 0c9dbfbf01e587955e0ad551c91ac5b1f61c9f35
predecessor_task_blob_sha: 57f03a035bd4b5fe4cd27750ab47730cb673f0a1
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: d654b0fce5e00d351f120c4460946638b041e0c3
publication_guard_central_state_blob_sha: 0c9dbfbf01e587955e0ad551c91ac5b1f61c9f35
roadmap_reference_sha: 68248ec6349391b9cc7a161151b362b537d424aa
spec_reference_sha: 7060e494191f76ca6f55e71a640c37a8c5f35d91
dispatch_contract_sha: 0f5a25e964af86e2f826a850b86c4fa331501a2f
runtime_mapping_blob_sha: df56e7a803aab99cc4eb3154452b438bf6537434
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: gpt-6.1-sol
observed_main_effort: UNKNOWN
research_window: 2017-2025
holdout: 2026_SEALED
research_budget_twd: 0

- **預計交付**：實際可增量更新的歷史證券／價量權益／申報時鐘／主題資料庫與覆蓋漏斗，修復已證缺口後重算季度Top20→研究Top10；交2024–2025八季及最長可證歷史主線捕捉、同母體選股效果與SPY/QQQ/SMH比較。
- **Roadmap 對應**：004目前C2先選股、每自然季Top20→使用者最終Top10。前案財務映射105、季度可觀察89–94／價格母體約1800–2100，QQQ候選缺席、TSM/ASML財務UNKNOWN及礦業聚集是既有材料性阻塞。本單遵使用者最新database優先與歷史主線驗證要求，直接修資料並交重算選股與績效，非僅加覆蓋數或先調配置。

publication_status: NATIVE_ACCEPTED
status: COMPLETE_D1_D4_EXPLORATORY_RESEARCH_WITH_LIMITATIONS
native_codex_started: true
native_host_status: FINAL_RESPONSE_PENDING
writer: C_AIStock_11
writer_stopped: true
input_blob_sha: d492d4ce2db47634c58aefe6678a8004e70c9447
accepted_input_blob_sha: d492d4ce2db47634c58aefe6678a8004e70c9447
completion_sha: c98ff39587081e2ee10e5b0f63b0bfbeff2f8afe
research_executed: true
ci: SUCCESS
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT

## 目標與最新優先序
使用者2026-11-17明示「派工003 4 長線研究」。004先建立可反覆使用、可增量維護且歷史語義清楚的database，再用已知歷史檢查選股是否漏掉當期主力；仍是每自然季ETF＋個股合計Top20→研究建議Top10→使用者最終選擇，期內候選身份固定。權重／股數可另研究，本單不擴配置、輪動或防禦掃參。研究Top10不冒稱使用者當期選過，也不用未來補填其選擇。

先精確復用us-quarterly-quality-first-longrun-20261117的來源、面板、財務映射與八季表、36季受限舊池和負結果；不得將目前約105財務映射的選擇偏差稱完整市場品質研究。前案主方法八季勝QQQ3/8、SMH2/8；使用者指出礦業過半及AI／半導體缺席，需追完整資料與選擇漏斗，不先宣布只是排名問題。當前約1800–2100個價格合格股票中僅89–94個財務可觀察，覆蓋與品質效果混雜已具材料性。

## D1 歷史資料庫實作與更新
沿004現有合法來源與DATA/local，建立可查詢、可重播、可增量更新的統一schema及實際載入／更新入口；優先修既有資料／映射／缺漏，不重新推倒已可用數據，也不只交下載方案。共用資料只由原C11載入一次，沒有任意全市場100%齊全才能研究的新門檻。
必有：
1. security master：穩定證券／發行人身份、ticker生效區間、交易所、個股/ETF/ADR、上市／退市／更名／併購／分拆及來源；已退市與失敗標的在歷史母體保留。當期存續未知單列，不以今日成分回填。
2. 價格、量、股息／分割等公司行動：原價與調整價語義分開，交易日曆、缺日、carry、停牌、來源截止／hash；有條件時重建整股權益，調整價標籤不能假裝真實股數及股息帳。
3. 財務／申報時鐘：沿SEC等已授權免費來源，擴已存在CIK原件映射並實際補材料性缺口；filed/accepted/period/accession/units/context與首次可用語義分開，修訂保留版本。TTM／單季／YTD不可混比，CFO/CAPEX／營收相容口徑、ADR/20-F/6-K分類與頻率明列；無法核則UNKNOWN，非財務差。只用正FCF不能泛稱完整績優。
4. ETF身份／策略及主題：股票型／槓桿／反向／成立日期、廣泛市場／產業／細主題／共同風險群分開；半導體、AI算力／軟體／電力鏈、金／銀／鈾／材料等可多標籤、具版本／生效時點。當時持股可得才作穿透；只有今日持股不可回填歷史證明去重。
5. 覆蓋與更新：每季度各階段母體數、缺價／缺財務／過期／身份／分類UNKNOWN及原因、來源來源權利／更新日期；可恢復抓取、hash去重、增量更新及失敗回執。用本機手動重播驗更新正常、同資料NOOP、局部缺源不毀已驗資料及恢復接續。不建立新雲端排程、服務、憑證或付費依賴。

D1優先核三個可見異常：QQQ八季候選NOT_IN_PRICE_POOL但有基準報酬的精確排除位置；TSM/ASML八季價有而財務UNKNOWN的真因與可合法補法；SLVP標INTERNATIONAL及同礦業群多ETF的分類／去重差異。這些是診斷樣本，不能只補已知贏家；擴充依歷史母體、客觀流動性／來源可得規則批次處理，配對其他產業、輸家與退市者，報新增分母及選擇偏差。既有SOXX／非股票／槓桿反向等使用者範圍排除保持，QQQ不得因本次研究自行設新排除。

## D2 歷史主線驗證：資料→Top20→Top10
先用2017–2025目標時窗，重點完整檢查2021–2025二十個季度；交付2024–2025八季使用者主表，2017–2025最長可證36季分覆蓋層級呈現。若不足，逐季列實際覆蓋及缺口，較短可證時窗先實算；舊105股36季不得當擴充全市場36季。
每季交同一漏斗：「歷史當期主線／領先群 → 當期database有無 → 品質與可交易資格 → 排名Top20 → Top10取捨 → 下期捕捉／漏失」。事前當期主線用截止前可得價格、群體廣度、可核事件／申報定義；該季事後贏家及未來收益只作診斷標籤，與可交易事前清單分開。過去五年AI／半導體重要是待檢驗假說，不能強制每季都有、用2026／今日受益清單回填，或依後見收益改主題名稱。
分開列「沒在資料庫」、「有資料但品質未通過」、「有資格但排名不足」、「入Top20卻被去重／ETF優先排除」及「有選但下期不賺」；樣本／主題／月份區分，漏失機會不假定可全部賺到。對同風險群的金銀鈾材料聚集作粗群＋細主題交叉；去重不是只刪ticker名稱，不以ETF檔數當真穿透權重。歷史持股不可得時用明示分類代理且交不確定性。

## D3 在修復母體上重算選股效果
先在新結果前固定資料截止、可用時鐘、歷史資格、品質口徑、跨ETF/個股可比排序與同分規則；原方法保留對照。以共同觀察母體交「原覆蓋／擴充覆蓋 × 原排序／有依據的新排序」必要2×2，另以同母體比較品質門檻與分類／去重效果，避免把資料可得篩選叫品質增益。特徵／閾值只用截止前資訊；訓練及時間分段由原C11於看新績效前登記，全部既有歷史曝光如實標示。
ETF優先、同主題排掉所有個股、粗群集中上限都是研究變數，非使用者已採納硬限制。本單對「ETF優先且同主題硬排個股」與「按可比證據競爭、保留ETF＋有增量個股」做必要配對，搭配正確細分類／共同風險群集中診斷；限額若需研究由訓練及分散理由事前登記少量尺度，不強制ETF/股5/5、不強塞半導體、不用將Top20事後換成贏家。若擴資料仍無優勢，沿同單先核可比排序與去重，再做有證據的一層細調，不以首個負值停單，也不全家族無限乘開。

每季ETF＋個股合計Top20，研究Top10最多10且不足如實呈現；每列名稱、代號、類型、主題／共同群、當時品質／成長資料日期及UNKNOWN、分數、入選或排除精確理由；研究清單與使用者最終欄分開留白。先交2024–2025八季，並把最長可證歷史的相同規則選股表、時間／成本結果整合本包，不能只給新schema／覆蓋率後留下一單。

## D4 完整績效與完成標準
資料能支援時以USD100000、當期交割、原公開富邦分項成本／扣繳與既有盤前一批及15實際票完整連續帳，比同口徑SPY／QQQ／SMH、同池等權、ETF-only與原方法；本輪固定季身份，研究持有／退出口徑先登記。權益／未調整股數與價格等不足時，交實際嘗試與缺欄證據、合法代理的可比選股效果／季度含息標籤／成本敏感度，不偽造真實整股帳或把八季平均年化叫完整CAGR。對不能完整會計的母體不停止不相依的database／選股比較。
績效目標仍為004現行選股增益及相對SPY/QQQ/SMH證據，不移植003的75%交易勝率；歷史主線命中也不是收益保證。逐季／逐年、時間區間、CAGR僅可比完整帳、MDD／恢復、淨報酬、集中／換手／成本、缺資料對選優是否翻轉分報。2025Q4退出跨2026仍UNKNOWN，季末估值與實際退出分開，2026不開封湊帳。
整包結案須交實際database／更新重播、可驗覆蓋和三異常根因、歷史主線漏斗、八季Top20→Top10、必要共同母體交互及最強可信選股／完整帳或可核受限結論。D1不是整單完成；不繼承兩輪／12假說停止配額，按D1→D4連續自主推進。負結果保留已試範圍／下一可驗原因，不能將單一門檻失敗說成所有品質無效；新家族不無限擴張。一般修錯／必要測試／核帳／package／source CI及讀回同單做完。中斷保存可恢復位置，未完記PENDING/BLOCKED_SCOPE，不假結案。

## 交付、接手與分工
本單RESULTS保存TASK/STATE、一份REPORT、協定、資料覆蓋／來源manifest、主線漏斗、季度主表、共同母體交互／效果及必要hash。實際原始資料庫、來源快取、巨量面板／帳本／日誌在DATA/local，schema／loader／update／query程式與非敏感結果可入Git；不另散出大量一次性檔。
原C_AIStock_11同thread唯一Writer／資料與帳務計算者；接手前核本機與宿主在途，先同步固定INPUT blob、RUNNING／真受理時間，再長計算。本repo獨立，不讀003/002投資資料／費率／帳本。來源合法性／具體拒絕與UNKNOWN保留，只停受影響操作；可依法使用的獨立來源／映射繼續。2026封存、不付費／增權、不切正式策略／帳本／排程／FREEZE／Champion／LIVE。
| 階段／依賴 | 接球人與範圍 | 驗收 |
|---|---|---|
| D1／受理後 | 原C11，004資料與更新入口 | 實載database、覆蓋／異常根因、重播 |
| D2／可用分區 | 同C11，歷史同母體 | 主線與資料／選擇漏斗 |
| D3/D4／凍結規則 | 同C11，研究工作版本與本單 | 八季名單、交互與可比績效、source／停止 |
reuse_decision: ORIGINAL_C11_ONLY_PENDING_NATIVE_CHECK
spawn_reason: NONE_SHARED_DATABASE_AND_SINGLE_WRITER
work_class_reason: 已具名歷史身份／申報時鐘／資料修復與選股完整帳整合，L3/SOL_HIGH；不暗升原主配置，實際觀測無證據UNKNOWN。
publisher_original_handoff_status: BLOCKED_NATIVE_NO_THREAD_INVOKER
本發布環境沒有原C11 thread喚起／狀態工具，發布不是已受理或開跑；不另開相同Writer。原端do job讀中央固定INPUT按原契約受理。
fix_priority: 必修
fix_reason: 修復已證資料覆蓋偏差並完成季度選股實證
governance_impact: boundary
Roadmap Alignment Gate: PASS_MANUAL。前案已證財務覆蓋、候選與分類限制；本單直接修復並交當前C2季度選股重算／完整帳或可核受限結論，不僅加覆蓋數。必填兩欄各一次位於首個二級標題前；手工核格式／語意，未冒稱本機工具PASS。ci: NOT_RUN_DISPATCH_ONLY。


## 原生受理

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1e8a1-a74a-7b92-97b5-a01844f18a57
accepted_at_utc: 2026-11-17T08:34:16.668623+00:00
前turn 01a1e55f-2644-7cd3-834d-74bf806c17c0 completed已由宿主核對，原C11單線接續。requested SOL_HIGH；當前模型依宿主訊息gpt-6.1-sol，effort UNKNOWN。


## D1–D4整包已算待source CI

保存實際SQLite與更新入口，13季擴充母體、八季160列Top20／75列研究Top10、36季覆蓋分層、9方法及2×2／品質／分類／成本配對。700筆完整效益獨立重算，28筆UNKNOWN保留；1,365筆財報查詢與凍結原解析器一致，來源231版本hash核對。230測試及governance PASS；尚未把本機測試冒稱source CI。主方法對三基準各3/8，NOT_ESTABLISHED；原價／完整權益不足僅交可核代理，不宣稱完整帳CAGR。原Writer繼續source提交／CI／讀回收尾，不另發布新工單。


## 整包最終驗收與Writer釋放

completion_source_sha: c98ff39587081e2ee10e5b0f63b0bfbeff2f8afe
ci_run_id: 44054880143
ci_conclusion: success
local_tests: 230_PASS
delivery_scope: D1_D4_BOUNDED_EXPLORATORY_PACKAGE
source_versions_verified: 231
broad_quarters: 13
historical_cohort_control_quarters: 36
primary_top20_rows: 160
primary_top10_rows: 75
reconciled_complete_effects: 700
unknown_effects_retained: 28
financial_context_parity_checks: 1365
account_prerequisite_attempts: 157
adoption_status: NOT_ESTABLISHED
completed_at_utc: 2026-11-17T09:23:49.365499+00:00

沿原INPUT blob d492d4ce2db47634c58aefe6678a8004e70c9447與同thread，由原C11單線完成database及更新重播、三異常根因、13季主線漏斗、八季主表、2×2及品質／分類／時間／成本配對。source c98ff39的GitHub CI實際230測試與治理步驟均success，回執與URL保存CI_RECEIPT.json；CI不認證來源完整或策略有效。

新主方法八季對SPY／QQQ／SMH各3/8，未證穩定增益，不定版、不升階。已實際核157筆整股連續帳前置欄位，本包原價／股數權益仍不足，交可核代理與缺口，未造CAGR；2025Q4跨2026退出UNKNOWN，2026未解封。2017–2022Q3寬母體、全市場財務、逐日生命週期與first-seen仍未認證，不宣稱全市場DATA_READY。

一般研究、驗收、source推送與讀回皆已做完；本收尾提交後釋放本單Writer，不啟動新研究／不自動派下一單。宿主最後回覆待完成，並未聲稱已觀測native idle。下方或先前PUBLISHED／pending文字為歷史，真實最終狀態以上列欄位及本節為準。
