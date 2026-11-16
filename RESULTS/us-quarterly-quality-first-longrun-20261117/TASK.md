# us-quarterly-quality-first-longrun-20261117

task_id: us-quarterly-quality-first-longrun-20261117
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: fa2c444592169aebae459cc2c7fa9a7296642c1b
predecessor_task_id: us-quarterly-top20-top10-selection-20261116
predecessor_state_blob_sha: df70904c8a0c5f0b86300488464672be3824998e
predecessor_task_blob_sha: 6cb74ae2874dd633e35744651ff72ab79273a440
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: 9861d1fc31aab18c02235feaece9c08e16d2a557
publication_guard_central_state_blob_sha: df70904c8a0c5f0b86300488464672be3824998e
roadmap_reference_sha: 4982f835a443c83ef4b4c282ce3436d863cfd65d
spec_reference_sha: ef6b97f07e3b11562506f76b02d7201697e4779b
dispatch_contract_sha: 0f5a25e964af86e2f826a850b86c4fa331501a2f
runtime_mapping_blob_sha: df56e7a803aab99cc4eb3154452b438bf6537434
work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: gpt-6.1-terra
observed_main_effort: UNKNOWN
research_window: 2017-2025
holdout: 2026_SEALED
research_budget_twd: 0

- **預計交付**：連續完成品質資格在前的季度選股流程、必要財務覆蓋擴充、母體×排序×去重交叉、八季Top20→Top10及時間／成本穩健性；交可重算名單和選股效果，無合格品質股票時明列ETF-only替代，不用UNKNOWN股票補成績優。
- **Roadmap 對應**：004現行先選股、每自然季由使用者定重心；前案c5f3819已交八季表且主研究Top10八季落後QQQ，股票財務僅84–88檔／約1800–2100檔，品質放動能Top20之後無法建立績優入口。本單直接修入口並實算，而非再設計Top3或啟動配置掃參。

publication_status: NATIVE_ACCEPTED
status: COMPLETE_FINITE_QUALITY_RESEARCH_WITH_LIMITATIONS
native_codex_started: true
native_host_status: FINAL_RESPONSE_PENDING
writer: C_AIStock_11
writer_stopped: true
input_blob_sha: d654b0fce5e00d351f120c4460946638b041e0c3
accepted_input_blob_sha: d654b0fce5e00d351f120c4460946638b041e0c3
completion_sha: 647316a6c02669edc92ea3da3146eebbcf1e6478
research_executed: true
ci: SUCCESS
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT

## 結論與取捨：品質先入池，再排Top20→Top10
固定ETF主體＋可驗品質個股範圍；先作事前品質資格，再用當時價量／品質資料排序與主題去重。保留舊全池126日漲幅榜作精確負對照，不再把它稱績優。只把有財務的舊98檔池改名品質池會保留覆蓋偏誤；重建所有市場又會停在資料，因此本單復用本機約13,368檔與歷史主檔，按對候選／AI半導體缺席的材料性補最低必要財務來源，使用共同可觀察子池辨識方法效應，缺口留限制，ETF分支持續做。

## 階段1：資料復用、品質資格與共同分母
- [ ] 先復用前案PROTOCOL、SOURCES、TOP20／TOP10、EFFECTS／LABELS、已核原件與98檔財務映射；來源與程式索引只讀相關入口，防止全部重找。既有SEC403／未核調整價、退市／ticker、ARKW／ARKF資格隔離及RGC拆股疑點保持，不能用今日成功公司回填過去。
- [ ] 依每季當時歷史名單、掛牌／股別／ADR及免費來源建立eligibility表，列總分母→身分／價量可用→財務可觀察→品質合格各層數量、原因與公布時鐘；UNKNOWN單獨列，不能填0或自動當合格。新增合法財務先核既有本機原件／批次快取／已成功的歷史來源及比較tag，再限量找真正獨立可用來源；不得改工具／身份重送前案11份403或把網頁摘要當原件。若一般來源提取錯誤可修復則同包修、重驗並續算。
- [ ] 只對盤前可證的財務作主品質入口，沿同比營收／可比FCF及現有filed／150日age語義，處理年度／季度／TTM、重編、CAPEX符號／幣別／金融業不可比；新規格在看結果前固定並保持原分數定義，不能偷把不可比當低品質。至多兩個資格方案：基本正營運現金流／FCF與有營收成長的加強方案，精確期間、門檻和替代規則由原C11依可得字段事先登記（研究者設定，非使用者已定）。無足夠當時來源者只留待核副表，不進「已核品質」主Top20。
- [ ] ETF用獨立股票型／無槓桿反向／流動性／歷史主題資格，不硬套公司FCF，不把缺完整穿透叫分散；SOXX及非股票資產既定排除維持。合法品質股票不足時直接跑ETF-only與已核小子池，不讓全市場完整度成前置。

