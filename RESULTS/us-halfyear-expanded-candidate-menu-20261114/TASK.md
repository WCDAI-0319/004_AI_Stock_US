# us-halfyear-expanded-candidate-menu-20261114

task_id: us-halfyear-expanded-candidate-menu-20261114
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 5ede18f2cc62e39cb3b5cbd27dd37acfb39267eb
predecessor_task_id: us-four-halfyear-ranking-extract-20261113
predecessor_state_blob_sha: f3440c66782e0bd9a433115b1105747f2d2b2062
predecessor_task_blob_sha: 8e8d6466d68d2d9b2ef6fc5869f7e2c1d48c4fdc
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: f6e4cc316bb72bb4d03bcc27bfb7c6ca1ed568cc
publication_guard_central_state_blob_sha: f3440c66782e0bd9a433115b1105747f2d2b2062
roadmap_reference_sha: c79f3b0dc13972eb887864055d8631314e15c11a
spec_reference_sha: 3d6a5991262e8cf603540be1c6642b8ba0920956
dispatch_contract_sha: 0f5a25e964af86e2f826a850b86c4fa331501a2f
runtime_mapping_blob_sha: df56e7a803aab99cc4eb3154452b438bf6537434
work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: gpt-6.1-terra
observed_main_effort: high
research_window: 2017-2025
holdout: 2026_SEALED
research_budget_twd: 0

- **預計交付**：交2024–2025四期跨產業股票／股票型ETF擴充Top20及研究端建議Top10，供使用者決定半年固定候選重心。
- **Roadmap 對應**：現行Roadmap 2026-11-13「使用者選擇半年重心」交付；前案REPORT已確認17ETF／約105三產業股覆蓋不足，本單直接交擴充可選名單，非只作資料盤點。

publication_status: NATIVE_ACCEPTED
status: SELECTION_DESIGN_DELIVERED_EXPERIMENT_NOT_RUN
native_codex_started: true
native_host_status: PRIOR_TURN_COMPLETED
writer: C_AIStock_11
writer_stopped: true
input_blob_sha: e786a5342cc67e0bccd7f091b22e7e69de20c0c7
accepted_input_blob_sha: e786a5342cc67e0bccd7f091b22e7e69de20c0c7
completion_sha: 619b85559ad1d83a8db76383d02c561c0b404a24
research_executed: true
ci: NOT_RUN_DOCUMENTATION_ONLY
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT

## 使用者要求與交付界線
使用者2026-11-14明示「派工零零三跟零零四」。004接續已交四期歷史表，解決原ETF池17檔、個股約105檔且限半導體／工業／公用事業所造成的候選不足；交能讓使用者選每半年重心的擴充菜單。固定2024 H1／H2、2025 H1／H2四期，2026封存；每期決策前最後有效交易日為截止，列精確日期。
本單是候選名單與人工選擇介面研究，不是新主動策略績效單。使用者將選定當期重心與名單並在半年內固定，後續配置可在所選範圍內調整；不能把使用者說固定候選名單擅改成每檔股數／權重整半年不變。

## 資料復用與擴充
原C11唯一Writer。先沿前案SOURCES.json與DATA_CATALOG的既有Stooq原件／代理面板、合法歷史名錄及已驗免費來源查可用覆蓋，復用已取得約13,368檔的本機原件與2016–2025來源證據，不回到重找全部資料。僅補四期排名必要的標的、時窗與身分缺口；不讀2026、不付費、不申請帳號／新權限、不繞驗證碼或取得限制。
ETF限股票型，延續不槓桿／不反向、SOXX現行排除；涵蓋廣泛市場、產業與合格主題／區域股票ETF，包含AI／半導體。個股擴至各可證歷史產業，含有足夠當時歷史的ADR時明示ADR、掛牌與交易場地；TSM等若未納入，交具體來源／資格原因而非默默省略。不能用今天成分或現今贏家回填當時母體；如僅可建有存活偏差的代理池，須醒目標示、列分母／退市及身分缺口，不能稱全市場完整池。合法代理可繼續探索，未知不填零，不把全市場正式驗收當四期菜單前置。
看新排名前在同TASK固定母體形成規則、可交易／掛牌與價格可得資格、126日有效視窗、流動性篩選及同分規則；流動性依截止前資料，門檻由C11記理由，不以事後報酬調門檻。ETF與個股分開排名，以前126交易日來源一致的調整價報酬作本單主排序；明列價格／股息／拆股口徑，不能把代理價漲幅叫已認證含息淨報酬。前63／252日報酬、20日流動性及回撤可作描述欄，缺項UNKNOWN且不偷換主排序。

