# 004 M｜2020 XLI 六檔 SEC 同申報財報口徑補核 × 不依賴 Open 的初步排序

task_id: us-2020-xli-six-sec-m-comparables-20261109
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
task_type: bounded_fundamental_extraction_and_regression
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
task_path: RESULTS/us-2020-xli-six-sec-m-comparables-20261109/TASK.md
report_path: RESULTS/us-2020-xli-six-sec-m-comparables-20261109/REPORT.md
predecessor_task_id: us-2020-xli-sip-raw-validation-20261108
predecessor_status: DECISION_READY
predecessor_writer_stopped: true

使用者2026-11-09（台灣時間）明確指示：「依最新 Roadmap／Spec 派工 004：接續不依賴 Open 的 M 初步排序，先核 2020 XLI 六個財報缺口 AME、CPRT、J、ITW、SNA、JBHT 的 SEC 同申報原文、抽取期間／標籤與回歸測試。原文有可核數值，J 保留負 FCF 及出售事業口徑。沿用既有 CTA，不重做舊敏感度、不重搜已失敗來源、不新增費用或權限；只報初步研究，正式 SIP 門檻不變。」

## Scope / fixed evidence
- 僅 2020-01-30 盤前 XLI 69個已核歷史身份分母、財報可比六檔；固定 2019/12/31–2020/01/29 已完成交易日之既有 CTA 綜合HLCV；**初步M排序只需要當時可得的歷史收盤與成交額，不依賴不存在的綜合Open**。綜合原始Open與正式SIP Raw 20日OHLCV仍 NOT_PASSED，不得改成PASS、不得將場內Open拼成綜合Open。
- `RESULTS/us-m-historical-universe-quality-migration-20261108/RANKINGS.json` 的 2020-01-30/XLI 六筆 MISSING_COMPARABLE 原判斷保持可追溯。公司/CIK/待查SEC accession:
  AME 0001037868, 2019/11/01, 0001193125-19-281864；
  CPRT 0000900075, 2019/11/25, 0000900075-19-000028；
  J 0000052988, 2019/11/25, 0000052988-19-000069；
  ITW 0000049826, 2019/10/28, 0000049826-19-000103；
  SNA 0000091440, 2019/10/17, 0000091440-19-000022；
  JBHT 0000728535, 2019/11/01, 0001437749-19-021195（注意前案JBHT為dated alias，勿按空alias當無身分）。
  *以上僅是前案manifest線索，不保證每個當期可比期間和標籤都正確。必須逐件核同accession申報原文及其前同比期間/同口徑，不能強行拼不同報告列數。*
- 前案 `us-2020-xli-sip-raw-validation-20261108` 已 DECISION_READY、writer_stopped=true，QuantConnect未登入、Alpaca 401；沒有新SIP准入，原 `formal_consolidated_ohlcv_gate`=NOT_PASSED。禁止重搜/重試前案已失敗的精確URL/provider、CFTC、原G防禦/買力實驗、原兩截面名單與舊CTA敏感度。SEC同申報原文是真正**不同的必要工作**，可以按官方EDGAR accession/附件精確核讀，不受SIP源受阻影響。
- 2016暖機、2017–2025研究、2026 SEALED；初始USD100000單一現金帳、70%核心ETF/30%衛星、富邦公告25bps/side研究費率不變。G控總市場風險、I發行人事件、M品質；下游Allocation/Trading不可自行新增策略。**本輪不跑新的全期收益/選股最佳化，不修改正式M/G/I，不自動Champion/Freeze/LIVE。**

## Work packets: verify → minimal change → paired regression
1. **逐檔SEC原始申報/標籤/期間核對**。對六檔各自核當時已發布的原申報和必要原件表、同一 accession 財報項、unit USD、period start/end、Q/YTD/FY語義、form/acceptance timestamp、標準與extension XBRL標籤，以及 prior-year comparable 的同口徑期間；精確分營收、營運現金流CFO與資本支出CAPEX及成本/處分收益，不能把累計YTD與單季、季度/全年、持續營運與含已終止營運或出售事業收入混用。原文若有數值，先確認適用期間/分母與符號，再以來源定位/截取數值與稽核記錄修復，不能一律因CompanyFacts標籤空缺就判無值；反之找不到適合的可比值就明示 UNKNOWN，不造零或一組新口徑代替。
2. **特別J規則**。J (Jacobs Engineering, CIK 0000052988) 原件涉及出售事業/已終止業務的口徑；原始CFO/CAPEX、承接比較期間與收現/資產出售收益逐項明列在檔，按已披露會計分類計算。若原期間 CFO−CAPEX 為負，必須保留負 FCF、保持原 M 正FCF門檻下 **NOT_ELIGIBLE**，不能改正值/取絕對值、把出售事業價款算營業現金或轉成增益。若不同口徑有衝突，出具標籤與財報表格的橋接及敏感度，不拿單一有利口徑改原 M 基準。
3. **初步排序及對照**。沿用已封存CTA 20日綜合High/Low/Last/Volume、歷史ticker/CIK、固定2020 XLI 69檔、原M的「同比營收成長 + FCF margin」名次等權、正FCF資格/原XLI ETF fallback及原流動性門檻。只在新研究namespace產修正候選資料與排名，保持前案原RANKINGS.json與REPORT原位；逐檔顯示舊MISSING_COMPARABLE→新狀態、選入/排除理由，原URI首名是否改變、前五、同池等權/流動性對照的選股資格差，不宣稱回測Alpha；**先有數據再判URI是否維持，不預設**。若可比財報六檔全部通過但其中J負FCF，必須計入財報可觀測而不進M正FCF名單。原63/69是混合CTA＋代理財報視角，任何補後覆蓋率均須標 `PROXY_MIXED_DIAGNOSTIC`，不能宣稱正式SIP/原始OHLCV通過。
4. **回歸測試及審計交付**。凍結六檔原始accession與2020-01-30 first-seen規則，測舊六筆空值、正確期間/標籤橋接、J負FCF與出售事業不得翻正、不可預知後日財報、2020歷史別名JBHT及券商不涉及、原M同分tie-break、舊CTA身份及資料hash完全不變、原數值可重播（避免修一檔影響其它63檔），不同Python hash seed對結果一致。留一張6×(revenue/CFO/CAPEX/sign/PIT/source)可審核矩陣，原值→新值、影響名次與排名前後差、測試/CI與一個資料證據下一步。原文取數或文件HTTP阻擋須有來源、時間與替代合法既有檔，不反覆重抓已失敗端點。報告 `RESULTS/us-2020-xli-six-sec-m-comparables-20261109/REPORT.md` 必須分 `PRELIMINARY_M_RANKING_ONLY` 與 `FORMAL_SIP_GATE_NOT_PASSED`，是否改善初步資料可比性與改順位要有數字；無補證則保留明確來源限制/下一最小動作。

## Bounded responsibility
僅原C_AIStock_11可寫004 Repo的新TASK、局部SEC原文抽取程式/測試、design/source manifest；同M排行榜只有一個Writer/計算者。若宿主真可用且相容，可最多1位**唯讀**助手分SEC filing accession核讀（不寫或修改共用檔）；無原生工具就單線。使用者將於原 C11 Codex thread `do job`，發布者不啟動原生研究；開始前C11重新核HEAD/INPUT blob/STATE/TASK、真native receipt同步RUNNING後才能寫入。requested L3 SOL_HIGH只是建議配置，observed不明記UNKNOWN，禁擅自升L4/5/6、禁付費/外部帳密/實盤/借款/放空、禁改002/003和2026封存。
