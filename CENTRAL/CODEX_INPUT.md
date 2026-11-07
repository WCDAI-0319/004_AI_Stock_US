# 004：使用者決定標的池；研究每日買／賣／加減碼與部位優化

task_id: us-curated-universe-trading-research-20261107
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
executor: C_AIStock_11
writer: C_AIStock_11
publication_status: PUBLISHED_NOT_ADMITTED
native_codex_started: false
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
task_path: RESULTS/us-curated-universe-trading-research-20261107/TASK.md
report_path: RESULTS/us-curated-universe-trading-research-20261107/REPORT.md
work_class: L3
requested_main_profile: SOL_HIGH
predecessor_task_id: us-theme-quality-data-ready-20261107
success_gate: HISTORICAL_TIMING_RESEARCH_DELIVERED

**使用者最新澄清為準**：「004 挑股邏輯限縮甚至由我決定，但挑股後的每日買賣決策要由004給出建議；現在可以做的是由歷史資料回推類似情況的買賣策略優化。」

任務由原先「替使用者自動找出全市場／主題的優質股票、先補全部資料」**正式改成「使用者核准有限ETF及個股池後，由004用免費可用歷史行情研究進場、加碼、減碼、退出、再入場、核心/衛星比例與現金停泊，形成每日建議規則」**。當前主題如半導體、AI、電力、資料中心、GLP-1/減重、抗癌、生技、太空；使用者的QQQM、SMH、NLR、SGOV、LLY、ETN、VRT、AMGN、BNTX等作研究候選例子；**不是已核目前實際庫存，也不是2017年前已知名單**。2026才上市／有代碼重用之標的不得接入2017–2025歷史。主題和標的後續由使用者直接指定或授權修改，004不可擅自把選股目標擴回數千美股。

**請現在就用2016暖機及2017–2025現有Stooq等合法免費行情開始真實歷史交易策略回測**，不要等全市場全部股票、每檔退市資料或全產業PIT基本面。必交首批真回測的逐年、CAGR、MDD、成本/換手/現金拖累、持有/QQQ/SPY對照、時序買賣記錄與可重跑程式；比較買賣/再進場、趨勢×波動、核心衛星×停泊、交易頻率×富邦成本交互，並從客觀歷史類似情況評估跌深反彈／趨勢轉弱／強勢續漲的操作，不要只交資料核對或空泛計畫。上市時間/缺價/拆股/股息及事後名單偏差分層揭露，必要只補影響所選標的的免費來源，局部標的資料不足時先交可研究子池結果。

成本沿004原契約：USD100,000連續帳戶、富邦複委託公開一般網路佣金情境25bps單邊而非台股35bps或不明真實個人費率；另給成本/滑價敏感度及買力、結算、未成交情境；2026封存且無實際交易。不可將今天選的標的當歷史已知贏家，需標註使用者當前清單的歷史回溯只是在比較**條件式買賣時機**，不認證全市場選股alpha。

具體研究順序、硬驗收、授權與回報見同TASK。原 `us-theme-quality-data-ready-20261107` 已在原生受理前標記 SUPERSEDED，不要執行其動態品質選股資料建置內容。沿用原C_AIStock_11 native thread唯一Repo Writer，完成後Commit/Push、測試、讀回；GitHub派工不等於原生接受或實際研究。無付款、無信用卡/入金/KYC代填、無實盤、無跨002/003數據、不擅Freeze/Champion。
