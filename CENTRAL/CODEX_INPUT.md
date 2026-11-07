# 004 美股主題ETF＋品質龍頭研究資料｜免付費開研驗收

task_id: us-theme-quality-data-ready-20261107
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
executor: C_AIStock_11
writer: C_AIStock_11
publication_status: PUBLISHED_NOT_ADMITTED
native_codex_started: false
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
task_path: RESULTS/us-theme-quality-data-ready-20261107/TASK.md
report_path: RESULTS/us-theme-quality-data-ready-20261107/REPORT.md
work_class: L3
requested_main_profile: SOL_HIGH
predecessor_task_id: us-research-data-ready-20261107
success_gate: DATA_READY_TO_START_THEME_QUALITY_RESEARCH

使用者最新「Go」：004由「全美股找完所有日線」調整為**少數主題ETF與高品質頭部個股**，主題為「半導體、AI、電力、資料中心、GLP-1減重藥、抗癌藥、太空」，可包含相關能源/核能/衛星。這是近半年使用者關注主題，不可用今日熱門公司或2026資訊回填2017–2025已知股票池。歷史研究資料必須以當年已公開可得的主題、財報與上市資料形成候選；若只用今天名單則單獨標 TODAY_WATCHLIST_RETROSPECTIVE，不可假稱歷史真選股優勢。ETF不要求個股獲利率，成熟個股以當時營收成長/獲利/現金流/資產負債品質評估；研發中之腫瘤藥、生技、太空個股須另設現金跑道/稀釋風險規則，不能直接把未獲利當優質成熟龍頭。

初期每主題最多3檔ETF、5檔當時合格的頭部個股，去重、按歷史變動，實際以數十檔量級開研；不把篩選後缺數視為完整。指標以動能、成交量、20/60/120/252日均線及波動、核心/衛星的曝險關係為主。以過往最近完成交易日可得訊號為準，2016暖機、2017–2025研究、2026封存。可用QQQM/SMH/NLR/SGOV、LLY/ETN/VRT/AMGN等作身份和口徑抽核，但不是2017年預先列出的獲勝白名單；2026才上市者不得回填。

**唯一成功終點：「資料建立結束，可以開始主題型ETF＋品質個股研究」（DATA_READY_TO_START_THEME_QUALITY_RESEARCH）。** 本任務不再要求全美股歷史名單及所有退市股票都補齊；必須讓當時合格的候選池以合法免費的行情、歷史財報/公布日期、公司行動、ETF上市/清算、變碼和可交易性資料實際讀取並可重跑排序，且揭露候選之漏數和前視風險。不因單一樣本/來源成功即完結。2017/2020/2023/2025真歷史截面、PIT品質、ETF個股交互曝險的驗收詳見同TASK。

授權原C_AIStock_11自主使用**零費用**合法網頁/API/ZIP/SEC文件、已有Stooq本機樣本以及資料處理測試，不逐步詢問GO。主行情用一套可核口徑，其他來源用於財報/公司行動/檢查；勿回到無限逐股拼補。允許至多2名適任既有唯讀helper，一名主Writer獨立整合。不得付款、信用卡、開付費試用、入金、繞過登入限制、洩漏憑證、交易、跨002/003寫入、動用2026選參、Champion/Freeze/LIVE。若免費服務要求本人身份/KYC，需要使用者本人操作，不能冒填或宣稱已登入。

前工單us-research-data-ready-20261107已BLOCKED且writer_stopped=true，本次作獨立新task，保留舊報告與SHA。GitHub發布不等於原Codex已執行；須原生真受理後才改RUNNING。 
