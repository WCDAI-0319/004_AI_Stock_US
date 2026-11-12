# us-c2-nine-stock-universe-attribution-review-20261112

task_id: us-c2-nine-stock-universe-attribution-review-20261112
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 48594e48a7d3df44e1f1dd1abfcb7d0ee09bf118
predecessor_task_id: us-c2-etf-core-stock-opportunity-defense-20261112
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
predecessor_state_blob_sha: d891aaafafc18b40839471f4f62427e1fe3e9ef1
predecessor_task_blob_sha: 4146246d79c6eaad0b2fa9ce5d9ba3802f483550
roadmap_reference_sha: af2bcba816c862ea83d4f2239612d85db460aad4
spec_reference_sha: 5f2d37b8bb0a55f4271e9b3114fce231d12b024f
dispatch_contract_sha: 0f5a25e964af86e2f826a850b86c4fa331501a2f
runtime_mapping_blob_sha: df56e7a803aab99cc4eb3154452b438bf6537434
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: gpt-6.1-terra
observed_main_effort: high
research_window: 2017-2025
holdout: 2026_SEALED
research_budget_twd: 0
roadmap_alignment_publisher_review: PASS

publication_status: NATIVE_ACCEPTED
status: DECISION_READY_WITH_LIMITATIONS
native_codex_started: true
native_routing_status: ORIGINAL_THREAD_DIRECT_RECEIPT
native_host_status: ORIGINAL_THREAD_COMPLETED
writer: C_AIStock_11
writer_stopped: true
accepted_input_blob_sha: 50cc21de45b983fe1b417b61179c43cbf8b5f112
input_blob_sha: 50cc21de45b983fe1b417b61179c43cbf8b5f112
completion_sha: 853460d4a579bd41e3a8439c4d8deb052ee43d77
ci: SUCCESS
research_executed: true

- **預計交付**：以既有完整帳本交九股池來源與時間證據、贏家捕獲／輸家納入、成本／現金／持有路徑的可核歸因橋、已測矩陣覆蓋與未識別項，明確判定ON優勢可否泛化及下一個最小改進方向；交現有各代表策略與三ETF的完整績效表及驗收證據。
- **Roadmap 對應**：v3.4 C2美股核心的可比較淨報酬來源及穩健性。前案已測小池／擴池×訊號、月／季頻與ETF矩陣，ON23.74%／-25.99%仍是較強主動對照，最新ETF-only16.18%。本單直接查明此落差的已確認識別限制，交可解釋的完整帳戶比較／證據缺口，不重跑擴池矩陣或將資料覆蓋／CI當策略交付。

## 使用者目的與直接交付
使用者不接受「擴池變差／未勝SMH」代替對九股成功原因的解釋；本回合「派工003 4」授權原C11完成歸因審查。先完整讀取相關既有報告、規則／程式、來源與保存帳本，建立已測／可精確復用／真正缺口表，去重後才計算必要差異。
本單是C2既有證據整合與財務歸因，不改ETF主力方向、不把九股升回主力。ON、A/A_q、擴池C/C_q、同池等權、最新ETF-only及個股／防禦各代表帳戶並列。ON仍保留條件式歷史主動對照，負結果不使其消失；也不能因目前最強就認證一般選股能力。

## 四項歸因，必須互相對照
1. 九股來源：逐檔回查最初入池文件、當時資格／日期及篩選規則，區分事前名單、事後沿用與來源未知。列真九股而非只描述固定池；檢查存活／全期價格覆蓋排除與調整價USD5門檻、公司行動如何改變排名／入池。今天知道的主題不能填成2017已知，來源未知不可寫成無偏PIT。
2. 贏家捕獲／輸家納入：以各帳實際成交與完整持倉週期，逐股／年／產業拆淨貢獻、持有時間、投入資金、未成及錯失。區分未在池、在池未合格、排序落選、槽位／資金限制、已下未成、太早退出／太晚重入；多原因重疊列明主因及重疊，不合計重複金額。用事前可得特徵描述，不用未來贏家選規則。A_q中MU＋NVDA占約69%淨增值是既有證據，須另外算ON，禁止把父版貢獻移植到23.74%版。
3. 換手／摩擦／現金：接同帳戶毛淨損益、佣金／規費／成交內滑價、持有估值、平均曝險及銀行／預留／淨在途。原ON21.28%經濟現金不等於可回收idle；未保存盤前分類則重建或保留UNKNOWN。較低換手與選到不同股可能交互，不把CAGR差全稱成本。費率使用004自己資料，歷史實收未知仍明列。
4. 輪動／持有規則：把小池優勢、季度降換手、趨勢退出、再配置分開；固定同池等權／長持、A→A_q→ON與擴池月→季有何既有配對。無相同條件的比較只標描述，不冒充因果。重點回答九股本身好、規則擇時好、集中押中少數贏家、或者代理資料偏差各有多少支持。

