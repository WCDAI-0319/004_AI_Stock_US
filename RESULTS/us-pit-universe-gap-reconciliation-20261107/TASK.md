# us-pit-universe-gap-reconciliation-20261107

task_id: us-pit-universe-gap-reconciliation-20261107
status: COMPLETE
publication_status: PUBLISHED_REMOTE_MATCH
repo: WCDAI-0319/004_AI_Stock_US
branch: main
executor: C_AIStock_11
writer: C_AIStock_11
writer_stopped: true
native_codex_started: true
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
accepted_input_blob_sha: 973aa92e4f885efd7a1c8f0debd1cb41f9f9230a
accepted_at: 2026-11-07T04:43:57Z
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
predecessor: us-stooq-browser-acquisition-20261107 (COMPLETE; writer_stopped=true)
completion_sha: 70fbc8b9720d4df33db639d5652e9357a47fde14
report_blob_sha: c8dde93934ce0a4d2e2813d9c3a07795471e1603
stopped_at: 2026-11-07T04:58:57Z
report_path: RESULTS/us-pit-universe-gap-reconciliation-20261107/REPORT.md
ci: PASS
ci_sha: 70fbc8b9720d4df33db639d5652e9357a47fde14
ci_run_id: 42340748961

## 本輪結果

- 827 筆分類合計核對 PASS。763 筆有 CTA 成交、Stooq 精確代號缺同日日線，3 筆已核改碼，2 筆格式候選待核，59 筆 UNKNOWN。
- 免費找回 3 檔 Stooq 別名日線及 6 檔新增評估樣本。正式 OHLCV 准入 0 檔。
- 歷史截面共 33,671 筆唯一名錄記錄。7 份新官方或存檔輸入的 SHA-256 已與回執核對，輸出 SHA-256 與報告一致。本機 19 項測試及治理檢查通過。
- 全市場股票池未准入，判定 `RESTRICTED_UNIVERSE_ONLY`。逐日分母與正式行情仍待補，未進入策略選優。

## 使用者 GO：先建立可信的每日美股股票池，再研究全市場選股

使用者明確要求：2017–2025 每個交易日要先知道哪些美股股票／ETF 當時可投資，不能因 Stooq 大包有約 1,630 萬日線就假定全市場完整。**本任務先驗每日歷史股票池覆蓋率及缺口補齊；未得到可說明偏差的全市場候選池之前，禁止把固定 surviving universe 的策略選優稱為全市場研究。** 允許獨立清理、測試與有限診斷；不啟動全市場選股優化／Champion／Freeze／2026。

沿用上一輪已成功合法下載、位於本 Repo ignored DATA/local 的 Stooq `d_us_txt.zip`：627,243,934 bytes、SHA256 `cebc2bab22fdda0149cbaa83b019eb1e0c4adb4bdf46694b92f8372ce14930b8`；2016–2025 共 16,297,831 日線，13,368 資料檔。沿原 `tools/check_stooq_archive.py` 及其 `archive-audit.json` 重用已驗證掃描，不重下載、不重跑相同整包 CRC；只增加需要的 universe 差集、分類與對照。原數據的向後調價、退市缺失、Ticker 重用和 2026 隔離保留。

## 必須交付的 5 個可驗成果

