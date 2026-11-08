# us-c1-g-defensive-parking-carry-matched-20261109

task_id: us-c1-g-defensive-parking-carry-matched-20261109
status: DECISION_READY_NEGATIVE
publication_status: NATIVE_ACCEPTED
native_codex_started: true
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1bd66-923a-7162-ab80-1eb057fcd7dd
native_started_utc: 2026-11-08T23:02:58.000Z
native_source_thread_id: 01a1bd57-62a8-7430-91af-eb35141570f2
accepted_input_blob_sha: 68333fa6052d5cb04c6dbbfa135e4d0ee6c8ddf1
writer_stopped: true
repo: WCDAI-0319/004_AI_Stock_US
branch: main
executor: C_AIStock_11
writer: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
input_path: CENTRAL/CODEX_INPUT.md
input_blob_sha: 68333fa6052d5cb04c6dbbfa135e4d0ee6c8ddf1
state_path: CENTRAL/CODEX_JOB_STATE.md
design_path: RESULTS/us-c1-g-defensive-parking-carry-matched-20261109/DESIGN.md
design_blob_sha: fd9410e5d8151ad878b32a14295156110c611d8f
report_path: RESULTS/us-c1-g-defensive-parking-carry-matched-20261109/REPORT.md
work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
predecessor_task_id: us-c1-i-semiconductor-policy-qqq-xlk-overlap-20261109
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
predecessor_completion_sha: 568490dcbecf1f4b73ebe6d911e8a34046498738
predecessor_task_blob_sha: 3f31aac72b50c9fc84eeec40872b0fb108cd3293
research_budget_twd: 0
project_research_status: ACTIVE_C1_COORDINATOR_CONTROLLED
completion_sha: 7b51e0fad54a6555f3c34da7f6f5f4ef57b4795f
success_gate: US_C1_G_DEFENSIVE_PARKING_CARRY_MATCHED_DECISION_READY

- **預計交付**：2017–2025連續USD100000同帳戶直接比較A無G長抱、G現金零收益、G+BIL及G+SHY防禦停泊，G原有風險訊號及股票目標曝險完全一致；交事前登錄、逐年NAV/報酬、CAGR/MDD、費用/票數/交割現金、停泊資產收益及2020/2022危機反彈錯失與真實買回延後，並判斷短天期carry／1–3年久期是否真正抵銷已證G現金拖累。BIL/SHY資料若合法不足，仍須交可驗的同窗帳本或有界不可交易3月國庫券利率合成對照、量化材料性與來源受限NO-GO，而非只有coverage或補數。
- **Roadmap 對應**：現行Roadmap v3.0 C1當期驗收：公平多年度同帳戶試驗新機制，直接交逐年NAV、CAGR/MDD、成本、曝險、反彈損失與保留/淘汰。前案00aeea3之I政策20日減碼、2215759之G減碼次序及a996ced之111檔M均結案/不晉級；已知G減碼停泊零收益現金使複利落後無G長抱。這張工單直接驗G風險上限未變時將已交割閒置現金投入BIL或SHY能否帶來扣費後材料性改善（含重新進場結算延遲），是尚未被驗的C1資金停泊經濟機制。完成報告本身即可決定保留或淘汰，後續工單承諾無法替本單過Gate；不需修改Roadmap或重算舊I/G/M實驗。

## Publisher Roadmap Alignment Gate：PASS
已fresh讀HEAD `00aeea3a87b9cc007e02fa1bab3c430adfa2e789`、前案結案STATE/TASK Writer停止與現行Roadmap v3.0 C1（blob `165b845c080df7bcaeaa791baabed127d85d8b9f`）和Spec、CURRENT_STATUS、契約（blob `c26a05a6a32f12cc89aa5ad755c9a517ca8bace7`）。兩欄位於首個 `##` 前各一次非空；發布者人工判定語意PASS，結構檢查不能代替語意。本單須真正交新增多年度成本後績效及停泊現金的決策，不能靠重算舊I／G／M、提高coverage、CI或未來下一單過關。手工GitHub發布未宣稱已在C11本地執行 `tools/governance.py`。

## 研究預先登錄（同一GitHub發布commit）
`RESULTS/us-c1-g-defensive-parking-carry-matched-20261109/DESIGN.md` blob `fd9410e5d8151ad878b32a14295156110c611d8f`，已在新的帳戶計算前封存：BIL carry 與 SHY久期對照、零收益現金、同原G風險訊號和70/30 ETF成分，2017–2025、固定費率/買力/滑價，明示合法日線和配息驗證及不可交易合成利率 fallback。不可因看到結果換持有ETF、G門檻、時窗或費率。此研究最高EXPLORATORY_PROXY，並非新的未見OOS。