## 已有矩陣與最小補算
必須復用：
- us-c2-pit-stock-universe-return-discovery-20261110：A19.29%、C3.73%、A_q20.93%、C_q7.53%，另有財務／同覆蓋對照；
- us-c2-strong-holdings-capital-reallocation-20261110：OFF20.93%／-25.14%、ON23.74%／-25.99%；
- us-core-etf-relative-return-risk-validation-20261112：ON與SPY／QQQ／SMH原始／風險匹配、成本及分段；
- us-c2-dynamic-etf-stock-pool-idle-cash-20261112、後續ETF篩選／股票型ETF輪動及最新防禦研究。
先核帳本／來源hash，從保存逐日數據重建歸因，不為方便重跑既有完整帳戶。交「池×排序／財務×更新／持有×再配置」的既有實驗覆蓋表，明列哪些已隔離、哪些改了多項，避免再次提議早已測完的研究。
沒有足夠帳本時，先定位既有合法本機保存／既有入口；精確重現只為恢復缺失證據，記必要性及身份，不能改參數。若因果殘差無法由保存結果回答，可在同TASK預先登錄最多2組必要的單差異反事實帳戶，說明已有哪項矩陣無法回答；不再廣搜池／參數，不另建下一張單才完成本單。反事實去除贏家、無費用及全知最優只屬事後脆弱性診斷，不能當可交易策略、預期報酬或可追回收益。

## 財務橋、比較與結論標準
用同本金／相同成本及時間的連續帳戶，以損益守恆或對數終值橋連結差距；總額核回NAV。CAGR差不當可相加因子，價格／成交／費用重複計入禁止；非唯一因果分解說明順序依賴與剩餘項。不能強造「池偏誤占X%」等無對照的精確因果比例。
交2017–2025逐年與全期CAGR、MDD、終值、曝險、換手、費用、集中及12／36月滾動，原始／已有同風險分列，SPY／QQQ／SMH全部保留。無匯率不虛轉台幣；美元原帳可重用。這是既有探索代理，不是新OOS／券商淨績效。
報告開頭直接回答：九股怎麼來、23.74%主要由什麼產生、擴池具體壞在哪、哪些已能排除／哪些不可識別；給ON保留為歷史對照／可否繼續研究的有據判斷，以及一個由現有證據支持的最小下一方向。不以未勝SMH作全部解釋、不拿測試數代替投資結論、不把未證明等同已證偽。
本單不設必須跑贏的新策略目標，不改原25%研究預算或v3.4雙資格，不自動升階；結果若顯示目前資料無法識別，交材料性／殘差與具體所需證據即可完整結案，不能只列泛泛待補資料。

## 交付與生命週期
REPORT.md、PROVENANCE／來源矩陣、EXPERIMENT_COVERAGE、逐股年度淨貢獻／贏家漏失及輸家原因表、財務橋／差額核帳、原始與同風險績效表、來源／帳本hash與驗收。raw和大量帳本在DATA/local，非敏感摘要／程式／必要測試入Git。只對新增計算做核驗；程式變更走既有source精確CI，純報告復用驗證明記，遠端讀回後同TASK結案並停止。
原C11唯一Writer及共享資料計算者；前案已結案停止，宿主即時狀態UNKNOWN。先核本機在途及配置、保存本INPUT blob與原thread真回執，先同步受理再算；普通歸因／必要修正自主做完推送，不等一般Go。沒有原thread工具不可盲開替代Writer。L3/SOL_HIGH是請求，observed UNKNOWN，不沿用前輪觀測值冒充本單。
2016暖機、2017–2025；2026封存。只研究股票／股票型ETF，排除SOXX、槓桿／反向、債券／商品及非股停泊，現金可保留。原盤前一批／15實際票、美元已交割買力／當期T+3/T+2/T+1、費用及成交邊界不變。不得寫003／002／Library／排程／Freeze／Champion，不付費或LIVE。
單線原因：既有帳本和來源鏈高度共享，分拆容易重讀及重複歸因；與003可各自由原Writer獨立進行。預估牆鐘／tokens UNKNOWN。