## 四期可讀表與研究端建議
每期分開交ETF Top20、個股Top20：rank／ticker／中文名稱如可核／產業或主題／126日報酬／流動性／資料與資格限制；前10可突出。每期另交「研究端建議Top10」與簡短理由，可從該期兩張Top20共40候選形成合計最多10檔，先在看新結果前固定ETF優先及產業／ETF持股重疊處理原則，不以後來該半年績效挑選。這是新建議而非原模型實選或使用者已選；與單純排名前10、舊策略實際選入／成交分列。對同主題ETF、ETF與個股重疊曝險說清楚，不能假設10檔就分散；有替代名額則列原則和原因。
原四期表保留為舊模型對照，列新增標的、被排除原因及原池限制如何影響半導體／AI呈現。資料不足20照實交可核清單及缺口，不塞湊、不因個別來源受阻停掉其他可做期別。REPORT四期表一列一名，中文易讀，不把10個ticker擠一格；交同schema CSV及來源／截止／hash，必要明細放同單以避免零碎檔案。

## 完成、人工選擇與防後見偏誤
本單交四期擴充Top20、研究端建議Top10、母體與限制、使用者可填的每期重心／固定候選名單欄；使用者尚未選定時保持空白。不能把今天回選2024／2025名單當歷史事前選股能力；未來如用這些人工回選清單重播，必須標事後情境。不得自動啟動依使用者名單的新回測、季度替換或正式採納。等權／每週補位與SPY／QQQ／SMH比較留待具體名單與規則確定，舊結果精確復用。
核截止前視窗、產業／ETF分類、掛牌日期、同分／缺值、排名與建議名單對應、前20不足分母及封存邊界；相關測試和原CI如適用，未跑明記。原C11單線做到交付、驗收、推送，普通缺口自主處理。
## 接手與發布者檢查
原C_AIStock_11沿原thread接手，先核宿主在途及固定INPUT、本機與最新main；真受理前同步接受blob與RUNNING。前案STATE及TASK均已讀且writer_stopped=true；當前宿主即時狀態／原配置UNKNOWN，原端再核。reuse_decision: ORIGINAL_WRITER_ONLY_PENDING_NATIVE_CHECK；spawn_reason: NONE；不另開Writer或共享計算者。請求配置L3/SOL_HIGH，未觀測不填effective；無自動升級。兩repo完全分開，無跨市場原始資料／費率／帳戶／回執混用。
本環境無直接喚起原thread的工具，native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT；發布不代表原生受理或開始研究。原Writer完成時同TASK／STATE記成果SHA、真正停止、必要檢查與CI；普通checkpoint留同單，無需反覆等GO。
Roadmap Alignment Gate: PASS。依上方原有階段與已確認限制核語意；本單直接交階段成果，無升階或新治理。手工核兩必填欄各一次、非空且位於首個二級標題前；未跑本機publication-check／governance工具，不冒稱工具PASS。純派工文件驗內容／連結／範圍及發布讀回，不重跑研究或測試；ci: NOT_RUN_DISPATCH_ONLY。維持正式紙上帳本／排程／FREEZE／Champion／LIVE邊界。

## 同單工作包
| 步驟／依賴 | 負責者與範圍 | 交付與驗收 | 選路與真實狀態 |
|---|---|---|---|
| 原生受理／前案停止後 | 原C_AIStock_11；本repo同單 | 核INPUT及宿主在途，同步受理 | L3/SOL_HIGH請求；未啟動，observed UNKNOWN |
| 復用與必要差異／受理後 | 同一Writer與帳戶計算者 | 歷史母體與截止資格、四期排名及建議 | 單線共享來源，避免重讀／衝突；工時與tokens UNKNOWN |
| 整合／上步完成 | 原Writer同單RESULTS | REPORT、明細、hash、相關檢查與CI／終態 | 完成全部交付再統一回報；不虛構外派 |

## 原生受理

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1d905-5a9d-7283-88a3-6060d44be4ad
native_receipt_item_id: 01a1d905-5d26-7b52-9c99-83e9507c3617
accepted_at_utc: 2026-11-14T07:46:09.824Z

實際 terra/high，與請求 SOL_HIGH 分列；原 C11 單線。

## 排序程序的分類修正

首次執行後核出「Biotechnology」包含 technology 子字串，導致醫療股被誤列科技 bucket；新增失敗測試並把醫療分類優先於一般科技。這是修正原主檔分類映射，不改母體、門檻或排名計算；重新產出及驗證建議名單。

另核出 ETF 名稱中的 Internet 與 Tech 未被歸入科技主題，新增測試並修正名稱映射；不改候選資格、報酬計算或排序。主題仍是名稱代理，並非完整持股穿透。

初版去重誤用了較寬的 sector 欄，已改成事前規則指定的 industry 欄；此修正只影響建議去重，不影響候選資格與排名。

## 交付與驗收

四期共160筆候選、40筆研究建議；逐列重算與209測試通過。研究提交 236788eb693a474896952b518f36737e88e5127b 的 GitHub Actions run 43573901568 成功。歷史主檔／價量代理與未驗證基本面等限制詳見 REPORT；未回測、未代選、2026封存。宿主停止狀態由宿主另行確認。

## 協調審查受理及處置

### next-menu-materiality-20261115 同單接續

