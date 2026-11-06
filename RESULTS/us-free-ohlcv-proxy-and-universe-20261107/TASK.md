# us-free-ohlcv-proxy-and-universe-20261107

task_id: us-free-ohlcv-proxy-and-universe-20261107
status: BLOCKED
publication_status: PUBLISHED_REMOTE_MATCH
repo: WCDAI-0319/004_AI_Stock_US
branch: main
executor: C_AIStock_11
writer: C_AIStock_11
writer_stopped: true
native_codex_started: true
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
predecessor: us-market-data-acquisition-20261107 (BLOCKED, writer_stopped=true)
report_path: RESULTS/us-free-ohlcv-proxy-and-universe-20261107/REPORT.md
work_class: L3
requested_main_profile: SOL_HIGH
accepted_input_blob_sha: 886fb6ace9fba610a6470f9e972cd542c6650ef1
accepted_at: 2026-11-06T18:40:55Z
observed_configuration: UNKNOWN
completion_sha: null
report_blob_sha: cdf577b6f55d6fcf018e1d25cb10a1ff39fce007
stopped_at: 2026-11-06T18:49:10Z
data_evaluation_executed: true
proxy_stage: PASS
research_executed: true
backtest_executed: true
backtest_scope: KIBOT_INTERNAL_EVALUATION_PROXY
formal_performance_admitted: false
blocker: FREE_FORMAL_OHLCV_AND_FULL_PIT_IDENTITY_NOT_AVAILABLE
research_2026_used: false
ci: PASS
ci_sha: 1fe49bce54d92dd39b7c988847072e037433edfb
ci_run_id: 42274220947

## 新的使用者授權及終點

繼續**尋找直到取得實際可用且免費的合法美股與 ETF 歷史行情資料**。使用者只授權免費資料的合法下載、解析、研究及本機保存；不授權付款、信用卡、付費訂閱、費用超額、改權限、冒用身份、繞過 API rate limits/拒絕、真實下單、修改 003 或 002。優先無登入的公開下載；免費註冊／free API token 如需使用者本人操作，先具體報告可用性與所需步驟，不能自行虛構憑證、不能因需 token 放棄其它來源。資料與原始檔僅在本 Repo 的 ignored DATA/local；不得轉傳、提交原始受限制資料。

**成功的第一階段**：在可核授權範圍內，真正取得至少一組涵蓋 2017–2025、可重複讀取的美股／ETF **OHLCV 日線**（可以先是有偏差的研究代理或較小股票池），交驗原始下載地址、來源／license、日期與股數/價格欄位、實際列數、ticker/證券識別、SHA256、缺口、實際程式可讀證據。不能因非全市場/PIT/歷史下市未齊就拒絕出具研究 proxy 或停止所有研究。其後獨立擴至較完整的歷史當時股票池、ETF、退市與代碼更換、權益及 PIT；僅在資料仍無法合法取得且具具體證據時報 blocker。不得僅做搜尋清單或把 2026 近一年樣本冒充 2017–2025 完整歷史。

**正式採納**：完整可交易股票池、可靠的當時上市身份、正確的原始/調價、權益、美元帳務與富邦真實或清楚標示情境成本才可宣稱正式淨績效。2026 不參與研究選參，FREEZE 後依原政策驗證。原使用者目標「all 美股股票＋ETF 2017–2025」保持，不因 first proxy 就永久縮小 universe。

## 先驗證的新候選（皆待 Codex 真正獨立下載與核 license）

