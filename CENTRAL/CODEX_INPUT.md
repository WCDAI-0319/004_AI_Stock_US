# 004 M｜2025 Jacobs 持續營運 CFO／CAPEX 同範圍 FCF 驗證

task_id: us-2025-j-continuing-ops-fcf-scope-20261109
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
task_type: bounded_fundamental_scope_audit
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
task_path: RESULTS/us-2025-j-continuing-ops-fcf-scope-20261109/TASK.md
report_path: RESULTS/us-2025-j-continuing-ops-fcf-scope-20261109/REPORT.md
predecessor_task_id: us-m-sec-extractor-second-snapshot-20261109
predecessor_status: DECISION_READY
predecessor_writer_stopped: true

使用者 2026-11-09 要求「請派工004」。承接前案 `us-m-sec-extractor-second-snapshot-20261109` 唯一下一步：只查 **2025-11-28盤前 Jacobs Solutions/J（歷史 CIK 0000052988）持續營運 CFO 與 CAPEX 的可核同範圍口徑**，判斷原M中的 FCF margin 是否能合法計算；如資料不足，明確保留 UNKNOWN 並提出一個最小後續科學決策。這是研究資料科學/會計範圍鑑別，不是擴大選股回測。

## 既存關鍵證據與身份
- `RESULTS/us-m-sec-extractor-second-snapshot-20261109/REPORT.md`、`DESIGN.md`、`SOURCES.json` 與 `AUDIT.json` 已完成固定第二截面2025/11/28 XLI、九份SEC原件、8/9同範圍可比。J的2025財報當期（截至2025-09-26的52週）持續營運營收 USD12,029.783m，2024同期 USD11,500.941m；合併CFO USD686.704m，CAPEX USD79.232m，合併 FCF USD607.472m為**已核正值**，但營收與合併現金流scope不同，因此「持續營運FCF margin」**UNKNOWN**，J不入原M可排名名單；不得以607.472/12,029.783硬算成正式同口徑margin。
- 2020/J財報合併 FCF 已核 **−USD502.413m**，ECR出售事業價款留在投資活動，不可補成正/混入營運CFO。2020全回歸SHA與前案69/69混合覆蓋維持。2025 XLI混合財報+代理價量75/79，PAYX首名不變。2025已曝光，非新盲OOS。
- 原2025 J SEC 10-K：`https://www.sec.gov/Archives/edgar/data/52988/000162828025053316/jec-20250926.htm`，請沿前案已保存來源/SEC公開瀏覽頁與accession先查，不重試被拒主文件下載端點。原明示終止營運CAPEX 2025年度0，2024年度13.067m，**不代表終止營運CFO=0**；終止營運淨損、所得稅及其非現金調整需分開。

## 限定研究包與實證順序
1. **先驗as-filed本期/同期分類/對帳路徑**：對原2025 J同一 10-K accession 的現金流量表、終止營運附註、sale/disposition及現金流分拆表，核當時已公開時間、accounting scope、CFO合併/持續/終止、CAPEX持續/終止、包括營業/投資現金流的分離，含現金、稅、公司出售/終止營運後結算。只可依原申報明確說明的同期間、同幣別、同合併範圍算；不能把資產出售價款、終止營運收益或一個財報附註中的分部收益視同CFO。
2. **明確判定可否推導 continuing-CFO**：若直接呈現可核值，或原件明確且足以排除混雜項地拆成 consolidated CFO – discontinued CFO，就列公式及原表列/期間/來源，分別核2025/2024同範圍。如果無法用原申報重建完整本期+同期持續營運 CFO，保持 `CONTINUING_CFO_UNKNOWN` / `FCF_MARGIN_UNKNOWN`，不要猜、用合併比率代替、錯誤從稅後淨利估CFO，或拿終止營運CAPEX為0來證明整體scope匹配。可作有限值域敏感度，但須清楚與已報原值分開，且不得無效翻正2020/J。
3. **保留原M排序、計算最小條件敏感度**：在無缺值假設下完全復用2025 XLI固定79檔及混合價量資料，不重跑舊九檔來源/整個pool；若J當期同範圍現金流可成立，僅做「J這一列由UNKNOWN→可比較」的M排名局部patch，交資料coverage75/79的新影響、J排位及PAYX是否翻轉，同分與交易資格仍照原M。若無法建立可比margin，J保持不入M可排名，原PAYX/75-79不變，不應偽造選入。2020/J負FCF、原前案完整排序與hash均需原位保持。
4. **局部回歸/報告**：交 `RESULTS/us-2025-j-continuing-ops-fcf-scope-20261109/REPORT.md` + `DESIGN.md` +合法來源/欄位manifest和最少必要測試，至少涵蓋合併正FCF≠持續營運正FCF、CAPEX 0≠CFO 0、2020 J持續負FCF、2025財務期間/同比、期後公布文件不得入2025/11/28、出售資產收現不得充營業現金、相同歷史CIK。兩種hash seed重現及前案2020/2025原結果parity。記錄文件如遇403或隱藏欄位真正不足，列具體欄位與已查來源，再給一個合法的最小後續行動；不因未知全部停擺。
5. **完成門檻與科學決策**：`J_CONTINUING_FCF_SCOPE_DECISION_READY`，報(i)能否合法算同範圍2025與2024 FCF margin；(ii) J 的資料資格影響；(iii) 對2025初步M前五/首名與data coverage的增量或否定；(iv)任何限制及下一個單一步驟。沒有完整可比資料仍可結案為 `DECISION_READY_LIMITED`，切勿把實證失敗寫成positive PASS。

## 非目標及授權
固定2016暖機／2017–2025研究，2026完全SEALED；沿用70%核心ETF＋30%衛星、USD100000現金帳與富邦一般25bps/side成本情境，無實際券商交易。**正式 SIP Raw OHLCV仍NOT_PASSED**；此會計診斷不依賴其Open，亦不去重試QuantConnect/Alpaca授權失敗或CTA舊敏感度。不得重跑CFTC/G、不可擴大完整2017–2025 CAGR回測、不可改原M/正式策略/Champion/FREEZE/LIVE，不付費、不新增帳戶權限或外部憑證、不修改002/003、不碰2026效益。
原 C_AIStock_11 是唯一Writer和排序計算者，只在使用者回原native Codex對話 `do job` 後才算正式受理；fresh核 HEAD/INPUT blob/STATE/TASK與前案 Writer停止，保存真native receipt並同步RUNNING才實作。最多一名**真實可用**配置相容的唯讀SEC財務助手，若無宿主能力就單線；requested L3 SOL_HIGH不等於observed model，未知保持UNKNOWN，不自升L4/L5/L6。本輪到上述限定決策點停止，不自己自動發布下份工單。
