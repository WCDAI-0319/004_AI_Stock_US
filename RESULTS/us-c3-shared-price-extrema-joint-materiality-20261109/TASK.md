# us-c3-shared-price-extrema-joint-materiality-20261109

task_id: us-c3-shared-price-extrema-joint-materiality-20261109
status: DECISION_READY_SOURCE_LIMITED
publication_status: NATIVE_ACCEPTED
native_codex_started: true
writer_stopped: true
repo: WCDAI-0319/004_AI_Stock_US
branch: main
writer: C_AIStock_11
executor: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
input_path: CENTRAL/CODEX_INPUT.md
input_blob_sha: d4de1961cf6545abd6518fe1773360fedd21349e
state_path: CENTRAL/CODEX_JOB_STATE.md
design_path: RESULTS/us-c3-shared-price-extrema-joint-materiality-20261109/DESIGN.md
design_blob_sha: 6df1c9c69511bcc50a9202a477b5baf1c718dd16
report_path: RESULTS/us-c3-shared-price-extrema-joint-materiality-20261109/REPORT.md
work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
predecessor_task_id: us-c3-frontier-rolling-cost-source-materiality-20261109
predecessor_status: DECISION_READY_SOURCE_LIMITED
predecessor_writer_stopped: true
predecessor_completion_sha: 83fbf3012d1ad63cd1beea1bc1f714f6542b3f20
predecessor_task_blob_sha: c747f52f3cd77a7997e1548af6175016c04cb8c2
research_budget_twd: 0
project_research_status: ACTIVE_C1_COORDINATOR_CONTROLLED
completion_sha: 29dcb902d99b709d1b05199a19cc66902598596c
success_gate: US_C3_SHARED_PRICE_SOURCE_EXTREMA_JOINT_MATERIALITY_DECISION_READY

- **預計交付**：按原Roadmap C3直接驗已證A1/A0 50bps下僅0.235pp回撤差：對2021-12-27/2022-10-14共同峰谷、QQQ2021-11-19/2022-11-03及事前演算法找出的鄰近替代極值，以同ETF同日共同價差套用A0/A1/C0/QQQ真持股及可用現金/交易，實算共同誤差×回撤前緣翻轉的最低門檻、與既存QQQ Kibot未調價/合法發行人分配時點的可比獨立日差，交四臂年度NAV/CAGR/MDD/成本/曝險/反彈、50bps和25bps同口徑、新組合敏感度矩陣及已證翻轉/保留或來源限制的有界停止結論。不得把原單臂0.170%視為已知真正錯價、不能只交coverage、也不重跑已淘汰C1/C2策略。
- **Roadmap 對應**：現行Roadmap v3.0原C3對來源/權益/成交的材料性必須能改變前緣與是否具正式鎖定資格。已結案3ba0317報告（REPORT blob 44b1d8f5260ac99acbab5e9e0434eba56ece3f8a）已證A1比A0在50bps時只淺0.235pp MDD，及0.170%單臂假想偏差門檻，但沒有驗共同ETF價格源對不同持股帳戶同時作用的實際經濟翻轉。這張工單直接用封存C3四臂帳本/QQQ獨立Kibot訪客評估來源/官方權息的最小歷史日期切片做共同震盪與來源可比性實算；若既有免費合法來源不足，**同單**判 C3_JOINT_SOURCE_LIMITED_STOP 並量化可翻轉風險門檻、保留四臂代理研究，不另發無限SIP補洞。沒有改Roadmap/新C1規則、沒有留給下一單才交成果。

## Publisher Roadmap Alignment Gate — PASS
最新GitHub主線HEAD `3ba0317e35e886054ed8dca22d97fe71de03af5c`，前任STATE `f37833a2299f1fe8e24b0fc71ff2f4921a3a659b`／TASK `c747f52f3cd77a7997e1548af6175016c04cb8c2`同身份DECISION_READY_SOURCE_LIMITED且writer_stopped=true；前次研究commit `83fbf3012d1ad63cd1beea1bc1f714f6542b3f20` CI42541216595 completed/success，結案沒有另CI。最新 `RESEARCH_ROADMAP.md`v3.0 `165b845c080df7bcaeaa791baabed127d85d8b9f`、Spec、CURRENT_STATUS、`CENTRAL/DISPATCH_CONTRACT.md` `c26a05a6a32f12cc89aa5ad755c9a517ca8bace7` 已讀。此本單以共價源峰谷經濟真敏感度直接回答原C3既有阻塞（來源不充分須同單止損），非純文件、價差coverage或下一單前置。發布前由Publisher驗本TASK首個H2前兩欄各一且非空，及語意完整PASS；GitHub手工發布沒有假稱執行本機 `python tools/governance.py --dispatch-draft`，現行Roadmap/Spec未改。

## 事前固定DESIGN
與INPUT/TASK/STATE同一發布Commit持有 `RESULTS/us-c3-shared-price-extrema-joint-materiality-20261109/DESIGN.md` Git blob `6df1c9c69511bcc50a9202a477b5baf1c718dd16`。固定2021-12-27/2022-10-14及QQQ 2021-11-19/2022-11-03、鄰近日規則、共價源同一ETF同一日對所有四臂施加同一擾動的原則、3種固定shock圖樣/五個幅度/±方向、舊來源拒絕清單及KEEP/FLIP/STOP判定。**合成差額不等於獨立觀測實際錯價，尤其0.170%僅過去一臂門檻**。不得看新結果改日期、舊G閾值、ETF、佣金、2026或樣本。

