# 004｜歷史產業對照與Top5 × 30 Slots候選池

task_id: us-pit-sector-30slot-20261107
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
executor: C_AIStock_11
writer: C_AIStock_11
publication_status: PUBLISHED_NOT_ADMITTED
native_codex_started: false
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
task_path: RESULTS/us-pit-sector-30slot-20261107/TASK.md
report_path: RESULTS/us-pit-sector-30slot-20261107/REPORT.md
work_class: L3
requested_main_profile: SOL_HIGH
predecessor_task_id: us-curated-universe-trading-research-20261107
success_gate: PIT_TOP5_30SLOT_CANDIDATE_TABLES_READY

使用者本輪「Go」核准 004 的新研究第一關：**歷史個股/ETF與產業的時間有效對照表**，接著每期找出 Top 5 產業，依 10/8/6/4/2 共30個候選slot。不可只繼續今日固定名單的交易時機回測。前任`us-curated-universe-trading-research-20261107`已實際執行24組固定名單實驗、在`RESEARCH_CHECKPOINT`且writer_stopped=true；保持原報告與INPUT/SHA不變。此新task是不同研究階段，沿用原C_AIStock_11同一Codex thread唯一Writer。

優先依已存在`CODE/build_sec_sic_asof.py`及`RESULTS/us-sec-sic-pit-pilot-20261107/`核實SEC filing-time CIK/SIC 產業歷史資料；**實際下載/解析官方季度資料**（2016暖機、2017–2025），建立歷史ticker/CIK/股別/交易所/停退市的證據鏈，ETF按發行商/當期分類獨立處理，主類別不重複占slot。SEC當前分類、代碼重用、2026事後熱門題材不能回填過去。對應001 Monster50的產業Type1/歷史分類漏洞，禁止靜態類別映射冒稱PIT。要有2017、2020、2023、2025的真資料coverage證據，不得只是合成測試/8筆手查的推論。

以**半年更新 Top5 產業、每季更新各產業候選**為主研究規則，2017–2025應生成36份季度表。每期 5 類別，各最多10/8/6/4/2檔，ETF與個股共享名額；合格不足留空、30檔是可交易候選不是必持有數；先產出類別/當期分母/缺分類/合法入池/未入池原因，再產出歷史候選，對照全年度、全半年和每季更新的coverage及換股差異。排名初始研究候選為6/12月相對強度40%、當期已公告的產業財務成長35%、類別內廣度25%；**只是待驗公式，沒有真資料時不可偽造排名或優勝**。類股可先15–20大類穩定骨架、後續AI/資料中心/GLP-1/太空以有日期的主題證據做標籤；不能將所有2017科技股都標AI。

**成功必須是真資料可重播、具有可信身份與分類及覆蓋的2017–2025 36季Top5/30-slot 表**，隨附報告、資料品質稽核、來源/hashes、負例測試、更新頻率比較與可被下游004每日買賣策略使用的介面；不可將示例或只完成程式編寫算成功。源不足時至少交四個歷史年份真實pilot與coverage，阻塞記`PIT_UNIVERSE_SOURCE_GAP`而不是填未來資料。詳細輸出、避免上游1.10係數雙重加權、ETF重疊及權限範圍見同TASK。

可由原Codex在宿主確有相容真實Agent時**至多兩名既有唯讀助手**分工 SEC/歷史Ticker 和 ETF/產業分類；主 C_AIStock_11 唯一Writer統整，無原生tool不假派。用免費合法資料，禁止付費/入金/實際下單/未授權登入及個資曝露；2016暖機/2017-2025研究、2026封存，無Champion/Freeze/LIVE。允許自主一次執行到可驗 checkpoint、完成編輯、測試、commit/push與讀回，無須逐步問Go。**GitHub派工不表示Codex已原生受理或跑完**。
