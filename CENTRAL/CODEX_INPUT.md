# 004｜富邦在途買力 × GIM 防禦與動態資金再配置｜原版配對重播

task_id: us-fubon-buyingpower-gim-replay-20261108
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
task_type: research_and_accounting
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
task_path: RESULTS/us-fubon-buyingpower-gim-replay-20261108/TASK.md
report_path: RESULTS/us-fubon-buyingpower-gim-replay-20261108/REPORT.md
predecessor_task_id: us-gim-satellite-defense-matched-20261108
predecessor_status: DECISION_READY
predecessor_writer_stopped: true

使用者 2026-11-08 明示「派工」：在原004 C_AIStock_11 原生Codex對話由使用者執行 do job。此GitHub發布不是原生啟動，不可把前案已接受的turn與receipt冒充本次；前案既為DECISION_READY/writer_stopped，發布新TASK、STATE、INPUT，不修改前案策略、原報告、結果或 accepted INPUT。

**唯一主問題**：原004回測的 `CODE/cash_ledger.py` 把未交割正向應收完全排除於 `available`；`tools/replay_gim_satellite.py` 將 `INSUFFICIENT_SETTLED_CASH` 等待至應收款入帳後才重買。富邦證券官方複委託說明，下單可用金額含銀行可用餘額＋在途款＋今日賣出金額－在途圈存；長效單不能使用在途款；美國市場 2024-05-28 起 T+1 交割，但買進扣帳T+1、賣出款客戶入帳T+2。需查明普通單、同日賣買、幣別/同市場、風控圈存、上手與實際入帳時序，以及**2017–2025各歷史時段能否適用**，不要把現今條款回填成已證實歷史實際規則。

官方來源初步可用：
- https://www.fbs.com.tw/TradingPlatformInt/FCN_OverseasStockMarkets （FAQ可用金額及長效單）
- https://www.fbs.com.tw/wcm/new_web/trade/trade_20240430_465785.html （市場T+1／富邦客戶扣撥時序）
- https://www.fbs.com.tw/wcm/new_web/operate_manual/operate_manual_01/e01UserGuide_02.pdf （帳務欄位；舊資料注意適用日期）

**操作與驗收：沿原 GIM/M、2017–2025、USD100000、70%ETF/30%衛星、公開佣金25bps/side＋已核費項/滑價情境、2016暖機、2026封存，不動策略訊號、閾值、資產池及原比較期間。**
1. **帳務根因與因果時間**：先讀原 `CODE/cash_ledger.py`、`CODE/gim_satellite_inputs.py`、`tools/replay_gim_satellite.py`、`tools/replay_cb_factorial.py`、`tests/test_cash_ledger.py`，按既存43配對帳戶查每張賣買、當日/隔日、正負在途、有效購買力、未成交和重入延遲。辨別現金已交割、尚未入帳、確定賣出應收、已圈存/未成交賣單、股息應收及買進應付，不能讓同筆款重複使用或透支。若原策略是同日早盤先買後賣，買單不可借用稍後才發生的成交；必須明確事件時序。不得變相融資/槓桿。
2. **三種可比較模式**：A `SETTLED_ONLY` 保持原位元可復現；B `FUBON_ELIGIBLE_PROCEEDS` 只在已驗可用且交易類型符合的在途/同日**已成交**賣款使用，不可把T+1市場交割當客戶款已撥；C `DYNAMIC_GIM_REALLOCATION` 在同一個B買力帳上，G恢復時依**原已在當時產生、且獲授權的**M排序/投資意圖分配已可用買力；若涉及新增投資訊號或 M 決策變更，先用獨立預宣告研究候選而非偷偷加在Trading。保留G/I/M為唯一三種決策來源，Allocation只求解權重，Trading只執行，任何新擇時訊號先明示其模組歸屬。C不等於自動每日高頻輪動。
3. **固定策略配對與交互**：在已有小池/同信號/同價格與成本帳本上，至少 A/B × 無G、半倉G、全退恢復G及 M固定/動態資金配置，依資料可得性列可成立的 cells；拆出「純買力」、「G退出/再進」、「M資金轉換」、「G×M×買力」的增量，使用差中之差或適當log-wealth；絕不能只比較一個最佳回測。只重播確因買力規則改變的帳本並復用其餘43組真實前案成果。若過去有帳務錯誤，不直接以重新選參掩蓋。
4. **稽核與來源**：以最新現行富邦官方條款做可重算**條款情境**，2017–2025歷史條款不足者標BROKER_RULE_HISTORICAL_UNKNOWN，另列嚴格A、可證日期的B、寬鬆B上界，不得冒稱歷史實盤可用。必要時最小化人工核驗成交回報/帳戶買力，無個人適用資料不得造來源。保留分段T+3/T+2/T+1市場日曆與客戶銀行入帳雙時鐘，Section31/費/FX/股利、已發生之部分成交、資金圈存、應收應付獨立核帳。
5. **驗收輸出**：獨立單元與回歸測試需涵蓋同日已成交賣買、同日未成交賣單不可用、開盤先買晚賣不可預支、隔日 T+1與銀行T+2差異、已圈存/其他幣別、複數賣款雙用與負買力拒絕、T+3/T+2轉換/休市、資產與NAV守恆；原結果 A必一致。輸出逐年NAV/CAGR/MDD、最長修復期、最大虧損窗口、趨勢翻轉至實際再投入的等待日、現金拖累/未成交/佣金/換手；交完整 A/B/C 配對矩陣及是否翻轉原 `G防禦犧牲複利` 結論。證明不了就報負結果，不能宣稱 >50% 或定版。
6. **可持續而不重做**：使用現有免費、合法已驗資料，依三級證據政策允許具名代理研究；對證據缺口判重大性，不為無關全市場缺口停全部研究。保留原2017–2025身份與所有負例，2026嚴禁開封、調參或效益測試。此工單只研究到下一個真正具科學意義的決策點，普通checkpoint自行續作，不逐步問GO。報告先列結論/證據/改善量/限制/下一決策。

**派工責任**：原C_AIStock_11唯一004 Writer/共享USD帳本與coordinator；若宿主證實有可重用且配置相容的唯讀助手，可拆（a）富邦條款與歷史適用性、（b）原43帳務差異與必要壓測，最多兩位唯讀助手，由C11統整；若不可驗則單線。禁止盲spawn、跨003/002寫入、額外正式排程或更動正在執行的同範圍任務。主L3 Sol High僅requested；host observed未知保持UNKNOWN，不自升L4/5/6；任何L6需另核准。

無真實券商下單、付款/新增資料費、銀行/券商權限修改、槓桿/放空、2026解封、Champion/FREEZE/LIVE。資料完整性或券商規則不足時只阻擋受影響正式宣稱，不替代真實成果。