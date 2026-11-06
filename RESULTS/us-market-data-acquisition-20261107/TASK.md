# us-market-data-acquisition-20261107

task_id: us-market-data-acquisition-20261107
status: BLOCKED
publication_status: PUBLISHED_REMOTE_MATCH
executor: C_AIStock_11
writer: C_AIStock_11
writer_stopped: true
native_codex_started: true
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
accepted_input_blob_sha: 39951e4df4a5d683c2eb8adeee5c630e574ffdb3
accepted_at: 2026-11-06T17:27:28Z
completion_sha: null
report_blob_sha: f17105b923866969e916f060ccc46ecbb5961a83
stopped_at: 2026-11-06T17:38:29Z
data_evaluation_executed: true
blocker: AUTHORIZED_FULL_OHLCV_AND_PIT_SECURITY_MASTER_UNAVAILABLE
predecessor: us-free-universe-research-20261106 (BLOCKED; writer_stopped=true)
repo: WCDAI-0319/004_AI_Stock_US
branch: main

## Goal
取得可重複、合法、研究可用的全美股與 ETF 歷史資料，而非只再次診斷 2025-09-18/23 QQQ/SPY 八筆收盤差異。回到原 004 研究路線，資料准入足夠即自主繼續 R1→R2/R3，但不得虛報正式基準。

## Order of work
1. 盤點免費或合理開放的資料載點及獲取方式（API、公開下載包、歷史備份、合法開放資料），實際探測入口、授權與可批次抓取上限。優先涵蓋 2016 暖機、2017–2025 研究、美股／ETF、退市／改代碼與公司行動；2026 僅封存、不可用於調參。不得只重述前輪失敗來源。
2. 可用多源拼接：OHLCV、交易所逐年名單、身份／ticker 生命週期、除權息、SEC PIT 基本面分開找，紀錄缺口與精確時鐘。每個候選交 URL／方法、license、實測 HTTP/rows、覆蓋、raw/adjusted、成本、可復現命令與 hash。
3. 先做可下載真實切片（QQQ/SPY；一批已退市、改碼、ETF、低流動性樣本），列正式來源與研究代理的差別。單純 0.10 美元收盤差異不是全面暫停尋找其他資料的理由；不得將差異默認無害，也不以代理資料宣稱正式績效。
4. 對來源設准入等級：正式合格、可標註偏差的研究代理、不可用。若免費來源有缺漏，交可行拼接方案、不可填補缺口及具體下一個來源，不可永遠只停在八筆差異。存在合法可用的真資料就於忽略區 DATA/local/ 下載並核 hash，正式績效需通過原 PIT/公司行動與帳務門檻。
5. 達到必要資料條件即續行 R2/R3 的 QQQ/SPY $100,000 共同帳務與 2017–2025 基準，不自行選 Champion、不啟 2026 評價、不修改 003。

## Limits
使用者授權自主尋找／合法取得免費資料及一般工程取捨；不授權付款、訂閱、建立付費帳號、繞過身份驗證或存取限制、違反服務條款、傳出帳號/API Key/私人持倉、假設不存在的權利；需身份或費用時明示阻擋並提出選項，由本主對話決策。原有 Codex 會話及單 Writer 沿用。允許 executor 自行調度至多兩個互不衝突的唯讀來源查核工作者，不另開重複 Writer。

## Deliverable / acceptance
RESULTS/us-market-data-acquisition-20261107/REPORT.md：來源候選對照表、至少一個已實測資料載點與原始切片的可驗證證據（若全部失敗列逐源錯誤）、覆蓋/權利/缺漏交叉矩陣、合格/代理/拒用分級、最小可實行全市場方案及估算缺口。DATA manifest 與測試、Git commit/CI 分列；最終同步 STATE 和 TASK、回報供本主對話討論。禁止只回「需要數據」。停止僅在確實無合法可獲來源或需使用者金錢/登入批准時。

已實測公開 CTA、AlgoSeek、Kibot、SEC 與發行人來源。SPY 40 筆及 QQQ 25 筆稅前配息正式准入；全期 OHLCV、全市場歷史證券主檔未准入。依同任務 REPORT.md 接續。

本機 19 項測試及治理檢查通過，兩個發行人檔案的 SHA-256 與 65 筆資料列皆對上 manifest。成果提交 8c6168a9dfb0f35ce11aa407c772ff0b79fbbfca 的 [GitHub Actions](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42263542618) 通過。本次只記錄 CI 證據的提交跳過 CI。
