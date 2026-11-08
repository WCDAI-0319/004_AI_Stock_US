# 004｜2020 XLI QuantConnect 原始SIP日線驗證

task_id: us-2020-xli-sip-raw-validation-20261108
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
task_type: bounded_source_validation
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
task_path: RESULTS/us-2020-xli-sip-raw-validation-20261108/TASK.md
report_path: RESULTS/us-2020-xli-sip-raw-validation-20261108/REPORT.md
predecessor_task_id: us-2020-xli-missing-ohlcv-exits-20261108
predecessor_status: DECISION_READY
predecessor_writer_stopped: true

使用者 2026/11/08 明示「請派工004」，承接前案唯一下一步：用合法免費且確有權限的QuantConnect雲端/AlgoSeek歷史SIP日線與DataNormalizationMode.Raw，優先驗RTN（舊Raytheon CIK0001047122）及舊IR（Ingersoll Rand plc CIK0001466258）於2020/01/30盤前前20個完整美股session（2019/12/31—2020/01/29）的未調整原始Open/High/Low/Close/Volume，再核與前案CTA綜合HLCV。只有兩檔通過後，才可在本任務有限延伸到2020 XLI固定69檔的原始價量+可比財報覆蓋關卡。使用者自行於原C_AIStock_11對話do job；本GitHub發布非原生開工。

前案 us-2020-xli-missing-ohlcv-exits-20261108 已DECISION_READY，Writer停止。已得8/8歷史證券的20日CTA綜合HLCV和NYSE場內OHLCV，混合診斷63/69(91.30%)，原M首名URI不變。但正式綜合OHLCV未驗，不能把NYSE場內開盤與CTA全市場HLCV拼接，也不能把63/69混合數字升格為原始全市場行情。舊來源報告、CTA_AUDIT、公司行動及測試全部原位唯讀；禁止重跑CFTC/G或新全期策略回測。

一、資料權限先決：由原生宿主實查QuantConnect免費Cloud Research/Backtest是否已可合法使用AlgoSeek US Equities日線、原始Raw語義、已退市證券及historical SecurityIdentifier。要記來源官方URL、資料版本、帳戶/hosting權限可用性、是否需費用與再發布限制。沒有已授權雲端session或provider必須登入/付費時，明記 NOT_CONNECTED / PAID_ONLY / RIGHTS_UNKNOWN 與能合法取得的最長期間；不能要求登入密碼、token、建立付款方案、繞服務限制，不能以宣傳頁聲稱真的抓到資料。可另外實測至多一個合法免費官方同口徑替代來源，避免無止境搜尋。

二、兩檔精確驗證：原2020年RTN及舊IR必用當時歷史SID/CIK及上市市場，不能拿2026後同ticker股票或現RTX、新IR取代；固定20日期、交易所休市、full trading day、盤前資訊截止、Raw未調整含上市/退市語義與corporate actions。按單一合法的SIP consolidated bar核20日Open/H/L/C/Volume，逐欄對照CTA已驗HLCV與差異/版本，說明常規/盤後成交時段差及修訂；記精確source receipt及hash，原始受限制數據留DATA/local，不上傳付費/不許公開再發布的原始行情。必須有真實可驗證開盤，不得拼場內價替代全市場Open；兩檔本身若無合格原始日線就停止擴池。

三、有限擴池：兩檔PASS且同一免費來源可用，再驗2020/01/30 XLI 69個當時合資格歷史證券是否達原始20日OHLCV且SEC財報PIT可比至少56/69(80%)。分開報正式與代理的分母/缺價/缺財報，原樣保留原M評分、產業與價量資格，不補缺值、不重排參數或挑後見股票；其餘5截面、2017–2025全期帳戶與新alpha研究不能在本案自動展開。

四、權益及科學決策：復用已核8檔公司事件（RTN換RTX 2.3348股、舊IR拆分新IR及TT等），區分historical raw price、退市/換股、現金碎股、富邦入帳未知。若缺實際券商權益和調整細節，保持 RIGHTS_UNKNOWN，不能聲稱正式全期可交易績效。報告需包含精確來源/授權/歷史SID、20日對照、若驗證通過的69檔coverage/是否PASS、具體阻塞與一個合法下一步；可回報SOURCE_LIMITED或PAID_ONLY_BLOCKED並真實說明。程序和CI/單元測試有憑證才報PASS。

護欄：只改004新TASK/REPORT/DESIGN/SOURCES和必要局部測試；2016暖機、2017–2025研究、2026 SEALED、美元十萬現金帳與70%核心ETF+30%衛星、富邦公告25bps/side及滑價原基線不變。零付費、零實際交易、零借款放空，不改002/003，不自動採納Champion/Freeze/LIVE，不建立新工單/排程。主Agent唯一Writer C_AIStock_11，可有至多一位宿主真實可用且配置相容的唯讀來源助手；未驗證就單線。原生受理後必須fresh核HEAD/INPUT SHA/STATE/TASK、同步真RUNNING receipt再實作。requested L3/SOL_HIGH不是actual observed。
