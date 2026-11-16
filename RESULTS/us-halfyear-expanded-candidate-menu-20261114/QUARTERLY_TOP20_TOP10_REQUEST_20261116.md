# 季度Top20→Top10接續需求

request_id: quarterly-top20-top10-20261116
proposed_next_task_id: us-quarterly-top20-top10-selection-20261116
source_head_sha: 144c27bf2a166c6ca813c4a3c82e3cdc555bb9d5
original_task_id: us-halfyear-expanded-candidate-menu-20261114
original_writer: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
accepted_input_preserved: e786a5342cc67e0bccd7f091b22e7e69de20c0c7
observed_old_writer_stopped: false
request_status: REGISTERED_PENDING_ORIGINAL_WRITER_SAFE_HANDOFF
formal_new_task_published: false
new_experiment_started: false
work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_new_model: UNKNOWN
observed_new_effort: UNKNOWN
research_window: 2017-2025
holdout: 2026_SEALED
research_budget_twd: 0

- **預計交付**：2024–2025八個自然季的合計Top20、研究建議Top10、逐檔理由／資格／資料限制，以及同母體固定季持有的選股增量比較。
- **Roadmap 對應**：使用者已澄清目前要「每一季Top20到10」，本輪明示派工004／003。延續已交擴充菜單與SELECTION_DESIGN，將選股方法診斷納入名單驗證；交可供使用者選當季重心的表，不再以Top3設計或另一輪資料盤點代替。

## 原單保存與安全接續
本文件登記已授權的新需求，並非擴寫原接受INPUT、原生受理或已開算。fresh讀原TASK／STATE仍writer_stopped:false／ACTIVE_ORIGINAL_THREAD，故本次不替換CENTRAL/CODEX_INPUT、CODEX_JOB_STATE或原TASK／STATE。原C11於安全決策點完成原單必要收尾、保存真正停止；由既有合法發布者依DISPATCH_CONTRACT核最新head、前單雙側停止及blob後，以本需求實質內容另立上述next_task_id正式INPUT／TASK／STATE，受理回執同步後再新增排名／標籤／實驗。不得在原固定INPUT內冒充已授權新實驗，也不另開第二Writer。若當時原單已停止可直接走既有正式發布流程，不需另問使用者GO。
原請求配置與observed terra/high歷史快照保留；新工單L3/SOL_HIGH為請求，不偽造宿主已更配。當前環境無原thread喚起工具，native_handoff_status: BLOCKED_NATIVE_NO_THREAD_INVOKER。

## 交付主軸與期別
使用自然季，先交2024Q1–2025Q4共八期；每期以季初第一個有效交易日前一有效收盤為資訊截止，實際交易／截止日期逐期列出。每期主表是一張ETF＋個股合計最多20檔，再從中選研究建議最多10檔；ETF／個股分榜保留為附表，避免把40→10稱20→10。合併比較方法及ETF優先、同主題去重／替代順序，須在看新結果前固定。無使用者指定5ETF／5股配額，不把研究舊規則當使用者決定。

每列含rank、ticker、類型、可核名稱、產業／主題、事前分數與組成、入Top20原因、入／未入Top10原因、流動性及資料／資格限制；一列一檔，可讀中文REPORT和同schema CSV。每期另留使用者重心／最終名單欄空白。研究端Top10不是使用者已選；期內固定候選身分不等於固定股數或配置權重。未來人工回選2024／2025不是歷史事前能力。重點是選股，不延伸配置／輪動／閒置現金策略掃參。

## 母體與來源沿用
復用約13,368檔本機Stooq原件、歷史主檔及已核來源，只補影響名單／方法判定的必要身分／調整價／截止資料。不能重回只用105股、三產業、17ETF就稱完整市場；舊小池僅可作覆蓋差異對照。歷史名錄／退市不足則明列代理母體、每期分母／掛牌／資料篩掉多少、存活偏差與可用範圍，不用今日成分／現今贏家回填2017。2022／2024快照只能依其可證時點使用，不倒推成完整PIT。

涵蓋可核各產業股票／ADR及股票型ETF，AI／半導體應明列可用與排除原因，含TSM等；遵守現行無槓桿／不反向、SOXX及非股票資產排除。ARKW／ARKF歷史股票資格隔離、RGC／其他極端樣本與拆股鏈待核、ETF穿透UNKNOWN等已證限制必須承接，不能全當正常高報酬贏家。11份SEC原件403與網頁摘要另存／原件hash=null沿用，不重試或改工具／身分繞拒；真正獨立合法新來源可按材料性限量補證。不把全市場／所有原件齊備當交八期主表的全域前置；不足20／10就照實列。