## 同一TASK必交結果
1. 核已存ETF G `us-c1-g-core-etf-sleeve-priority-matched-20261109` 原風險燈號及來源 hash、US現金/結算帳，核 BIL/SHY 自身2016-2025合法價格/配息/身份；不把SGOV填2017；不重跑舊G 26組、B高頻輪動、I五窗或已結案111股M。
2. 完成本單 `A` 無G股票70/30、`G-0` 防禦資金現金零收益、`G-BIL` 現金已交割後停泊BIL、`G-SHY` 停泊SHY，以及 QQQ/SPY 參考；2016暖機，2017–2025 2262日（如價格合法日曆有異須如實報），相同G每日股票cap100／87.5／75及G生效日，逐年NAV/報酬、CAGR/MDD及帳戶費用/交割。
3. 同源條件下拆分票數、調價總報酬/股息不重複、BIL/SHY價差與久期、不可動用未交割出售款、G恢復時先賣防禦ETF再買股票所產生的延誤/少捕反彈。0/10/25bps敏感度、2017–2021與2022–2025及2020/2022重大窗口、股票實際曝險對齊，列防禦報酬對G現金及無G長抱的經濟材料性。
4. 至少一個可重播的新同帳戶多年結果；若合法完整BIL/SHY日線/配息皆缺，保留全期G現金並交有日期利率的`FRED DTB3`合成不可交易carry敏感度，量化最高能回補的複利而非文件或coverage。明確區別本地ETF代理模型、合成現金利息、正式SIP與實收稅後經濟回報。來源與原始受限資料不要上傳公開GitHub。
5. 完成本TASK的 `RESULTS/us-c1-g-defensive-parking-carry-matched-20261109/REPORT.md`、`METRICS.json`、`SOURCES.json`、必要新程式/相關回歸測試/真CI，決策`KEEP_C1_G_TBILL_PARKING_CONDITIONAL`／`REJECT_C1_G_DEFENSE_PARKING`／`C1_G_TBILL_DATA_LIMITED_NO_GO`。輸出先有新績效再談下一步；負結果不自動變成繼續調G訊號。完成後C11只停本單Writer，整體004繼續 `ACTIVE_C1_COORDINATOR_CONTROLLED`，由總管fresh read/唯一 Gate判斷新任務，不自動改寫INPUT。
6. 獨立保留2026封存、不改002／003／總表／正式風控和任何實單；本案零預算，富邦公開佣金25bps/side＋滑價/SEC31情境，個人實收/ETF配息稅負及SIP仍UNKNOWN；未驗不能稱LIVE/正式交易可行。

## 原生執行、分工
原C11 thread `01a1ac22-3621-7291-ac3e-3f6bf34c5f8a` 唯一Repo Writer、同帳本計算者。GitHub發布不代表C11已原生受理；使用者在原C11原生輸入 `do job`，C11核HEAD及INPUT/STATE/TASK/DESIGN hash、前案Writer實停後才同步RUNNING並執行。最多2位可原生驗證獨立唯讀helper（BIL/SHY合法價格/配息、帳戶與機會成本審核），無合適宿主就C11單線，不另外啟平行Writer。

## 原生受理回執

宿主讀回原 C_AIStock_11 的本回合 inProgress。已核發布 HEAD、INPUT／STATE／TASK／DESIGN 及前案 Writer 停止。原發布文字留作歷史，實際模型與 effort 為 UNKNOWN。

## 結案與驗收

ci: SUCCESS
research_executed: true
decision_gate: REJECT_C1_G_DEFENSE_PARKING
research_evidence_class: EXPLORATORY_PROXY
report_blob_sha: 236b850fe6abfdb60f5ddb4a8157d5c058f5e1fa
metrics_blob_sha: 5c27eb6bce85c15c4d7155c0bff40a7b51857651
sources_blob_sha: f0dabf51c024a2e8e50c25b4d1ababbd1e9ae9b8
metrics_sha256: 6dc703c3b0dd83d53978fe1bd10332898199518ec5744933f299925be2f29321
local_ledger_sha256: edca40918e8a955fb607d808c57b000014049c29948e94aca963f15933b2fa90
local_journal_sha256: a65cca1b78b7c7e0e5d2634591b0a8cfdf85cb6b0a4331096b83f607cbe9770b
ci_head_sha: 7b51e0fad54a6555f3c34da7f6f5f4ef57b4795f
ci_run_id: 42533930613
local_tests: 124_PASS

18 組各 2,262 日，主滑價零息 G0 17.54%、BIL 17.40%、SHY 17.41%。三種滑價兩支 ETF 均落後 G0，回撤也較深；調價損益不足以抵銷交易成本。正式 SIP、個人配息稅與實際券商入帳未驗。原 C11 本工單 Writer 停止，004 C1 仍由總管接續。2026 封存。
