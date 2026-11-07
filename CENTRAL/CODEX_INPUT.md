# 004 美股全市場股票池完整性稽核與免費缺口補齊

task_id: us-pit-universe-gap-reconciliation-20261107
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
executor: C_AIStock_11
writer: C_AIStock_11
publication_status: PUBLISHED_NOT_ADMITTED
native_codex_started: false
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
task_path: RESULTS/us-pit-universe-gap-reconciliation-20261107/TASK.md
report_path: RESULTS/us-pit-universe-gap-reconciliation-20261107/REPORT.md
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
predecessor_task_id: us-stooq-browser-acquisition-20261107

使用者已 GO，要求原 004 Executor 在同一 Codex 對話釐清並補齊 **2017–2025 每日美股＋ETF 全市場可投資股票池**，再判斷可否進行全市場動能／成交量／均線選股。不是先跑少量當代存活股票的策略。前案 Stooq ZIP 合法免費下載及檢查已 COMPLETE / writer_stopped=true；保留原 CI/REPORT/TASK 與 627,243,934 bytes、SHA256 cebc2bab22fdda0149cbaa83b019eb1e0c4adb4bdf46694b92f8372ce14930b8 的本機 ignored 原檔，復用既有掃描，不要重下載。

優先解決 2025-09-18 CTA Tape A/B 6,156 代號、Stooq 正量精確匹配 5,329、**827 個差集**到底哪些是代號／型態／零量／停牌而非實際漏資料；逐檔交 CSV 並使分類合計827。補 **Nasdaq Tape C**、2017/2020/2025 歷史截面以及正式股票/ETF/ADR當時有效身份，計算各年、各市場、各類型的 eligible security-days 與 Stooq 覆蓋；一切分母不明留 UNKNOWN，不能把 86.57% 誤稱全市場覆蓋。合法免費補取真正缺失之退市／改碼／停牌價量，逐檔保存來源、授權、SHA 與限制；若無法取得，用可核證缺口表及對動能/成交量選股排序的偏差風險說明，而非宣稱 100% 完整。

**此次只做股票池完整性／補源與資料可用性判定，不進行完整全市場策略優化。** 研究級代理、正式 Freeze 及 LIVE 三級規範繼續有效；2016 暖機、2026 禁止研究與選參。免費合法下載與一般瀏覽器操作已授權；不得付款／信用卡／付費API、繞驗證、外傳憑證／受限行情、混入台股002/003資料或啟動 LIVE。缺真人驗證交具體步驟。唯一本Repo Writer C_AIStock_11，既有Agent優先；全部工作、驗收和輸出路徑見同 TASK。原生宿主未受理前，GitHub 發布不代表執行；回收時說明真缺幾檔、免費補回幾檔、全市場研究是否 ready。