本次需求在原 INPUT 允許的分類、來源與建議驗收範圍，留同單，不新設研究目標。宿主 read_thread 核原 turn 01a1dae5-9782-71e0-ae8b-cd69bd11bc27 已 completed，本 turn 01a1ddbc-8fe3-7e31-8b34-ea6fee0b654b 為同 C_AIStock_11 thread 執行中；原接受 INPUT blob 保持 e786a5342cc67e0bccd7f091b22e7e69de20c0c7。

最小材料性集合：修正建議中>=300%個股14筆及RGC一筆，四期建議ETF36個配對，共51列證據矩陣。新核歷史ARKW／ARKF持有非股票加密基金，不把不同主題當無重疊；僅將相關ETF資格隔離並依原排名遞補，8筆名單變動、仍39筆有條件建議。原榜與前版建議均保留，不更動基本面或主排序。11份官方原件直取受403阻擋；網頁查閱摘要另存快取且保存hash，原件hash保持null。所有候選原始起訖行情與全調整鏈仍未獨立核實，ETF共同名稱有部分證據但精確權重與截止日持股保持UNKNOWN。完整表與來源限制見 MATERIALITY_REPORT.md。

review_id: coordinator-menu-review-20261114；原 C11 線程 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a。宿主 read_thread 觀測前一 turn 01a1d905-5a9d-7283-88a3-6060d44be4ad 已 completed；本次同一 thread 的 01a1dae5-9782-71e0-ae8b-cd69bd11bc27 為 inProgress，繼承原 INPUT 和單線 Writer。原表及固定規則未被覆蓋，修正後的主題對照是事後修正而非事前盲測。

1. 採納：同一經濟主題合併、未知 ETF 不計分散；SHLD、JETS、金礦、鈾礦明確分類。名稱／當時文件只支持主題，ETF當時持股穿透及重疊程度仍 UNKNOWN。
2. 採納：DXYZ 為封閉式投資公司，不作普通營運個股建議；NUTX、AFRM、SEZL 補充歷史發行人文件支持的業務，保留來源主檔與原榜，不偷偷刪除／重排。
3. 部分採納：核 RGC 起訖調整價、20日代理、2025年 38:1 拆股公告；未能取得可核原始價量及調整因子，不能斷言報酬對錯，保留原排名並明列待核，修正版暫不建議。
4. 採納：同原先 ETF 優先、上限各5，明列變動與替代順序；這是研究篩選而不是配置權重，未代使用者填選，不足不硬補。完整 CSV、來源與限制見 REVIEWED_REPORT.md。

修正成果：160筆候選、39筆建議、17筆變動；32筆極端樣本均標記待核。212測試、本機治理、原榜重算、修正輸出一致性與SHA核驗通過；研究提交 753621505e2870aeda6eefc3eff05dd73b8bc9c9 的 CI run 43616570530 success。原始未調整價量、調整因子及歷史ETF持股仍未完成獨立驗證；目前宿主原 thread 仍在執行中，停止狀態以宿主後續實況為準。


## 材料性批次驗收

request_id: next-menu-materiality-20261115
batch_outcome: DELIVERED_WITH_UNRESOLVED_RAW_EVIDENCE
source_sha: 0c7f11b4dbc2d289c4375aeec66ec649d4f8f614
ci_run_id: 43682802309
ci_conclusion: success
local_tests: 214_PASS

51列矩陣、39筆有條件建議、8筆名單變動；214測試及來源／輸出SHA檢查通過。原始11份SEC檔下載403，原件SHA為null；另保存網頁查閱摘要SHA，兩者不等同。原始起訖行情、完整公司行動調整因子與截止日完整ETF穿透仍未充分核實。2026封存，未新回測或代填選擇。本輪研究計算已結束；宿主當前turn在途，不能宣稱已觀測原生停止。


## 選股方向設計交付 2026-11-16

selection_request_id: selection-focus-20261116
selection_disposition: DESIGN_DELIVERED_NEW_EXPERIMENT_NOT_RUN
selection_source_sha: 619b85559ad1d83a8db76383d02c561c0b404a24
selection_checks: 8_COVERAGE_ROWS_AND_LOCAL_LINKS_AND_SHA_PASS
selection_ci: NOT_RUN_DOCUMENTATION_ONLY

原C11同thread接續；宿主觀測前turn 01a1ddbc-8fe3-7e31-8b34-ea6fee0b654b completed，本turn 01a1e27c-d8df-7681-9f30-165c665d4429 inProgress。原INPUT接受blob不變。交SELECTION_DESIGN.md、SELECTION_COVERAGE.csv及來源hash；本批僅復用已存研究與程式，沒有新增排序、標籤或回測計算。新方法／固定持有實驗超出原菜單INPUT，須由既有流程正式發布新工單後受理；設計檔不取代INPUT，不以空白CI當研究通過。原宿主停止仍須原生完成事件。


## 原單停止確認

2026-11-16宿主read_thread：01a1e27c-d8df-7681-9f30-165c665d4429 completed；成果144c27bf2a166c6ca813c4a3c82e3cdc555bb9d5已保存，原單不再運算／寫入。下一單使用獨立身份與INPUT，原接受blob不變。
