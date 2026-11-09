# us-c1-pool-forward-return-ranking-20261110

task_id: us-c1-pool-forward-return-ranking-20261110
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
publication_status: NATIVE_ACCEPTED
native_codex_started: true
native_routing_status: NATIVE_ACCEPTED
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
task_type: bounded_c1_walk_forward_pool_ranking
task_path: RESULTS/us-c1-pool-forward-return-ranking-20261110/TASK.md
report_path: RESULTS/us-c1-pool-forward-return-ranking-20261110/REPORT.md
predecessor_task_id: us-c1-sector-rotation-gate-audit-20261109
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
predecessor_state_blob_sha: 30f9b52e87ada76360b4d9013a2fd02b449c2d9b
predecessor_task_blob_sha: e9e33d56a897d200d308afdcf3c31496f23c7356
predecessor_input_blob_sha: 0debe40bd50d19545b60604bf3873fb08764e095
predecessor_research_sha: 9df92ff009e23e7987688fcd4e7c52aa60d185ba
predecessor_completion_sha: 630f2839adf397da03ac731dcbe9b75e754dbb4a
predecessor_ci_run_id: 42652116002
queued_revision_sha: b2b1d50fdf9acb71e931bb8e8cc559a59a701203
queued_task_blob_sha: 820bbb3d3e5d9f91d80cc9b141ff6050d8c20ea6
continuation_authorization: USER_APPROVED_BOUNDED_C1
research_budget_twd: 0
research_window: 2017-2025
warmup: 2016
holdout: 2026_SEALED
roadmap_alignment_publisher_review: PASS_C1_WALK_FORWARD_POOL_RANKING
roadmap_alignment_reference_sha: 165b845c080df7bcaeaa791baabed127d85d8b9f
roadmap_alignment_contract_sha: c26a05a6a32f12cc89aa5ad755c9a517ca8bace7
reuse_decision: ORIGINAL_C11_NATIVE_ACCEPTED
status: DECISION_READY_NEGATIVE
writer_stopped: true

- **預計交付**：每天為合格池內 ETF 與個股產出同口徑 5 與 10 個美股交易日預期含息報酬、預測誤差與排名，以同帳本回測 Top 3／Top 5，核實扣費換倉增益、整體複利與回撤。
- **Roadmap 對應**：v3.0 C1 同帳戶候選實證。原輪動按類股槽位與風險條件接手，個股試驗限固定小池。本單直接驗證跨 ETF／個股的事前預期報酬排序與換倉門檻，交可重現的保留、淘汰或資料受限判定。

## 接手

發布者核對 Roadmap v3.0 C1 與現行規格後通過 Alignment Gate。本單以同一 2017–2025 帳戶直接比較 Top 3／Top 5 及扣成本換倉門檻，交可重現績效、風險及保留、淘汰或資料受限的判定。前案類股輪動稽核已結案且 Writer 停止，研究提交對應 [CI 42652116002](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42652116002) 成功。

依使用者授權，原 C11 是唯一預定 Writer，在原回合讀回正式發布後直接接手。先核遠端 HEAD、固定 INPUT blob、STATE 與同一 TASK，登記本單真實原生受理回執，再執行、驗收、推送、讀回與結案。只有本任務目錄、必要的 004 研究程式／測試與本單正式狀態在寫入範圍內。原始資料、完整帳本及資料授權受限內容留本機。

## 同池預期報酬表

- 從 004 已選的研究池和當時可投資證據定義候選範圍，標記有效起訖、股票身分、產業、來源、流動性及缺口。每個交易日為每個合格標的產生一列，包括 SMH、其他 ETF 與可核個股。當日不可交易、缺資料或無法估計的候選明列原因。不得以現今名單、事後贏家或存活條件回填。若只夠有限池，以相同時段比較 ETF-only 與 ETF＋個股並列樣本與涵蓋率，完成可辨識的部分。
- 所有標的統一從下一可執行交易時點起算。以未來 5 個交易日的美元含息報酬為主測，10 個交易日為對照。兩個期間各自訓練、校準與排名。每日盤前僅使用上一個完成交易日及其後已公布、當下可取得的資訊。每列保存決策時間、可交易起點、預測終點、預期報酬、誤差或區間、排名、流動性、穿透曝險、預測版本與資料來源。配息或調整價不可重複計算。缺失保持 UNKNOWN。
- 先固定簡單的相對動能與趨勢基準。至多加入一組 ETF 類股廣度／個股已公開營收或獲利變化的增量候選。以當時可得資料逐期往前訓練、校準與預測，僅使用報酬區間已結束的標籤。訓練、校準、測試切點排除重疊標籤，並用非重疊評估窗或區塊法處理誤差與置信區間。日更照常，歷史樣本不足時記暖機與缺口。

## 配置與驗收

- 主測 Top 3／Top 5，分別回放直接依排名換倉與使用門檻換倉。門檻比較新標的與被替換的現有標的，在相同預測期間內的配對預期報酬差，扣賣舊買新的完整增量摩擦，再用過去可觀測的配對預測誤差校準所需差距。新開倉以同窗現金報酬作機會成本，風險或標的不合格而被迫賣出的交易單列。固定權重法、交易時鐘、候選調整、可成交買力、替代順序及資料不足處理均在跑績效前登錄。
- 排名與下單分開。沿共同可驗的發行人與產業上限，ETF 穿透與直接持股合併，對穿透未知的標的採保守處理。沒有足夠合格標的或達上限時留現金。主比較各臂共用同一 G 規則與總曝險限制，風險減碼／再入另列歸因。原 70／30、同池等權、SMH／QQQ／SPY 長抱另作基準。報告候選排序、交易門檻、集中曝險與現金各自的影響。凱利部位調整留待排序與換倉增益成立後另驗。
- 沿 004 共同帳本、2016 暖機、2017–2025 USD 100,000、富邦公開佣金情境、滑價、交割、股息與稅費。列壓力成本、實際曝險、持有期、換手與總摩擦。2026 保持封存。零新增費用。本單限歷史研究與模擬。
- 交每日排名表及交易／續抱逐筆配對、年度 NAV、CAGR、最大回撤、恢復時間、分段、樣本與資料缺口。驗證預測排名與事後報酬的關係、前幾名是否穩定領先同池，以及每次換倉扣費後是否勝過原持倉在相同評估窗的續抱。固定主測比較與判定，列主情境及成本壓力的結果，不以單一期或事後最佳臂作晉級。若預測排序或扣費換倉未建立穩定增益，保留負結果。交來源 manifest、重跑指令、測試、成果 SHA 及 CI 狀態。

## 原生受理

accepted_input_blob_sha: f4b3eb38480c5589ede7a7aa5eb292a3c5d42fa5
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1c116-4d11-7ae0-962e-995a5e7ed853
native_started_utc: 2026-11-09T16:13:46Z
native_receipt_item_id: 01a1c116-4d38-7162-a38a-e10c367d9844

## 終態驗收

`DECISION_READY_NEGATIVE`。96 個帳戶各 2,262 日，兩種預測期間獨立。八個 5 日主測臂均未通過，四個 5 日直接臂的同開盤模擬換倉平均均輸給續抱。結果限於既有歷史 ETF／個股小池及調價代理。原 C11 本單 Writer 停止，2026 封存。

研究 `e82006a844b492d6008a4371d6172ab7468fd565`，報告 blob `37e47db4fe12fee5f181c3c2a6d5af8d4b77f6e0`。144 項測試與 [GitHub CI 42654207828](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42654207828) 通過。[報告](REPORT.md)、[數值](METRICS.json)、[輸入及本機輸出雜湊](SOURCES.json)。
