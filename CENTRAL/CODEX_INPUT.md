# 004 美股歷史全市場研究資料建置｜唯一最終目標

task_id: us-complete-market-data-20261107
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
executor: C_AIStock_11
writer: C_AIStock_11
publication_status: PUBLISHED_NOT_ADMITTED
native_codex_started: false
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
task_path: RESULTS/us-complete-market-data-20261107/TASK.md
report_path: RESULTS/us-complete-market-data-20261107/REPORT.md
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
predecessor_task_id: us-pit-universe-gap-reconciliation-20261107

使用者明示：不要「教一動、做一動」、不要在有限來源結果每輪重問GO。本次原 004 Codex 的**單一任務唯一成功驗收**為「2017–2025 全美股股票＋ETF 歷史每日可投資股票池、正確身份及可用 OHLCV／成交量已建置，能開始全市場動能、成交量、均線策略研究」。除真正不可跨越外部/使用者授權界線外，原 Writer 在同 TASK 內自己連續調查、合法取得免費資料、修補缺口、建立每日母體/PIT和資料面板、測試與重現，直到通過可驗研究資料准入；不為 827 symbols、一個 ZIP、Tape C截面、某單一來源錯誤或局部測試交付就自行 COMPLETE。內部候選與失敗留同 TASK 增量 checkpoint，可在原會話原生續作，沿用既有適任Agent，唯一Writer，不開平行主要工作。

前案 us-pit-universe-gap-reconciliation-20261107 已真正 COMPLETE 且 writer_stopped=true，原 TASK/REPORT/CI/Repo 狀態與 Stooq 本機 ZIP 保留。沿已存 Stooq 16,297,831 rows、CTA A/B 827差集、Nasdaq Tape C部分歷史、退市和別名樣本，而不是重新下載或重掃。需要證券身份與全部交易日可投資名單，並把退市／改碼、IPO、停牌、調整與未調整價格、公司行動及資料來源可得時點建立為可重播資料集；各年/市場/類型的缺口用有分母數字評估，補合法免費來源直到能不依靠倖存者名單做全市場選股。完整進度、schema/manifest、真正測試及單一成功門檻只見同 TASK。

此處批准 004 範圍內一切**合法且免費**的正常瀏覽器操作、公開資料下載、API/ZIP/資料庫整合、修補與測試（包含正常網站使用者互動）；只用個人研究合法授權的資料，不得用未授權/上游未允許的資料。原有限制仍在：沒有付款/付費訂閱/信用卡、不能繞過 CAPTCHA、認證、限制或侵犯供應商條款，不洩露個資/金鑰/受限原行情，不動 002/003 的金融資料、不開實際券商交易、不讀取2026資料作研究、不做模型 Freeze/Champion。若唯一可行來源需要超出本授權的金錢或不可合法取得，回報精確不可解的事實，不能捏造 READY。

GitHub 發布只是 PREPARED_PENDING_NATIVE_ACCEPTANCE；本對話目前無直接喚起原 Codex 的工具。由原 C_AIStock_11 的 native thread 實際接受並留下回執，才能將新工單標 RUNNING。不要因啟動缺口再次建新 Agent 或把文件發布當已執行。
