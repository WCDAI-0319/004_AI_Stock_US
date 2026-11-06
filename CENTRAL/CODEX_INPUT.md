# 004 免費美股＋ETF 歷史行情取得｜延續同一 Codex

task_id: us-free-ohlcv-proxy-and-universe-20261107
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
executor: C_AIStock_11
writer: C_AIStock_11
publication_status: PUBLISHED_NOT_ADMITTED
native_codex_started: false
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
task_path: RESULTS/us-free-ohlcv-proxy-and-universe-20261107/TASK.md
report_path: RESULTS/us-free-ohlcv-proxy-and-universe-20261107/REPORT.md
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
predecessor_task_id: us-market-data-acquisition-20261107

使用者再次授權 C_AIStock_11 於**原 Codex 會話**持續尋找免費且合法、可實際下載的美股與 ETF 歷史行情，2016 暖機，2017–2025 研究；可下載及保存免費資料於本 Repo DATA/local，不得購買、付款、繞權限、隨意註冊或傳出憑證。前一工單 us-market-data-acquisition-20261107 已 BLOCKED/writer_stopped=true，沿其報告與合法已取得來源繼續，不篡改舊 INPUT/STATE/TASK/CI 歷史。

**重要修正：先有可以跑的代理資料，再追求正式完整全市場**。單一免費來源無法覆蓋全部退市、Ticker identity、PIT 或 2017–2025 股息，不能使可獨立執行的合法狹義 OHLCV 歷史研究停擺；但不能把代理偽稱完整或正式策略績效。須實際試下載、核許可、日期和列數/hash，不只列候選。先核 Stooq 個人使用資料、GitHub Johnbrick123/sp500-data、Hugging Face AmirTrader/YahooFinance、Tiingo $0 免費限制，再補其他新來源；新候選的上游 Yahoo/Tiingo 授權必查，不可只信 MIT 元資料。QuantConnect Free 雲端研究與資料下載非同一能力，完整付費資料及最近一年免費樣本不算解決 2017–2025 的方案。

找到可合法研究的資料即進行必要的 QQQ/SPY／較小 universe 日線讀取與 USD100,000 富邦費用情境 proxy baseline，不受完整美股主檔的 Gate 限制；同時繼續蒐集合法免費的所有股票與 ETF 歷史 / delisted / PIT / corporate actions，直到可取得或有可核實的限制。正式採納仍嚴格，2026 不參與調參。本任務具體工作、准入分級、免費禁令及回報見同 TASK。

在原 native Codex 會話受理前，GitHub 只有 PUBLISHED_NOT_ADMITTED，native_started=false。所有實際結果回本 AI 選股主對話；沒有原生回執不可宣稱已啟動、完成或下載。