## 階段2：母體×排序×去重交叉與八季名單
- [ ] 所有主要名單先入品質合格池，再形成合計最多20檔（ETF＋股票），研究Top10只從當季Top20選；不足額照實保留，不以缺財務的暴漲股補滿。ETF／個股分榜及未知副表是附錄，不能混成40→10。使用者重心／最終名單欄空白；季度候選固定，無季中替換或配置／權重優化。
- [ ] 原每類百分位再合併會受ETF／股票分母影響，每季約3ETF可能是排序結構而非投資價值。保留舊法為參照，新主排序在所有合格資產上用同一定義的價量尺度；可用一個既有126日動能與一個波動／回撤調整動能候選，精確視窗／風險分母／截尾先登記，最多兩種排序，不能宣稱分數已是未來報酬。股票品質是入口與補充證據，不以ETF沒有公司財報便任意扣分；無使用者指定5/5或半導體保送配額。
- [ ] 最少共同分母比較：同一財務可觀察池的無品質門檻動能 vs 品質資格先篩動能；同一品質池的舊／新增排序；同一名單形成法的有／無主題去重；另列財務覆蓋擴充造成的換池差，不把其差全部叫品質alpha。必要2×2交互交代因子同時改動的效果，避免大笛卡兒掃描，兩輪合計最多12個不同方法假說。
- [ ] 固定2024Q1–2025Q4八自然季完整主表與研究Top10，每列ticker、類型／可核名稱、主題／產業、品質可得來源與分項、排序分數、入／未入理由、流動性／調整價及資格限制。額外交AI／半導體（含TSM及主要相關ETF）每季資格／排名／入未入的可核原因；可解釋缺席，不強迫納入已知贏家。

## 階段3：長期與時間穩健性，不把短表冒充全帳CAGR
- [ ] 第一輪完成入口與同池因果配對；若股票因資料無法識別仍自主完成ETF-only、已核品質子池及八季主表，與舊差名單公平比較。第二輪由已觀察的覆蓋／極端價格／主題重疊原因，只做有新資訊的修正或一個預註冊排序替代並重驗，不因第一個方法負值停包或連續調權重追分。
- [ ] 2017–2025長期比較僅限能以當時來源建立資格的期間／共同池，保留暖機、名錄和財報首次可得限制。不能把2022／2024主檔往2017倒推或把2024八季名單外推九年；若早期資料不足，交最長可證起迄及明確分母／限制，仍完成八季交付。歷史全部已曝光，滾動／時間切分叫穩健性診斷；選參只在各自此前資料，第二輪已看評價區間不得重新叫未見OOS。
- [ ] 同名單固定自然季持有比較Top20等權、單純前10、研究Top10與SPY／QQQ／SMH；季度更新以外不加輪動／風控掃參。沿004自己的成本／監管費／歷史交割規則，保留既有25/10及50/10bps假設身份，非富邦實收認證。季末估值與下一季首開盤真退出分列，不能把每名10000美元分數股標籤代理拼成連續帳CAGR。
- [ ] 若能在既有004現金引擎內，對同一可證名單與同一期間建立純季更新等權USD100000連續帳，最多為一個研究候選加三基準公平對照，計真實整股／零股許可假設、最小費／稅／交割與買力、股利權益及季界費用，不為這項擴大配置掃參。無法成立就交持有標籤代理與具體阻塞，不偽造全帳或將此作八季名單前置。2025Q4若下一季退出需2026仍UNKNOWN；可列截至2025末估值，不讀2026補齊。
- [ ] 缺價／退市／停牌與極端拆股未核保留分母和UNKNOWN，不能刪掉輸家或當0。交逐季／可證年度、報酬與尾部／回撤／集中度、同主題與AI半導體貢獻、成本敏感度及樣本限制；至少比較超額報酬的中位數、正增量季數和最差季，不只算術平均正一點便採用。