## 一次C3組合經濟驗收，不可降格為價差補洞
1. 原C11唯一Writer核 `RESULTS/us-c3-frontier-rolling-cost-source-materiality-20261109/{REPORT.md,METRICS.json,SOURCES.json}` 及 `tools/replay_frontier_robustness.py`、C2歷史帳本A0/A1/C0/QQQ的hash。從原日別positions/close/交易票重建共同ETF實現權重，在原4個峰谷與可替代極值日同源衝擊；若當日實際有單，必須真實連動調整執行/現金/settlement及受影響最小區間，不僅改期末表格。回放只做本張必要新聯動檢查，不重跑既往全部rolling/G/I/M矩陣。
2. 限已有合法QQQ Kibot個人評估原價序及已有Stooq個人代理，搭配正式發行人已核配息/公司行動，在四日＋固定附近日期做**來源可比性**與價格誤差核驗，原價vs復權不可直減，除息/拆股/交易時段時間不可比則記UNKNOWN。沒有其他 ETF獨立同日真來源就要明白保留資料限制，不得重試Alpaca401、QuantConnect帳號/禁匯出、SEC403或未知授權Yahoo/Tiingo。即使QQQ有獨立來源，也不能外推其他基金的實際誤差。
3. **共同擾動材料性**：25/50bps舊兩種成本，固定−/+0.05/0.10/0.17/0.25/0.50%與全市場/QQQ對產業/單資產三情境，對所有受影響帳戶同時施加同源ETF同日shock；列原高低點是否被附近日期替代，A1→A0最小共同來源偏差門檻及其方向，A0／A1／QQQ／C0新MDD/回撤優勢/兩維Pareto。每一個價格差只有對應真行情來源合格才標OBSERVED_CORRECTION，否則僅COUNTERFACTUAL。不把單臂0.170%當新實證。
4. 四前緣全期及2017–2025逐年NAV/CAGR/MDD/費用/買力/現金/曝險/危機反彈，至少揭露真正更動/不更動的價格日數和每一資產的本地研究可核狀態；合成mark-only衝擊若不涉及下單，年度NAV與成本可能不變，不能冒稱真實年度重新交易。正式原始SIP、富邦客戶權益/稅/實收仍不能LOCK。
5. 本張直接結論三選一 `C3_JOINT_PRICE_MATERIALITY_CONFIRMED_FLIP`、`C3_JOINT_PRICE_NO_VERIFIED_FLIP_PROXY_RETAIN`、`C3_JOINT_SOURCE_LIMITED_STOP`。若前案0.170%單臂敏感度在共用價格後不成立，報實際共同震盪門檻；若缺獨立ETF價源只能理論翻轉，標source-limited與單單STOP，留下前緣、所需合法資料/權限和使用者風險偏好等下一個真決策。不可只向下一單推資料補洞。成果 `RESULTS/us-c3-shared-price-extrema-joint-materiality-20261109/REPORT.md/METRICS.json/SOURCES.json`及必要新Python/tests/真CI/本機原價摘要雜湊，不公開原始受限Kibot或Stooq價序。
6. 只有G/I/M原投資判斷，本張不新增G風險訊號或I/M股票；Allocation/Trading只根據舊帳本/真相容價源再核帳。結案只停止本TASK唯一Writer，004仍`ACTIVE_C1_COORDINATOR_CONTROLLED`，總管讀回才決定繼續或界定正式資料授權，無自動C4、FREEZE、Champion、2026或交易。

## 原生／權限
GitHub發布≠native執行；原 C11 thread `01a1ac22-3621-7291-ac3e-3f6bf34c5f8a`唯一Writer/帳戶計算者，原C11完成/idle。由使用者回原 native C11 `do job`，C11先fresh核HEAD/INPUT/TASK/STATE/DESIGN hash與前Writer stopped再真受理，沒有新 Writer/雙寫。2016暖機、2017–2025研究、USD100000正常70%核心/30%衛星、2026封存、NT$0、不付費/實單/借貸槓桿/放空/正式採納、不碰002/003/總表/已關風控；個人券商權益/SIP仍UNKNOWN。最多兩個真實唯讀helper且需先證實隔離，不必要預設C11單線。

## 原生受理回執

accepted_input_blob_sha: d4de1961cf6545abd6518fe1773360fedd21349e
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1bdcc-b578-7e71-9bbb-41866085b57a
native_started_utc: 2026-11-09T00:54:32.000Z
native_source_thread_id: 01a1bd57-62a8-7430-91af-eb35141570f2
native_receipt_item_id: fco_01a1bdcc-b578-7e71-9bbb-419b437496eb

原 C11 已讀回宿主 inProgress，前回合 completed，固定發布及前案雜湊已核。觀測模型與 effort 為 UNKNOWN。

## 終態驗收

`DECISION_READY_SOURCE_LIMITED`，本單決策 `C3_JOINT_SOURCE_LIMITED_STOP`。四臂各 2,262 日，兩種成本共 280 個預先固定情境。A1 在 50 bps 下最小回撤優勢 0.146 個百分點，四組維持歷史代理前緣。QQQ 可做 61 組對齊診斷，五檔同口徑獨立開收盤／權息仍不足，四組正式鎖定均未通過。依本單停止條件結束 C3 行情補洞。原 C11 本單 Writer 已停止，004 由總管接回，2026 封存。

研究 `29dcb902d99b709d1b05199a19cc66902598596c`。[GitHub CI 42543539956](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42543539956) SUCCESS，135 項本機測試通過，兩個雜湊種子的完整情境輸出一致。[報告](REPORT.md) blob `86ebae96a27b9f48803cb57e858469216fcba227`。[數值](METRICS.json)／[來源](SOURCES.json) 雜湊見 [STATE](../../CENTRAL/CODEX_JOB_STATE.md)。
