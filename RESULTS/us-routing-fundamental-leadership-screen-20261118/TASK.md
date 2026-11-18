# us-routing-fundamental-leadership-screen-20261118

task_id: us-routing-fundamental-leadership-screen-20261118
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 966f026903fd0802d6b1464568cd24666acbf1ef
predecessor_task_id: us-historical-database-leadership-selection-longrun-20261117
predecessor_state_blob_sha: b5b63abefd7f7d9ab69eb6bff9cb274846de3cce
predecessor_task_blob_sha: d45f07a246ee13f06f5889077de5355ae3a0f6c4
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: d492d4ce2db47634c58aefe6678a8004e70c9447
publication_guard_central_state_blob_sha: b5b63abefd7f7d9ab69eb6bff9cb274846de3cce
roadmap_reference_sha: 68248ec6349391b9cc7a161151b362b537d424aa
research_roadmap_reference_sha: c076fdfa41d5c037dd7e56de0d582120a47c59d1
spec_reference_sha: 7060e494191f76ca6f55e71a640c37a8c5f35d91
dispatch_contract_sha: 0f5a25e964af86e2f826a850b86c4fa331501a2f
runtime_mapping_blob_sha: df56e7a803aab99cc4eb3154452b438bf6537434
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: gpt-6.2-sol
observed_main_effort: UNKNOWN
research_window: 2017-2025
holdout: 2026_SEALED
research_budget_twd: 0

- **預計交付**：驗收 6.2 routing 映射，交全市場營運改善及同業聚集漏斗、八季 Top20→研究 Top10、同母體費後比較與連續帳或可核缺口。
- **Roadmap 對應**：承接 C2 先選股與自然季 Top20→使用者選擇。前案資料庫已可增量更新，但財務覆蓋偏窄且純動能無穩定優勢。本單直接實算由營運證據到季度選股、相對基準效益與帳務。

publication_status: NATIVE_ACCEPTED
status: COMPLETE_RESEARCH_WITH_NATIVE_AND_ACCOUNT_LIMITATIONS
native_codex_started: true
native_host_status: FINAL_RESPONSE_PENDING
writer: C_AIStock_11
writer_stopped: true
input_blob_sha: 35f089f7ec32e80a22a53f7145b9eb0d39216091
accepted_input_blob_sha: 35f089f7ec32e80a22a53f7145b9eb0d39216091
completion_sha: ee01d5c7477715e6b7e780f0d8a644f79da4b224
research_executed: true
ci: SUCCESS
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT

## 第 1 項｜AI Routing 修正（接單後優先）

1. 先驗現有入口是否真的能把指定的 model／effort 傳到宿主，並從原生回執確認實際啟動配置。優先用已知正解的同一份唯讀 L3 案例，在相同輸入與 high 下比較 6.1、6.2 Sol 的驗收結果、耗時與可觀測用量。先核有無既有相容 Agent，再沿原契約實作驗證。缺宿主證據的欄位記 UNKNOWN；無法喚起的分支記 BLOCKED_NATIVE 與原因，勿把離線解析／已請求寫成已啟動。
2. 驗證後以本 repo `CENTRAL/AI_RUNTIME_LEVELS.json` 為單一映射來源，保留 L1＝`gpt-6-luna` medium、L2＝`gpt-6.1-terra` medium，將 L3／L4／L5 各改用 `gpt-6.2-sol` high／xhigh／max；L6 設 `gpt-6.2-astra` xhigh 且維持封印，配置修正本身不授權呼叫 L6。以新 profile 身分或等效相容機制留存舊 profile 語義，核對 L1–L6 解析、舊快照接續、L6 禁自動啟用及現有工具入口；只改有必要的映射、工具與文件。若某型號／effort 暫不可驗，受影響路由沿已知可用配置，留實際差異與接續方式；不得開未受驗的自動派工旗標。
3. 本工單的受理配置以發布時現行映射為準，原執行緒接手後先推送固定 INPUT blob、RUNNING 與接受回執。修正後新版只適用後續新工單，已受理工單依原快照；不靜默換模型、不付費或增權。Routing 成果保存前後映射版本、相容性檢查與原生驗證狀態。若宿主驗證卡住，完成可做的本地檢查後，直接以既有受理配置續做本單研究；不另等 GO。

## 第 2 項｜用全市場的營運證據找主線，回測選股效果

沿前案 [REPORT](../us-historical-database-leadership-selection-longrun-20261117/REPORT.md) 的資料庫、當期候選與原 126 日動能。以歷史時點可投資的廣泛股票母體為目標，逐季披露實際覆蓋；前案八季約 1,783～2,130 檔價量合格，但僅 91～97 檔財務可觀察。先補對比較有影響的免費可追溯來源，產出在現有證據能支持的結果，區分沒資料和被規則淘汰。