## 階段4：可供使用者選擇的成果
REPORT先交「新版入口如何改／Top20與Top10差在哪／相對QQQ與SMH是否改善／是否仍不值得採用」。品質、動能、覆蓋和去重效果各自列明；資料未知比例與歷史偏差不能被同池對照消除，對正式策略認證保留限制。
同包TOP20.csv、TOP10.csv、ELIGIBILITY.csv、PAIRED_EFFECTS.csv、INTERACTIONS.csv、AI_SEMICONDUCTOR_REASONS.csv、時間穩健性與來源hash；大明細在DATA/local。不得將研究建議當使用者已選，不宣稱達成003的75%勝率／75%CAGR；004仍以使用者季度選股階段為主。全部有限路線無穩定增量時，交ETF直接持有的比較與負結論，保留選擇介面，不把無限擴資料／掃參作下一步。

## 連續研究授權與完成界線
使用者本輪「003 004 next plan. 不要一直停 直接跑長期研究」授權本工作包內連續研究。原Writer受理後自主走完本單各階段：修可回復錯誤、保存失敗、繼續下一個有資訊價值的預註冊比較，無需每個小checkpoint問GO。上一方法無效不等於整包結束；也不能以長期為名無限掃參／換目標。最多兩輪研究、合計不超過12個不同策略假說（沿用結果與純機械公平成本／成交配對另計並列明）。第一輪辨識機制，第二輪只處理首輪能由事前資訊解釋的新差異或候選穩健性；已全被否證時不硬湊12個，完成剩餘對照與可核無候選結論。

整包最終checkpoint：已交實算、交叉歸因、跨時段／成本／資料敏感度，以及保留／拒絕／未識別的候選清單，才整體結案。中途重啟、上下文中斷或計算限額時保存同TASK可恢復checkpoint、已跑hash及下一條命令；可續則續，不把中斷寫COMPLETE。真正需要付費／帳號／秘密／權限、明確違法或不可逆動作才停該動作交使用者；原合法授權內其他分支繼續。相同403／安全拒絕／UNKNOWN提交不改參數、工具、身份或nonce繞過，不重送；缺資料不能當0，也不能拿後來值回填。

研究範圍、評價與此INPUT發布後固定；每輪在同TASK先記假說、必要參數、預期作用／拒絕標準、資料與比較身份，再看新結果。第二輪不得用已見外層評價回頭選參；若因其觀測生新假說，該區間明記已曝光探索，另留可行的時間區段評價。第一輪負結果原樣保留，不挑勝者刪輸家。重要中間成果可同TASK保存推送，但不是另派一張工單或等待人工放行。

## 單Writer、接手與真實狀態
沿原thread唯一Writer、共享面板及完整帳務由一位計算者；先核宿主在途／本機／最新main及固定INPUT，再按DISPATCH_CONTRACT於實質修改／長計算前同步接受blob、RUNNING和真實時間。前案TASK／STATE均已完成且writer_stopped:true；其中native_host_status只表示前輪最後宿主回覆尚待完成／舊觀測，不能偽造宿主已idle，原端接手仍須核。不得並開相同scope Writer。
reuse_decision: ORIGINAL_WRITER_ONLY_PENDING_NATIVE_CHECK
spawn_reason: NONE_SHARED_INPUTS_AND_SEQUENTIAL_CALCULATION
publisher_original_native_handoff_status: BLOCKED_NATIVE_NO_THREAD_INVOKER
本環境可發布及讀回，沒有原C2/C11 thread喚起工具；不以Git文件或本包授權冒稱原生已開始。請求L3/SOL_HIGH用於已界定的研究整合，不冒稱effective或自動升級；若真需不同配置，先按原映射具名記原因／範圍與實際宿主證據，不改舊快照。工時／tokens／實付費率UNKNOWN。

## 保存與驗收
本單RESULTS只留一份TASK／STATE執行紀錄、一份REPORT、必要協定／機器可讀結果與來源hash，巨量raw／快取／逐日帳在DATA/local，不將私人持倉／帳戶／key進Git。程式使用現有研究入口與新工作版本，不改歷史FREEZE／原始計算身份。先對新增錯誤行為寫能失敗的必要合成檢查，再最小修正並驗；跑影響到的核帳／測試／package及原CI，缺CI記NOT_RUN，不因空CI停止獨立研究。完成保存source SHA、真正CI結論與Writer停止，再讀回遠端；CI與策略達標分開。無新LIVE／正式策略／紙上帳本／排程／Champion切換、無付費／增權、2026封存。現有實際持倉及2026已曝光資訊不進研究輸入。