1. **Stooq** 歷史單檔及 bulk daily（個人使用許可、不得再發布；需核官方授權及不阻擋合法的本地個人研究）。特別檢查完整 2017–2025 年、QQQ/SPY、ETF、下市/改碼與 raw/adjusted；不要只用網站型錄宣稱。
2. **Johnbrick123/sp500-data GitHub**：公開自述 1,895 tickers、約 12.3m rows、1968–2026、含歷史 S&P500 成分與 daily parquet；先核真正公開可下載檔／Release、授權、日期實際列數、存活者偏差及 Yahoo/Tiingo 上游可轉授權性。若可合法取用，先標研究 proxy。
3. **AmirTrader/YahooFinance Hugging Face dataset**：公開 Parquet 自述約 9.33m OHLCV rows；先查資料 license 與 Yahoo 上游下載/再散布權、日期/ETF/退市覆蓋與 PIT，禁止只憑 MIT badge 視為正式合法可再散布。
4. **Tiingo $0 Starter**：官方 30+ 年價格歷史、500 unique symbols/month、50 requests/hr、1000/day、1GB/month；許可 internal/personal use only。免費 token 若需使用者操作須說明，不購買；可先小池補 QQQ/SPY 正式候選，再逐月擴充，不作一次全市場可取得的虛假承諾。
5. **原已驗 AlgoSeek 2017–2021 教學資料**：真正 635,703 rows，但約7%價格檢查問題，作窄用途隔離驗證及錯誤範例，不偽稱全期正式；前輪 SPY 40／QQQ 25 逐筆 issuer dividends 照原 manifest 直接復用。
6. **MarketParquet** 只有最近一年免費，完整舊年份需 $79，**不符免費完整研究**；QuantConnect 免費雲端可作另類雲端驗證，但本機資料下載通常收費，標不同交付；Nasdaq WIKI/PRICES 止於 2018，可作有限補強而非現時完整來源。

## 驗收流程與不過度卡關

- 先讀本 Repo 現 INPUT/STATE/TASK、前案 REPORT 和三級治理、repo HEAD；沿用原 004 Codex 會話，原生接受後保存真實受理，不另開同級 agent 或第二 Writer。各來源在上網前先核 user-facing 公開授權／limits；禁止繞拒絕；下載資料在 ignored DATA/local。
- 每批至少 1 個「真實可下載切片」與驗證程式，對 2017、2020、2025（若來源覆蓋）檢查日期排序、唯一 ticker/date 或 security/date、OHLC 關係、量、停牌／改碼／退市樣本、完整樣本天數及授權；來源公開 URL＋取得 UTC＋hash＋row count 存自家 REPORT / manifest（不提交付費資料）。
- 按 003 教訓：不同來源的品質與准入採 **exploratory/proxy → freeze formal → LIVE** 三階段，不為某一供應者 8 筆價差重查不完；缺漏按實際持有／NAV 與 candidate 排名影響列敏感度；研究可先使用有標示的合法代理，不能把已知前視、資料 license 不明、UNKNOWN=0 正式化。
- 取得 2017–2025 真正可用之免費 proxy 後**立即做 QQQ/SPY 或相容的有限 universe 日線資料輸入及 $100,000 同成本基線可行性檢查**（允許 benchmark 模型的 proxy result，以免卡在 full PIT）並繼續廣搜 all-stocks/ETFs。先完成獨立可作的工作，不把當下發現的 partial result 立即視作整件 COMPLETE。
- 最後在本 TASK、REPORT、STATE 保存實驗、免費來源的最佳組合與**無法合法免費取得的確定界線**；只有真正因獨立資料權限／登入 user action 缺口才 BLOCKED，不能無限循環重查相同失敗 URL。若全部來源都不可用，列至少三個已實際核過的新來源、網路/權利/範圍精確失敗原因、下一個具體免費方案，而非僅「需要資料」。
- 上層統一在此 AI 選股主對話討論。不得更動原 BLOCKED TASK/REPORT、003 Library 及他 Repo。若沒原生宿主工具，保持 PREPARED_PENDING_NATIVE_ACCEPTANCE，**不可把 GitHub 發布冒充 Codex 已啟動**。

受理證據為指定原 Codex 聊天本輪原生執行。發布端 STATE 尚指前案 BLOCKED，該狀態在 Git bbe5cbe 保存，新工單的 STATE 依本輪實際受理建立。原 Writer 執行同範圍全部工作。

## 實際結果

[報告](REPORT.md) 記錄 12,786 筆下載、兩檔各 10 年的代理日線覆蓋、兩個退市樣本及六個擴大來源的驗收。QQQ／SPY 以相同 USD 100,000 和費用假設實跑 10 組，逐日核帳 22,620 筆。數值與回執保存於忽略區，正式全市場資料仍待本人免費憑證或另有授權的來源。

本機 19 項測試及治理檢查通過，原始日線八檔 SHA-256 和重跑結果皆與回執一致。成果提交的 [GitHub Actions](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42274220947) 通過，CI 不讀本機受限制行情。