## 發布者檢查與復用決策
- Roadmap Alignment Gate：PASS。已讀本repo現行Roadmap／SPEC／CURRENT_STATUS與前案STATE／TASK；首個二級標題前兩個必填欄位各一次且非空，語意直接對應當前階段交付，未改階段或驗收門檻來過關。手工Git發布，未執行本機dispatch-draft工具，不聲稱工具PASS。
- 原Writer前作已在Git保存及停止；宿主即時狀態與配置相容性UNKNOWN，原thread接手時補核。reuse_decision: ORIGINAL_WRITER_ONLY_PENDING_NATIVE_CHECK；spawn_reason: NONE；未建立任何代理。
- L3理由：已授權固定範圍的PIT／帳務／財務歸因及部位管理整合；主請求SOL_HIGH，映射blob見前文，observed未知不回填。無L6。
- fix_priority: 必修；fix_reason: 正式發布使用者本次已授權研究及固定範圍；governance_impact: boundary；不改治理政策。
- 單Writer、共享帳本計算一次；兩repo獨立。原已完成帳本、來源／CI引用與未受影響測試可復用，僅驗新增差異。牆鐘／tokens估計與實測皆UNKNOWN。


## 原生受理及研究方法

原 C11 在原 thread 於2026-11-12T16:02:45.443Z受理 INPUT blob 50cc21de45b983fe1b417b61179c43cbf8b5f112；turn 01a1d07f-4a33-7be1-9c98-d02622c929ed，user receipt msg_01a1d07f-4baa-75f3-a8a7-022d01015ad0。原生 turn_context 實際 model gpt-6.1-terra／high，requested SOL_HIGH 保留不變。前案已停止，唯一 Writer。先核查現有報告／來源與帳本hash，再以實際持倉 PnL、成交與同帳對數橋重建；未知保持未知，後視診斷不得偽作因果。2026封存。

## 歸因執行及本機驗收

原 C_AIStock_11 在本次原 thread 直接受理；未更換 Writer。復用並核對既有主成本逐日帳戶、完整來源帳本 hash、九股來源與身分 hash，逐股逐年損益核回 NAV。未重跑投資策略或新增反事實；來源、績效、歸因、限制見 REPORT 與同目錄附表。2026 封存。完整本機 196 tests PASS，governance PASS；精確研究 commit CI 待完成。

## 研究完成及驗收

completed_at_utc: 2026-11-12T16:15:40Z
ci_head_sha: 853460d4a579bd41e3a8439c4d8deb052ee43d77
ci_run_id: 43256519022
local_tests: 196_PASS
decision_gate: C2_ON_HISTORICAL_CONTROL_LIMITED_IDENTIFICATION
evidence_scope: RETROSPECTIVE_CONDITIONAL_EXPLORATORY_PROXY
report_md_blob_sha: e743b2be3e53cea546e10fbbeab69b7be147a82e
provenance_json_blob_sha: 741b56b3a76178947db8285636f4e9eaca93c7db
metrics_provenance_json_blob_sha: d11a0033aac1c88e33159448bf723bf9cdc1c8eb
stock_year_csv_blob_sha: 350e1fae27576c079d893a3018a253b50b06045e
performance_csv_blob_sha: c417679cc9a16366cb87214e7d2476770795beeb
annual_performance_csv_blob_sha: 4b2dd762aae81b1585e4aa67d58b49216a7806e9

ON 與 OFF 已逐股核回期末淨值；資料來源和帳本已核 hash，獨立唯讀審查無未解重要問題。保留原始行情、公司行動及歷史完整母體尚未認證的限制，2026 封存，不升階或實際交易。
