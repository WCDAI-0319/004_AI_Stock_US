# 004 M｜SEC 財報標籤／期間抽取規則的第二歷史截面固定驗證

task_id: us-m-sec-extractor-second-snapshot-20261109
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
task_type: bounded_validation_and_regression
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
task_path: RESULTS/us-m-sec-extractor-second-snapshot-20261109/TASK.md
report_path: RESULTS/us-m-sec-extractor-second-snapshot-20261109/REPORT.md
predecessor_task_id: us-2020-xli-six-sec-m-comparables-20261109
predecessor_status: DECISION_READY
predecessor_writer_stopped: true

使用者2026-11-09同意派工004，承接前案唯一建議：在**另一個事先固定的歷史截面**驗證2020/01/30 XLI SEC六檔修復中確定的標籤、申報期間及FCF符號規則，驗證方法能否跨期適用。前案已DECISION_READY、C11 Writer stopped。目標是 **M財報取數規則的有限跨期回歸驗證**，不是新品質因子、選股最佳化、完整2017–2025收益回測或正式策略採納。

## 歷史截面與抗過擬合界線
- 事先固定**2025/11/28開盤前XLI**為唯一第二截面（沿前案既有PIT持股資料與2025/11/26合格基金申報，及前一已完成交易日的資料截止）；僅使用截至該決策前可得的SEC filing原文，不能用同報告期2025/12/05才公開的N-CSR、之後財報或2026市場資料回填。
- 2025 XLI此截面已在前案被探索、非真正未見樣本外；只能標 **FIXED_SECOND_SNAPSHOT_DIAGNOSTIC / EXPOSED_HISTORICAL**，不得冒稱正式blind OOS。研究開始先提交DESIGN預先登錄發行人挑樣、標籤/期間核對規則與測試、固定已知對照，不讀新排序後再挑人。
- 優先以2020原六檔 AME、CPRT、J、ITW、SNA、JBHT 的當期2025 XLI歷史身分/基金名單為驗證面板：每檔先核是否仍在2025/11/28合資格當期XLI普通股及 ticker↔CIK；若非成分或名稱已變，記NOT_IN_UNIVERSE/ID_CHANGED，不拿後來股票替代。若合格且PIT文件可得，按相同提取邏輯跑，不因結果換樣。為防全都正常造成單一類型自我驗證，按**事先固定的排序方法**額外選不超過三檔：2025當期XLI已核CIK、按CIK字串升序前三個不在原六檔、具合法申報原文者；不按成長好壞或後來股價挑樣，若資料缺失保留缺失不補換。
- 若2025原XLI截面無法和2020對應全部六檔，定義明確可驗子樣本、排除與分母；不得為湊n或當期收益偷擴到新市場。

## 本輪可執行研究與驗收
1. **跨期SEC標籤/期間與首次可得時間**：對合格樣本固定同accession主財報表，抽營收本期及上期同可比期間、CFO與CAPEX（及符號/擷取YTD vs單季 vsFY、52/53週）、財報發布時點、XBRL標籤與US-GAAP/custom tag、貨幣/單位、收入含稅與服務部門/金融服務、合併/持續營運/終止營運區分。沿2020已驗 `RevenueFromContractWithCustomerIncludingAssessedTax`、`PaymentsForCapitalImprovements` 等必要候選標籤，但僅在本期原報表同語義匹配時才採；不得以多個不同期tag拼正值。必要時SEC公開原文交叉比對CompanyFacts，失敗/HTTP拒絕留下證據不無限重抓舊來源。
2. **J負FCF/出售事業回歸**：獨立單元測試固定2020/J的已認證合併FCF USD −502.413m且不符合M正FCF，出售ECR事業現金屬投資現金流不應拉高CFO；2025/J若在池則獨立核其當期口徑與實際正負，不把2020固定負值套到2025，也不得因舊負值而造2025負值。針對SNA合併金融服務營收、CPRT CAPEX重複標籤、JBHT dated alias、AME/ITW收入tag 做適合實際文件的回歸。
3. **最小抽取器與初步M診斷**：只新增/修補**研究用抽取器或局部可重播patch**和測試，明確分2020六檔已封存的輸入及2025固定面板；在2025/11/28已有歷史價量代理/SEC資料時，以原 M (同比營收增長+正FCF margin排名、tie-break) 對XLI做**初步選入/不選入、資料覆蓋、首名是否變更**的敏感度。沒有必要價量則只報財報可觀測，不新抓SIP/缺Open仍可驗財報規則。2020原69/69混合診斷及前後名次精確保留，不能修改舊RANKINGS/AUDIT或報表；禁止以2025已見結果選模型或把此診斷稱為新的alpha收益。
4. **實驗判準**：分樣本來源first-seen、可比欄數/失敗原因、六個舊測試在2020與2025的向後相容、2025跨期標籤與申報跨度錯配率、M排序變動與資料口徑材料性；新增合成負例測試期間錯配、同比比較、YTD/quarter/FY混用、停止營運收益污染、ticker同碼不同CIK、報告晚於交易日時拒絕。以可重現SOURCES/DESIGN/REPORT與測試、CI、SHA/原報告對照交下一科學決策。若2025面板資料少或口徑反轉，採 `VALIDATION_LIMITED` 並提出唯一下一個最小補證，不抄2020數字當2025真值。

## 必要限制/guard
- 2016暖機、2017–2025研究、2026完全SEALED；USD100000連續現金帳與70%核心ETF/30%衛星僅原研究背景。富邦公開佣金25bps/side、G/I/M三模組及下游Allocation/Trading規範全不變。零付費、零交易、零新權限、不碰個資憑證、無借款/放空、不得修改002/003或任何早晚報。
- **已完成的CFTC、G、富邦買力、CTA原始下載、QuantConnect登出與Alpaca401均不重跑/重搜/重試。** 只補可驗SEC filing所需資料。此輪不自動進入全期M策略回測、不出版新Champion/FREEZE/LIVE、不修改正式 SIP 原始OHLCV gate：`FORMAL_SIP_GATE_NOT_PASSED` 恒不變。所有績效僅初步診斷，標 `PRELIMINARY_M_RANKING_ONLY`。
- 原 C_AIStock_11 唯一Writer/coordinator/共用排序計算者，原生Codex同thread `do job`後先fresh核HEAD、INPUT blob SHA、STATE/TASK，記真native receipt及觀測model，單次同步RUNNING後實質研究。若原宿主真有相容唯讀helper最多一名協助SEC原文核對，但不能另開Writer；沒有宿主證據保持單線。L3 SOL_HIGH只requested，L4/5需明示原因、L6封印。
- 本單截止於 `SECOND_SNAPSHOT_SEC_EXTRACTOR_DECISION_READY` 或具體LIMITED並停Writer，交「結果／唯一下一步／接球人」，不自行再發布下一工單。