1. **釐清 827 代號差集**。2025-09-18 CTA Tape A/B 篩選後 6,156 獨立代號 vs Stooq 同日有效精確匹配 5,329，差 827。使用已保存 CTA 名錄及 Stooq 日線，列出 **827 行逐檔 CSV**：CTA 原始代號、標的名稱／若可得官方識別、listing exchange、instrument classification、原始是否在 Stooq ZIP 存在、Stooq 同日有無列、volume、OHLC 結構、候選 symbol alias／歷史改碼與匹配證據、原因代碼、補源狀態與是否影響全市場選股。原因至少分：格式/alias、停牌/零量、無 Stooq 日線但仍正式掛牌、已結束/改碼/非研究 universe、資料類型/市場範圍差異、未查明。各分類數字須加總 827，無證據保持 UNKNOWN。不可把 827 直接當作「13.43% 漏股票」。
2. **每日候選池的正確分母與交叉覆蓋**。先界定研究 universe（美國主要交易所的可投資普通股／ADR／ETF 依證據可分報；優先主要上市股票與 ETF，不把 warrant、preferred、rights、測試證券與場外產品混入分母）。對 NYSE／NYSE American／NYSE Arca／Nasdaq/Tape C 分開找當時有效名單；不用 2026 今日成分回填過去。至少驗 2017、2020、2025 的官方或可追溯截面，逐年以及可取得的逐日 effective date/上市、退市、換碼流建立 securities_master，標 coverage date ranges、source/available-at、lifecycle、confidence。Tape A/B 不代表 Nasdaq，全市場分母尚未知必寫 UNKNOWN。
3. **真缺口免費補源與退市驗證**。針對逐檔真缺口，在合法免費官方交易所／CTA／UTP／SEC／發行人／授權允許來源查證，優先流動性高或可能影響動能/量能排序的股票及事件（例如 TWTR、ATVI、SBNY、FB/META）。只在許可下下載和留存；免費資料上限不適合全市場者只能作抽核，不能冒稱全市場方案。補到的資料只在 004 ignored DATA/local 並保留 raw SHA、來源日期、授權和 alias/事件 mapping；無權不能繞過 CAPTCHA/授權/限額。
4. **用數據回答現在能否開始『全市場動能／成交量／均線選股』**。按年／市場／類別列 eligible security-days、Stooq valid bar-days、缺 bar-days、上市/退市/停牌、已核和未知占比，區分 symbol text match、stable security identity、positive-volume executable proxy 三種覆蓋。缺口須按當時成交額／流動性帶、股票生命週期（正常/新上市/改碼/退市）、可能影響排名的上下界做偏差風險；無可信分母不造總覆蓋率。用可驗證數字給出 `FULL_UNIVERSE_RESEARCH_READY` / `RESTRICTED_UNIVERSE_ONLY` / `BLOCKED_NEED_SOURCE`（附精確理由），不是主觀判定「85%差不多」。有限 OHLC／均線工程可並行，但不把它當研究成功。
5. **可重跑文件與後續補件**。交 REPORT、827差集 CSV、歷史 universe 覆蓋 summary CSV/JSON、代碼/證券 identity 規則、必要補源回執或具體合法缺口。附查詢方法、2017/2020/2025 截面、raw SHA、計數核對／測試/CI source commit 及最小免費下一步；所有來源授權與個資界線清楚。不得只列三家網站就交差。每個局部 PASS 與 full-research admissibility 分開。

## 路徑、治理及權限

- 須原 C_AIStock_11 **在原生 Codex 對話**核本次 main HEAD、INPUT/STATE/TASK、前任真正 COMPLETE + STOPPED、Stooq 前案驗證 hash 才受理。僅原 004 主 Writer 寫本 Repo；可自行使用 1–2 個有必要且不共寫的既有唯讀助手，但重用優先，無需新常駐 Agent。
- 使用者已授權免費且合法之正常網頁／瀏覽器操作與資料下載；若需使用者真人驗證／免費帳戶身分，交具體 UI 動作，不偽造憑證、不繞限制。**零付款、零信用卡、零付費 API、零實盤、零跨 002/003 股票數據**。不外傳 Stooq 受限原始行情、私人帳號或原始 CSV 到 Git。
- 2016 僅暖機、2017–2025 為研究；不能讀取 ZIP 內 2026 價量作選股、比較、調參或統計。研究分級遵守 `DATA/PROJECT_DATA_TRUST_POLICY.md`，不提前宣稱正式績效或未來資訊可得。
- 對任何來源若確實查不到，保存具名、逐年、可復核的差集及法律/技術 blocker；獨立可做的工作仍往下。真需要新的金錢、權限、策略定版或 LIVE，回本對話決策。
- 原 `us-stooq-browser-acquisition-20261107` 的 COMPLETE、CI 與 REPORT 永久保留；本 GitHub 工單發布不等於 Codex 已原生接受。完成/阻擋時同步本 STATE、TASK、REPORT，回本對話交三個重點：「真缺幾檔、免費補回幾檔、全市場選股是否 ready」。