Roadmap Alignment Gate: PASS_MANUAL。直接完成本repo已定研究階段及前案具體負結果所需的候選實算／對照；不是為過關改階段、只修CI或只交下單設計。兩必填欄各一次、非空且在首個二級標題前；未執行本機publication-check，手工核格式／語意與發布範圍，ci: SUCCESS。

## 一包工作分工與接續位置
| 步驟／依賴 | 唯一負責／範圍 | 驗收 | 選路與實況 |
|---|---|---|---|
| 核原宿主與受理 | C_AIStock_11原thread；本repo | 固定INPUT blob及真RUNNING回執 | L3/SOL_HIGH請求；effective UNKNOWN |
| 第一輪證據與比較／受理後 | 同Writer；本單來源／工作版本 | 共同分母、帳戶／標籤與初輪假說結果 | 單一共享計算者；原結果精確復用 |
| 第二輪必要差異／依首輪 | 同Writer；預先定義家族內 | 新資訊增量或反證／時間成本穩健性 | 無需另等GO；不重跑舊失敗 |
| 整包裁決與推送／依前項 | 同Writer；本單RESULTS | REPORT、hash、必要CI／停止讀回 | 工時及tokens UNKNOWN，不宣稱已啟動 |

首次受理時以原生回執填實際時間、模型觀測與目前可恢復命令。普通進度留此TASK，不另造registry／watcher／逐小單。fix_priority: 必修；fix_reason: 使用者明確要求主線長包連續研究；governance_impact: 既有流程內擴充本研究範圍，舊INPUT與正式運行邊界保持。


## 原生受理

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1e559-e500-78e0-8bfd-2f19fb1609e8
前一turn 01a1e2f0-fdf3-7c00-bcfc-20941ac9dc01經宿主讀回completed；本turn inProgress，同原Writer。固定INPUT blob已核。requested SOL_HIGH，實際模型 gpt-6.1-terra，effort UNKNOWN；不推測模型更配。


## 同單可恢復進度

checkpoint_commit: 5985efe
research_round_status: NOT_YET_COMPUTED

已確認固定INPUT並原生受理；PROTOCOL已於本單新結果前保存。已盤點155份CIK檔、153個不同檔名，其中55個不同檔名不在舊98檔映射；這只是候選清單，不代表已驗身份、來源權利、當期可得或新增合格財務。下一步比對快取來源回執／SHA與歷史主檔CIK，建立可追溯的擴充映射；接著依PROTOCOL在同一共享面板實算第一輪品質入口及交互，完成第二輪與八季表後才結案。尚未執行新策略、產生八季新版名單或宣稱效益。2026封存。


## 整包最終驗收與Writer釋放

completion_source_sha: 647316a6c02669edc92ea3da3146eebbcf1e6478
ci_run_id: 43919616181
ci_conclusion: success
local_tests: 224_PASS
rounds_completed: 2
method_hypotheses: 10
wide_universe_quarters: 8
historical_cohort_quarters: 36
primary_top20_rows: 160
primary_top10_rows: 75
first_round_effect_rows_independently_repriced: 480
continuation_turn_id: 01a1e55f-2644-7cd3-834d-74bf806c17c0

沿原受理blob d654b0fce5e00d351f120c4460946638b041e0c3；前受理turn已completed，本同線續行turn實際模型依宿主訊息SOL，保留原受理Terra觀測快照，不聲稱自動更配／effort。原C11單線完成兩輪，不因第一個負結果停包；10方法及全部成本／退出口徑保留，無事後換主方法。

已交品質資格先入池、來源擴充98→105、UNKNOWN副表、同觀察母體門檻／排序／去重交叉、八季表、AI半導體含TSM原因、36季受限長期及逐年／成本穩健性、集中及季內收盤價格路徑回撤。主方法八季勝QQQ3/8、SMH2/8，中位差分別-2.95/-4.72百分點；長期受限母體勝QQQ14/36、SMH13/36，不採納為正式策略。

長期去重只得舊三產業群代理，較新細產業粗，已明列不能當完全同母體外推。真實整股連續帳所需未調整股數／價格、完整分派與實收稅費不足，交具體阻塞與標籤代理，不偽造CAGR。2025Q4跨2026退出UNKNOWN，2026封存；未重送403、付費、增權、替使用者填名單或切換正式策略／排程／LIVE。

此最終收尾提交後釋放本單Writer，不再執行本單研究或寫入；宿主最後回覆尚待完成，不冒稱已觀測宿主idle。
