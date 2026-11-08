# 004｜2020 XLI 八筆缺價證券 × 合法原始 OHLCV 與退出權益｜受限證據補查

task_id: us-2020-xli-missing-ohlcv-exits-20261108
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
task_type: bounded_source_audit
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
task_path: RESULTS/us-2020-xli-missing-ohlcv-exits-20261108/TASK.md
report_path: RESULTS/us-2020-xli-missing-ohlcv-exits-20261108/REPORT.md
predecessor_task_id: us-m-historical-universe-quality-migration-20261108
predecessor_status: DECISION_READY
predecessor_writer_stopped: true

使用者 2026-11-08「請派工004」，承接前案唯一明確下一步：**優先補查 2020/01/30 XLI 的八筆欠缺20個交易日價量的歷史證券，在合法免費使用條件下盡力尋找未調整 OHLCV、核對歷史發行人/證券及合併退市/收購權益；完成后判斷資料關卡能否過及哪一個最小證據還缺。** 這是證據補查，不是新M訊號、不做2017–2025全期動態品質策略回測、不再跑原G或CFTC。

## 前案與範圍鎖定
- `us-m-historical-universe-quality-migration-20261108` 已 DECISION_READY、C11 writer_stopped=true；兩個截面343筆歷史持股身份對應，原M首選六組有五組改變；2020 XLI 僅55/69(79.71%)有代理20日價量＋可比財報，少一筆才過80%代理關卡；但**六組均未過正式原始20日價量證據關卡**，不能用補上一筆代理就冒稱可正式回測。舊報告/研究價量/測試/負例與2026 sealed均保留。
- 八筆應明確鎖定歷史身份，依前案 `RESULTS/us-m-historical-universe-quality-migration-20261108/RANKINGS.json` 的2020-01-30/XLI/dynamic/rows 的 `QUOTE20_MISSING`：ARNC（Arconic, Inc., CIK 0000004281）、RTN（Raytheon Co., CIK 0001047122）、UTX（United Technologies Corp., CIK 0000101829）、FBHS（Fortune Brands Home & Security, CIK 0001519751）、IR（Ingersoll-Rand plc, CIK 0001466258）、INFO（IHS Markit, CIK 0001598014）、NLSN（Nielsen, CIK 0001492633）、KSU（Kansas City Southern, CIK 0000054480）。**別名/股別/改碼/合併前後身分須核對，不能拿今天相同 ticker 對應別家現股。**
- 20日窗口是2020/01/30盤前的**前20個已完成美股交易日**，依2020 NYSE/Nasdaq日曆固定，不可用2020/01/30當日價量、今日調整後的分拆價格混入「未調整價」。若免費合法提供的其實是回溯調整價、僅每日收盤或不能重發布，標 PROXY_ONLY / RIGHTS_UNKNOWN / NOT_AVAILABLE；不同平台口徑和企業行動需比對，沒有原始資料不填零/人工製造。
- 前案 `RANKINGS.json` 的缺口還有六筆財報不可比，資料/股別邊界不同不能把行情缺口和財報缺口混算。核 8筆當時原 M FCF status、USD5價格及USD10m 20日成交額規格，逐檔記清若補齊價量對現有 URI 首名、原 M 同池排名的材料性；前案壓力假設「已知正FCF但缺價全部合格時 URI 仍居首」僅復用，不得以此替代真實買力及價量認證。

## 本輪四個有限工作包
1. **先審來源與身份**：核 `RANKINGS.json` 與 `SOURCES.json`、歷史Nasdaq ITCH/證交所官方/SEC歷史更名、停復牌、合併及其他合法免費資料的資料授權/覆蓋。列來源網站/API/URL、原始/調整語義、開放查詢與合法下載資格、日期跨度、first-seen/是否事後修正、買賣是否可成交及限制。禁止把NYSE TAQ需訂閱試用當免費全期來源，或以現有Kibot本機僅允許評估的資料越權散布。
2. **實測八檔20日 OHLCV**：優先解決最小一筆完整且當時有可比財報的證券（例如RTN），再核其餘七檔；有合法無料來源才抓，保存原資料於Git忽略 `DATA/local`，Git只放安全manifest(來源／日期／hash)與衍生的可重播布林/統計，避免版權不明價格全文。以最小必要對照確認未調整 OHLCV,整交易日、一致股別、真成交量，驗原價格／成交額門檻，更新這一研究版本的2020 XLI覆蓋率55/69與正式quote gate，不能覆寫前案檔案或假稱已達80%。若確有合法原始來源可擴至六組，要先說明是否在本工單取用範圍，不能因此無界擴充全市場。
3. **退出與公司權益**：對八檔中後續退市、合併/換股、分拆與改碼者按發行人 SEC 8-K/8937、公開交易條件與實際生效日列事件、現金/子股處理、殘股和券商交割限制。原本2020證券身份與2025另一證券不可混帳。沒有足夠資料只能標 RIGHTS_UNKNOWN；可核的公司事件不等於完成完整每日總報酬行情。
4. **決策與可重播交付**：在 `RESULTS/us-2020-xli-missing-ohlcv-exits-20261108/REPORT.md` 交八檔逐筆證據表（可得/缺項/阻擋理由）、至少已找到來源的真實實測日期/內容hash、資格重評與對URI等原M首選的影響、券商/公司權益未證處、下一個最小合法資料解法。新增 `DESIGN.md`/manifest與必要局部程式/單元測試，列實際CI狀態。結論只能是 RAW_PRICE_COHORT_GATE_PASSED_WITH_EVIDENCE / PARTIAL_SOURCE_LIMITED / RIGHTS_BLOCKED / NOT_FOUND_EXHAUSTIVE；前案兩截面與2026不能變回已認證的全期alpha。
- 若免費來源找不到：須實際查合法替代服務、官方檔、SEC記錄並交有證據的最長可用期間、具體不足字段/授權；不要只是「仍待補」，但也**不能**用付費、信用卡、外部秘密/連線、非法爬取或繞限制來宣稱解決。有限工作範圍可到可審決策點停止，不能為搜全美股而無限擴張。

## 限制與原生分工
同一Repo只有原C_AIStock_11一位Writer/coordinator，主要一條線。若宿主已驗同級相容的唯讀helper且真正可分包，最多一位唯讀處理來源合法性/證券身分；C11唯一帳務與報告Writer。使用者需回**原 C_AIStock_11 Codex thread `do job`**；發布者只寫新 INPUT/STATE/TASK，沒有原生接收不能將 RUNNING 為真。首次受理查 HEAD、INPUT blob、STATE與新TASK並保存真native回執。L3/SOL_HIGH只是requested，不冒充observed。
2016暖機、2017–2025研究、USD100000連續帳本/70%ETF+30%衛星、富邦牌告25bps/side/滑價研究費率及G/I/M分工不動。2026完全封存。不重跑CFTC/前案50/81/86帳戶，不修改002/003、不付款或新訂閱、不交易不借款不放空、不接入私人憑證、不自動Champion/FREEZE/LIVE、不發布下一任務。完成時記C11 writer_stopped及一個有證據的下一步。
