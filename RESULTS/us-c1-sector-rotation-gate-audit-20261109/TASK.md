# us-c1-sector-rotation-gate-audit-20261109

task_id: us-c1-sector-rotation-gate-audit-20261109
repo: WCDAI-0319/004_AI_Stock_US
branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
publication_status: NATIVE_ACCEPTED
native_codex_started: true
native_routing_status: NATIVE_ACCEPTED
work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
task_path: RESULTS/us-c1-sector-rotation-gate-audit-20261109/TASK.md
report_path: RESULTS/us-c1-sector-rotation-gate-audit-20261109/REPORT.md
predecessor_task_id: us-c1-sector-rotation-stock-leaders-20261109
predecessor_status: DECISION_READY_SOURCE_LIMITED
predecessor_writer_stopped: true
predecessor_state_blob_sha: 75e15ad7df221ce3adc14be00d2026ef375829e5
predecessor_task_blob_sha: 3a7fa52f858e6d5736b9a82e5a5536d96ec63ffa
predecessor_research_sha: b626407cbf0dd0e4f0084a573c27fa13e6b894f8
predecessor_completion_sha: 3fdb96e470c50d510d72a56e9e58288e81bdcb14
continuation_authorization: USER_APPROVED_BOUNDED_C1
research_budget_twd: 0
roadmap_alignment_publisher_review: PASS_C1_MATCHED_ROTATION_GATE_AUDIT
roadmap_alignment_reference_sha: 165b845c080df7bcaeaa791baabed127d85d8b9f
roadmap_alignment_contract_sha: c26a05a6a32f12cc89aa5ad755c9a517ca8bace7
target_branch: main
task_type: bounded_c1_rotation_gate_attribution
status: DECISION_READY_NEGATIVE
writer_stopped: true
reuse_decision: ORIGINAL_C11_NATIVE_ACCEPTED

- **預計交付**：重現原 108 個類股槽決策與 5 次轉倉，逐門檻歸因。沿原連續帳戶比較候選池覆蓋 × 判斷頻率，對照固定配置與同撤出／重入時點的留現金，交可重算的複利、回撤、反彈及成本，判定是否保留輪動。
- **Roadmap 對應**：v3.0 C1 跨年度同帳戶候選實證。前案輪動在四種成本下落後同減碼留現金且只有 5 次轉倉。本單分辨是候選池、判斷時鐘、資格門檻或接手本身造成差異，直接交配對結論。

## 接手與邊界

發布者審查 PASS。前案同成本輪動 14.20% 年化，固定 ETF＋G 17.54%，同減碼留現金 14.54%。原 C11 的前案 STATE/TASK 終態且 Writer 已停止，固定成果可讀，原生宿主即時讀取失敗。原 C11 為唯一預定 Writer，沿 L3 / SOL_HIGH 請求；宿主、實際模型與受理回執等原生驗證。啟動時先查單一 Writer、repo HEAD 與固定 INPUT。唯讀範圍限 004 既有研究、合法歷史資料與帳務。寫入限本任務、直接必要的研究程式／測試及本任務 STATE／STATUS。原始行情與大宗帳本留本機。

## 執行與驗收

1. 先按[前案規則](../us-c1-sector-rotation-stock-leaders-20261109/RULES.md)及同來源重現 36 季 × 3 槽：76 留原類股、27 留現金、5 轉倉。逐決策列出候選與第一個阻擋原因，另報各門檻獨立命中及共同阻擋，避免把順序當因果。至少拆原類股未觸發、G／廣度只許現金、候選趨勢／相對強度、下跌日樣本、同步下跌、候選占用、重新進場。列出每個阻擋分母。原始重現差異先釐清，保留日期與來源。
2. 固定同一 G、I、原類股槽、評分、風險門檻、成本與排序。用原四接手 ETF／已驗且當時可交易的較廣類股 ETF 池，交叉季首／月首判斷。月頻只改類股判斷時鐘，常規配置與 G 時鐘沿原案。擴池先固定成員、可交易起日、各時點覆蓋與來源；禁止回填現今成分或把 ETF 交易池等同個股 PIT 母體。若合法覆蓋不足，記 SOURCE_LIMITED 並交現有可重現比較。
3. 每一輪動臂配同時鐘、同撤出與恢復日期的留現金臂，以及同引擎固定 ETF＋G。風險上限、交割與買力共用，報實際曝險差及持倉／成交／成本歸因。沿原 2016 暖機、2017–2025 USD 100,000 連續帳戶和四種成本，含富邦公開單邊 25 bps 情境、滑價與 50 bps 壓力。另列原 70/30 與 QQQ 長抱。2026 封存。
4. 主比較用扣費後對數資產成長、CAGR、最大回撤、恢復天數、反彈捕捉、換手、現金及 2017–2021／2022–2025 分段。凱利概念僅作部位診斷。若有足夠可比較轉倉，以事前固定的全額／半額接手作探索，剩餘部位留現金，沿相同訊號及限制；不把影片的 25% 當模型參數，不用全期結果反推倉位。分辨縮小部位本身與接手有效性，ETF 穿透未知另列。
5. 若擴池或改頻率只提高交易數、扣費後未勝相配現金，或改善集中單一子期間且壓力成本反轉，保留負結果；同時呈報固定 ETF 基準及回撤／反彈取捨。交 REPORT、候選覆蓋／阻擋分解、逐年及配對帳戶數值、來源與重跑指令、實際測試和 CI 證據。沒有免費合法資料時，區分已可判的機制與仍不可判的範圍。不開新個股選股批次，正式定版／交易另行授權。

writer: C_AIStock_11
accepted_input_blob_sha: 0debe40bd50d19545b60604bf3873fb08764e095
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1c10f-8ada-75f1-9410-1d88ee7e6a7e
native_started_utc: 2026-11-09T16:06:23Z
native_receipt_item_id: 01a1c10f-8b0c-7731-b3a5-ea9650d06001

## 終態驗收

`DECISION_READY_NEGATIVE`。64 個全期帳戶各 2,262 日。原 108 個槽位、5 次接手與帳本逐日重現。擴池未改季頻結果，月頻增加接手但全額與半額均未超過配對現金。原 C11 本單 Writer 停止，2026 封存。

研究 `9df92ff009e23e7987688fcd4e7c52aa60d185ba`，報告 blob `0793faa9e1ab2bd3c32bc77b383bbc819f36439b`。142 項本機測試與 [GitHub CI 42652116002](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42652116002) 通過。[報告](REPORT.md)、[數值](METRICS.json)、[來源](SOURCES.json)。