1. **先找全市場營運改善。**每季固定前一季最後交易日資料截止，依申報／公開時鐘建立公司當期波動、流動性、估值、營運改善與相對強弱特徵。從已公開的分部／產品營收、毛利、訂單或積壓訂單轉營收取證，比較趨勢與相對同業，先訂標準再看八季結果。財務口徑、公司可比範圍、新上市暖機與臨床階段分開；資料未知不填零，另列候選觀察。只有公司資料而無業務拆分時，限制為公司層診斷。
2. **再看改善有沒有聚集。**按當時公開業務／產品證據歸到可重現的業務群，同一公司可多標籤、入選組合只算一次。用各群通過營運與市場確認的比例、全市場通過率、公司數與資料覆蓋判斷是否形成主線；小樣本、單一龍頭或單次事件另列個股機會，不把它判作全產業主線。沒有用戶指定主題白名單、主題加分、預留名額或必選股；AI／半導體、減重藥、抗癌藥、電力／資料中心與太空，以及 QQQ／SMH／SPCX／LLY／ETN，只在結果凍結後作解釋與覆蓋檢查。SPCX 2026 上市，不塞回 2024–2025；證券身分按有效日期及發行人核對。QQQ／SMH 可作基準；若列入 ETF 競選池，與其他 ETF 同規則並保留與個股的重疊診斷。
3. **同母體比較再交季度表。**用 2024–2025 八季先凍結假說及計分，再做「營運改善有／無 × 市場確認有／無」，另列既有純動能及估值過濾的增量；主線判斷與群內選股的影響各有對照。主表仍是每季 Top20 → 研究 Top10 → 使用者最終名單留白，公布候選、業務證據及時點、得分、排名／排除原因、群體分母與覆蓋，並列下一季度費後收益、回撤、集中與換手及 SPY／QQQ／SMH。結果同樣可能選出其他產業；命中今天看好的股票不當成功指標。
4. **把名單接回連續帳。**優先核補八季固定名單及三基準共 54 個不同代號的原價／拆股／現金股息，分列調整價與正式權益。可核資料以同一 10 萬美元起始帳、歷史交割及既有成本規則驗完整連續帳，與固定名單結果對照。並以當期廣泛母體規則補財報，避免只補榜上股票。仍缺原價／權益時，完成可重播的同口徑代理比較與逐欄缺口，未能重建的完整帳 CAGR 保留 UNKNOWN。2025Q4 跨入 2026 的退出不解封。兩部分同單連續實作、核對與既有 CI，局部缺料不截停不相依的研究。

## 接球與驗收

由原 C_AIStock_11 在原執行緒單線承接，此批計算及共用面板／原始資料由同一 Writer 持有。接手前核是否已有同範圍工作、宿主回執與固定版本。一般階段檢查留同 TASK，依工作包持續至完整驗收。範圍為本 repo 的 routing 及新研究程式／報告；策略正式採納、Champion、FREEZE、LIVE、紙上帳本／排程與跨 repo 寫入不在本單範圍。原始數據與私有回執留既有本地路徑。中央 INPUT／STATE 指向本研究工單；保留前案 RESULTS 回執。

reuse_decision: ORIGINAL_WRITER_ONLY_PENDING_NATIVE_CHECK
fix_priority: 必修
fix_reason: 使用者明示先修 routing，再接續已討論的長線研究
governance_impact: boundary
work_class_reason: 模型路由相容性與簿帳／研究整合屬 L3；後續子工作按實際需要分級，不隱性升級
Roadmap Alignment Gate: PASS_MANUAL。已核對前案結案、現行研究階段與待驗缺口，交付可直接驗證本階段問題；固定 INPUT 與 TASK 一致。僅發布文件，未跑素材計算或研究 CI。


## 原生受理

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1ee64-7be1-7fc2-9c44-83f70070b830
accepted_at_utc: 2026-11-18T11:23:23.986546+00:00

宿主讀回本回合 inProgress、前一回合 01a1e8a1-a74a-7b92-97b5-a01844f18a57 completed。本回合開啟時的正式宿主指示報明 gpt-6.2-sol，effort UNKNOWN。發布請求仍保存 SOL_HIGH／6.1／high，兩者差異明列，未由本工單發起模型切換。


## 研究及本機驗收

2,106 份財報原件，八季可比率 59.7%–66.3%，160 列 Top20、80 列 Top10。360 筆可算效益獨立重核，24 筆 2025Q4 跨年未知，128 筆前案及基準配對一致。主要次季開盤口徑勝同母體動能 5/7，勝三基準各 2/7；市場確認未改八季名單。原固定 54 代號未調整日線皆有測試樣本；加新選股共 119 代號，完整帳股數／價格口徑／權益未齊，CAGR UNKNOWN。L3–L6 的 6.2 映射先保存待驗，實際推理及完整試驗未通過，既有可用路徑照前案。234 項本機測試及治理檢查通過。GitHub source CI 待驗。


## 最終驗收與 Writer 釋放

completion_source_sha: ee01d5c7477715e6b7e780f0d8a644f79da4b224
ci_run_id: 44298961254
ci_conclusion: success
local_tests: 234_PASS
financial_originals_verified: 2106
research_quarters_delivered: 8
full_effects_reconciled: 360
unknown_effects_preserved: 24
raw_price_eval_symbols: 119
routing_upgrade_status: BLOCKED_NATIVE_ACTUAL_CONFIGURATION_UNOBSERVED
verified_broad_business_clusters: UNKNOWN
valuation_increment: UNKNOWN
complete_account_cagr: UNKNOWN
adoption_status: NOT_ESTABLISHED
completed_at_utc: 2026-11-18T11:56:04.678054+00:00

原 C11 同線完成固定 INPUT 的可驗研究與驗收。6.1／6.2 原生比較有請求與終態，兩分支題目皆漏跨方法基準計數，未證實實際高推理配置；舊映射承接，6.2 登記待驗，L6 維持封印。歷史營運資料、八季名單、分類與權益缺欄、384 筆費後效果／未知全部保留。次季開盤口徑主方法比同母體動能勝 5/7、比 SPY／QQQ／SMH 各勝 2/7，無定版依據。2026 持續封存。

此收尾提交後釋放本任務 Writer。宿主最後回覆待完成；未觀測 idle。
