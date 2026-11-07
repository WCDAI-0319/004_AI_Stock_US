# us-research-data-ready-20261107

task_id: us-research-data-ready-20261107
status: BLOCKED
writer_stopped: true
native_codex_started: true
accepted_input_blob_sha: 9eb7cd9846fd3cecf81fa413ea06eb5f34da5967
native_turn_started_at: 2026-11-07T09:13:51Z
accepted_at: 2026-11-07T09:25:20Z
report_blob_sha: 648547bc8d5e8776bb28d488255485f0a967ae63
checkpoint_at: 2026-11-07T12:19:03Z
full_universe_research_ready: false
formal_blocker: FREE_PRIMARY_OHLCV_NOT_ADMITTED_AND_DAILY_PIT_UNIVERSE_INCOMPLETE
writer: C_AIStock_11
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1b549-20e1-7580-aee2-956e016c2d44
work_class: L3
requested_main_profile: SOL_HIGH
success_gate: DATA_READY_TO_START_US_RESEARCH

沿原 C_AIStock_11，前案在 `389cb65d29488b502b4fca6ae8665dcd980ec85c` 保存，狀態 BLOCKED 且 Writer 已停止。原資料、程式、回執及 INPUT 可按該提交復原。此階段仍由同一對話執行。

## 執行順序

- 先核 Alpaca 的零成本 SIP 權利及正常存取，再測可比免費來源。來源按 2016 暖機、2017–2025 歷史範圍、退市、原始價量口徑、個人本機保存與演算權分別驗收。
- 來源通過後選單一行情來源，再接歷史上市、改碼、退市、停牌、證券類別與公司行動。保留截至決策時已知的資格及有效日期。
- 在 2017、2020、2023、2025 用獨立歷史截面檢查母體、可交易狀態及缺列，涵蓋 IPO、退市、改碼、普通股、ADR、ETF。研究範圍為 Nasdaq／NYSE 普通股及合格 ADR、主要美股交易所 ETF。
- 從合格資料庫直接重播上述日期的實際排序。用決策日前已完成的資料算動能、成交量、20／60／120／252 日均線。初始篩選 USD 5、20 日平均成交額 USD 1,000 萬，另對較低及較高門檻報名單與排序變化。2026 封存。
- 只有來源、覆蓋、身分、日期、訊號與重播均通過才可宣告 DATA_READY_TO_START_US_RESEARCH。候選、試帳或 CI 只作各自的證據。

## 分工

已核同一 Codex 對話與本輪使用者原指令。宿主列出主 Agent 正在執行，沒有可復用的閒置 Agent。允許一次 L2 唯讀獨立查核 Alpaca 以外的免費價量來源，避免主 Writer 在 Alpaca 授權與歷史名錄調查時重複查找。請求配置為 TERRA_MEDIUM、gpt-6.1-terra、medium。子工作僅回傳來源與判定，由主 Writer 核採、寫入及驗證。

宿主回執為 `/root/free_price_sources`。已收到其原生完成事件，主 Writer 重查 Twelve Data、Tiingo、Databento 與 QuantConnect 官方來源並自行執行公開試用測試。實際子模型未另獲宿主觀測回執，維持 UNKNOWN。

## 本輪結果

Alpaca 無現有登入或授權憑證，匿名 2016 SIP 回 401。Twelve Data 試用的 AAPL 有全期 2,514 筆，SIVB 回 401。四個年份已對照現有官方截面與樣本事件。正式單一行情來源、逐日名單與真實排序均未驗收。詳見 [報告](REPORT.md)。

## 2026-11-07 使用者 Go next：同工單續辦指令（非已執行）

最新使用者授權原 C_AIStock_11 繼續同一任務、不逐動詢問 GO。**優先以 QuantConnect 免費雲端回測與研究資源，驗證 1998 起防倖存者偏差的 AlgoSeek 美股日線、逐日 Coarse Universe、公司行動與穩定證券身分。** 免費雲端可行時，不應堅持本機付費整包才能開始研究。仍須另外驗證 ETF／ADR 是否能由同平台免費資料合法覆蓋、2017/2020/2023/2025 真歷史排序，否則不得宣稱 DATA_READY。前案狀態 BLOCKED/Writer stopped 是真實歷史快照；本段只是新的 continuation 請求，**原生受理前不得標 RUNNING**。

完整驗收、免費帳戶／身份保護、資料來源與替代停止條件見 [同工單續辦文件](CONTINUATION_20261107.md)。沿用本 task id、原 native thread、唯一 Writer 與既有 INPUT，不建新主單、不重下載 Stooq、不復活逐檔拼補。

原 C_AIStock_11 已在本對話實作續辦的來源核對、瀏覽器查驗和驗收程式。QuantConnect 工作台未登入，真實雲端執行仍待免費帳戶登入。Twelve Data 的退市目錄覆蓋與 SEC MIDAS 的限制同時記入報告，未升為正式來源。原受理欄位及唯一驗收門檻維持。

已另完成固定小名單的探索性日線訊號驗證。詳見同工單報告。全市場驗收仍為 BLOCKED。