## 選股邏輯與內部比較
前126日漲幅是動能基線，不直接稱「績優」。先復用SELECTION_DESIGN／SELECTION_COVERAGE及早前失敗方法，將可得成長／獲利品質、相對強度、流動性、資格及主題重疊職責分開，明示哪些只有代理、哪些資料不可得。若用原S2的70動能／15營收成長／15FCF margin，固定原權重，不再無限調參；缺財報不能填零，非正FCF是可觀測值不是缺值。財報發布必須嚴格早於截止，保留原150日age規則及適用性；有資料子池與全代理池分母不同須配對識別，不把覆蓋變化當排序alpha。ETF不可硬套單公司FCF，類別內標準化及跨類配額／合併規則先登記，無當時穿透不冒稱已分散。

比較直接服務每季Top20→Top10：同母體的單純動能排序、加品質／成長排序，以及去重後研究建議；利用最小「母體覆蓋×排序／去重」交叉區分改池與選法效果。SELECTION_DESIGN的Top3、每63交易日網格只能作歷史方法診斷，不得取代自然季主表／Top20到10。原股票3臂／ETF2臂按需要收斂，不強求所有新矩陣；新設定及比較在看結果前固定，同一共享面板只算一次。

## 同包交選股效果，不偷換成正式策略績效
以相同自然季、前一收盤資訊、同季初有效開盤及季末預定可比價格，在可證資料內比較Top20等權、研究Top10等權與單純前10，列當季個股／ETF報酬分布、相對SPY／QQQ／SMH與成本後差異。等權只是固定持有選股代理；沿004已確認分項費率／滑價假設並標公開情境及限制，不捏造新費率、最小手續費或成交。若價格／權益僅代理，不能稱含息已認證淨報酬、可交易全帳戶CAGR或核心升階。
標籤的資訊與執行時點分離：截止前收盤排名，下一有效開盤進入；季末估值的非實際退出與下一季第一有效開盤真退出兩口徑分列，不偷換。只使用2025及以前的成熟觀測；2025Q4若需要2026開盤退出，該完整持有標籤UNKNOWN／未成熟，可列截至2025末的估值，禁止讀2026補齊。停牌／退市／缺價不能當0或只刪輸家；明列可計分母及未識別。2017–2023已曝光歷史只在母體證據支持時作補充，不為湊全期間擴大本輪資料工作。

## 完成與一次回報
正式新工單同RESULTS一份REPORT及排名／選擇／效果明細、方法版本／截止／來源hash，交八期主表、Top10理由與替代、舊表差異、方法採納／拒絕理由及資料限制；不能只交設計／測試數。核自然季日期、事前資料、掛牌分類、極端調整、排名與Top10包含關係、缺值／不足額及2026隔離。按影響跑相關檢查與原CI，未跑記NOT_RUN；source SHA、CI及真正停止回寫新TASK／STATE。一般卡點自主處置，一次做到此checkpoint推送回報。未達標的負結論可交付，但必須有可核實算或精確受阻範圍。
2026封存，不付費／增權、不動正式帳本／排程／FREEZE／Champion／LIVE，不承接003A/B目標或台股資料。

| 步驟／依賴 | 負責者／讀寫 | 交付與驗收 | 選路／現況 |
|---|---|---|---|
| 收尾原單後正式發布受理 | 原C11與既有publisher；004本repo | 原停止、新固定INPUT及受理blob | 当前僅接續需求，未正式發布／受理 |
| 母體／排序與八期表 | 原C11唯一Writer、共享資料計算者 | 合計Top20→Top10、理由與缺口 | L3/SOL_HIGH請求，實際UNKNOWN |
| 配對選股比較／依前項 | 同C11 | 同口徑效果、限制、必要檢查及推送 | 無另一Writer；工時／tokens UNKNOWN |

reuse_decision: ORIGINAL_WRITER_SAFE_HANDOFF_ONLY
spawn_reason: NONE_SHARED_UNIVERSE_AND_CALCULATION
publication_check: NOT_RUN_REQUEST_ONLY
roadmap_alignment_review: PASS_MANUAL_USER_QUARTERLY_CORRECTION_AND_SELECTION_DELIVERY
ci: NOT_RUN_COORDINATOR_REQUEST_ONLY
