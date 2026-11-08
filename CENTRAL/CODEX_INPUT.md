# 004｜機構資金回流 × G 提前再入場｜跨訊號增量驗證

task_id: us-institutional-flow-g-reentry-20261108
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
task_type: bounded_research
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
task_path: RESULTS/us-institutional-flow-g-reentry-20261108/TASK.md
report_path: RESULTS/us-institutional-flow-g-reentry-20261108/REPORT.md
predecessor_task_id: us-gim-exit-reentry-timing-20261108
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true

使用者 2026-11-08 同意並指示003與004同步透過GitHub派工，研究「大型機構資金回流能否先於舊G恢復訊號，推動更早分段買回，減少反彈錯失」。**本任務針對004美股，不要將台股官方每日外資買賣超當成美股資料，也不能聲稱美股每天有等價的外資買賣超指標。** 使用者想在真正大資金進場而原G尚未trigger時至少開始跟進，是待驗證研究假說，不是無條件強制買入授權。

**明確承接並保留負結果**：前案 `us-gim-exit-reentry-timing-20261108` 2017–2025 19個G防禦窗口、50配對帳戶，早退+分段再入使G策略CAGR由11.33%升至13.04%、MDD改善至-17.69%，但仍落後無G品質長抱17.41%；2020年前案G原回補延遲170交易日，2022短暫修復反而在後續再跌，均不可只挑成功案例。前案是DECISION_READY_NEGATIVE、Writer stopped=true，所有序列、基準、來源與TEST/CI保留；不繼續同一組 VIX/均線微調。既有三模組 G/I/M：G控制總曝險與再入，I公司事件，M個股基本面，Allocation/Trading純執行，不增第4個決策模組。USD100,000、2016暖機、2017–2025連續研究、70%核心ETF/30%品質衛星、富邦25bps/side公告佣金情境與10bps滑價、買力A/B已有獨立驗證、2026全封存。絕不借款放空/實單/費用資料或Champion/Freeze/LIVE。

**優先研究來源：先證資料能在當時真實得知，才談效果**
1. 美國沒有TWSE式每日全市場外資買賣超。分開盤點/免費實測：(i) CFTC COT（例如S&P500/Nasdaq相關期貨的大交易者、asset manager/leveraged funds的類別及淨持倉、分類制度、合約/legacy/disaggregated/TFF相容），COT是每週二部位、通常週五發布，不能用週二當天資訊下單；(ii) ETF發行人當時發布之申購贖回/份額/淨流量，在當時可查的原始每日日誌與發佈時點，不能從2026最新ETF成分/修正後AUM推算為當時已知；(iii) 股市價格×成交量×市場廣度之累積/擴散型「機構參與代理」，**此為價格衍生指標，不是實測機構買超**。SEC 13F季頻且通常延後公開，不適合作快速reentry；無歷史PIT原件即當低優先/否定。
2. 針對每個候選列 source official URL/資料產品/授權、2017–2025最長連續覆蓋、實際交易日期與首次發布時間、修訂/vintage、文件hash、ticker/期貨合約換月映射、是否前視、可否在下一個盤前使用；不購買資料、不拿2026新聞或績效調參。至少一個有源、有時間、有真實歷史序列的訊號才進正式配對；其餘可以在受限資料窗口做標PROXY的診斷，不以虛構 flow=0。
3. 驗證是否提供原G趨勢/波動/廣度/信用之外的**獨立訊息**，分離「行情漲後追買」與「流入先行」，評估與原G的相關、當時首個可知時點的相對領先、回撤修復及未來1/5/20個交易日的有效性；CFTC週次資料需考慮信號階梯與後知，ETF flow不能把AUM價格變動當真新現金流入。初步資料不支持就停於有證據的負結論，不進無限新資料搜尋。

**預先登錄有限 G 候選及同帳戶矩陣**：
4. A 原G、B 前案早退＋分段再入（G=13.04% proxy）、C 新資金流「強烈回流→在現有G風險邊界內提早**分段**恢復曝險」、D 原G/新G×資金流訊號與市場廣度/價格已知風險交互；以2×2「有無資金流快速回補」×「舊退出/前案早退出」、原G恢復與早分段作必要分層、無G長抱對照；只在原訊號不足但真可知資金回流時允許受控先補部分倉位，不能把I單一發行人利多當G全市場買進或把Trading變擇時器。對2020回補改善與2022假警報惡化必共同記錄，不能偷用市場底部。
5. 所有策略同一歷史可交易母體、同一GIM固定M與I、原70/30、USD100,000連續帳本、富邦在途買力B與必要嚴格A、佣金/Section31/滑價0/10/25bps；只重算受新訊號改變的帳本，原50前案精確復用。輸出進出日及是否真早於原G、錯過反彈、假警報與回撤風險、再減碼、交易票、買力、現金拖累、CAGR/MDD、逐年、期末資產、2017–2021/2022–2025分段與無G比較，並做 flow×G 原有訊號的log-wealth交互分析。
6. **證據控制**：CFTC的每週資料不可能每天即時跟隨大舉買入；不能前視；歷史未記錄之ETF/機構交易也不能事後從行情反推稱外資。只有與原G相比扣費後跨期有穩健增量、未在2022類假反彈付出過多代價且相對無G具有可解釋優勢，才建議獨立新候選供後續研究；否則留下不具增量的來源/報酬負證據。**本輪不自動採納策略**。可用免費PIT資料若不足，誠實回報最長合法窗口、能驗/不能驗、替代有效代理和下一最小資料行動。不可用2026封存數值擬合。

**單一決策交付**：交 `RESULTS/us-institutional-flow-g-reentry-20261108/REPORT.md`、同TASK及正規 manifest/設計預登錄/重播程序/單元測試及必要CI證據。報告先列「哪些資金流指標在當時能提前觀測、比原G早幾日、提早買回有沒有提高2017–2025淨複利、假警報及成本有多大」，數字清楚、不能把資料缺口改成零或虛構成功。若沒有可支援高品質完整回測的訊號，交來源稽核完成的科學決策點與負結果，而不是無限循環搜尋。

**原生派工**：原C_AIStock_11唯一 Writer及共享USD帳本coordinator；原實際state DECISION_READY_NEGATIVE且writer_stopped=true。沿原Codex thread由使用者 do job 才能受理新工單，C11應先同步真 native receipt/RUNNING，保持 requested L3/actual host observed分開。最多分一位唯讀 CFTC/ETF來源PIT助手+一位唯讀G事件時間診斷助手，只有原生宿主確有兼容agent與合法工具才用，否則C11單線。未驗證的automatic routing不能謊報。不得修改002/003、任何固定台股模擬、私人券商或早晚報、新權限或任何實盤。
