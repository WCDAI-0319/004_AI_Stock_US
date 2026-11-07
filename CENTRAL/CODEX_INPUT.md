# 004 美股研究資料建置｜零成本開研驗收

task_id: us-research-data-ready-20261107
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
executor: C_AIStock_11
writer: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
task_path: RESULTS/us-research-data-ready-20261107/TASK.md
report_path: RESULTS/us-research-data-ready-20261107/REPORT.md
work_class: L3
requested_main_profile: SOL_HIGH
predecessor_task_id: us-complete-market-data-20261107
success_gate: DATA_READY_TO_START_US_RESEARCH

唯一成功是資料建立結束，可以開始研究。預算 NT$0，2016 暖機、2017–2025 回測，2026 封存。範圍是 Nasdaq、NYSE 普通股與合格 ADR，以及包含 NYSE Arca 的主要交易所 ETF。依歷史當時可得的股價、成交額及可交易狀態篩選，不使用現今名單回填。初始股價 USD 5 及 20 日平均成交額 USD 1,000 萬，須驗門檻敏感度。

優先核 Alpaca 和其他真正免費的歷史行情，確認全期覆蓋、退市、價量口徑與合法下載。通過後選單一主要行情來源，搭配可信的歷史證券身分及公司行動，建立可重現的每日股票池和 OHLCV 資料庫。Stooq、Kibot、DoltHub 只保留既有成果，不作新階段逐檔拼補。必須實測 2017、2020、2023、2025 的歷史股票池，涵蓋上市、退市、改碼、普通股及 ETF。從原股票池算出動能、成交量及 20／60／120／252 日均線，輸出實際選股排序。局部來源、免費帳戶或 CI 不構成完成。

由原 C_AIStock_11 自主執行合法免費的來源查核、正常瀏覽器操作、下載、資料處理、程式修改與測試。不得付費、綁信用卡、入金、繞過限制、違反資料授權、交易或用 2026 行情選參。無符合要求來源時以條款及實測紀錄說明，保留原股票池及上一輪全部資料和成果。
