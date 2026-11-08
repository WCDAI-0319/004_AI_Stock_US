# 004 C1｜G防禦停泊資產的真實複利：現金 vs BIL vs SHY（事前登錄＋多年配對）

task_id: us-c1-g-defensive-parking-carry-matched-20261109
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
task_type: bounded_g_defense_cash_carry_research
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
publication_status: PUBLISHED_NOT_ADMITTED
native_codex_started: false
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
task_path: RESULTS/us-c1-g-defensive-parking-carry-matched-20261109/TASK.md
design_path: RESULTS/us-c1-g-defensive-parking-carry-matched-20261109/DESIGN.md
report_path: RESULTS/us-c1-g-defensive-parking-carry-matched-20261109/REPORT.md
predecessor_task_id: us-c1-i-semiconductor-policy-qqq-xlk-overlap-20261109
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
continuation_authorization: COORDINATOR_CONTROLLED_ACTIVE_RESEARCH

- **預計交付**：固定前案已核的 G 市場風險燈號與相同70%QQQ核心＋XLK/XLI/XLU各10%衛星ETF、同目標風險曝險下，以2017–2025完整USD100000連續帳戶，實測G減碼後的剩餘現金停泊為零收益現金、BIL短天期國庫券ETF、SHY 1–3年期美債ETF（兩個新防禦資產機制），並比對無G長抱、QQQ/SPY基準。事前登錄後交每年NAV/報酬、CAGR/MDD、復原、成本、票數、票據/配息總報酬口徑、停泊曝險、交割造成買回延遲、反彈錯失與相同G訊號下各方案淨增量；就G防禦資金停泊能否抵銷已知複利拖累直接作C1保留／淘汰／資料受限決策，不只給ETF資料完整度或只調G門檻。
- **Roadmap 對應**：Roadmap v3.0當前C1：在公平同帳本下批次研究尚未試過的風險／配置假說，交逐年NAV、CAGR/MDD、成本、曝險與反彈損失並淘汰或保留。前案00aeea3之I固定事件窗已淘汰、a996ced之完整111檔原M分支已關閉、2215759之G先減核心／衛星與既有G高頻ETF輪動均已淘汰。既有G防禦研究顯示減碼停泊於零收益現金拖累回報但降低MDD；本單**直接**用同一已凍結G訊號及相同股票曝險，檢驗若把減碼未投資資金放入BIL/SHY，扣費後收益能否抵銷機會成本且不延誤再進場，產生新的2017–2025配對帳戶和具材料性的C1決策。無下一單空承諾、不為通過Gate改Roadmap。

## 已核前案和C1當前研究
已fresh核00aeea3的原C11負結果；I固定20日5窗 23組各2262日 B/C對無I長抱落後，不能再調窗長或重跑。a996ced完整111股M已在現有資料下關閉；2215759已驗同G燈號減碼順序不穩，過往G退出/再入也已證無法超越長抱。C1目前未研究**減碼閒置資金應停泊什麼**，並非再調G何時賣／何時買、或B ETF高頻輪動。總管決定依同一已核G路徑，把這張單完整交給C11做經濟材料性測試，直接在C1判斷防禦carry值得保留或淘汰。整體004保持 `ACTIVE_C1_COORDINATOR_CONTROLLED`。

## 預先登錄（與INPUT/TASK/STATE同發布Commit）
本案 `RESULTS/us-c1-g-defensive-parking-carry-matched-20261109/DESIGN.md` 於C11新的績效計算前封存兩個機制：BIL 1–3月國庫券carry；SHY 1–3年公債久期（用於對照價格/利率風險）。使用前案 `tools/replay_g_etf_priority.py` 的原G cap path（100／87.5／75）、70/30 QQQ／XLK/XLI/XLU、同一2017–2025交易日曆；G-0現金是主要對照，不再調原 G 的任何閾值。設計固定基準及股票曝險公平比較、債券交割買回延遲及原股息模型。研究資料來源可用性須先核BIL/SHY在合法2016–2025原代理內是否有完整開收與分配口徑，不能因事後表現換ETF或把2020才上市的SGOV填進2017年。使用BIL/SHY官方成立事實不代表已驗券商歷史可成交價。若合法價格不存在，最高做到獨立利率合成carry **非可交易代理** 及定量No-Go。

## 在本張完成實質研究
1. 用舊 `RESULTS/us-c1-g-core-etf-sleeve-priority-matched-20261109/{REPORT.md,DESIGN.md,SOURCES.json,METRICS.json}` 和 `us-gim-exit-reentry-timing-20261108` 補核已存G risk cap日期、ETF價格代理SHA、富邦B_PHASE及T+3/T+2/T+1規則。先獨立驗出G現金組的舊基線，禁止重算過去26組/59組全矩陣、CFTC、I固定20日，亦不重開原 M111股缺口。
2. 核BIL和SHY官方成立及本機實際歷史價格/成交/配息可用性，注意adjusted total-return不能重複計股息；合法性/不同發行年份、利率敏感度、ETF信用與利率風險保留。研究使用與前案一樣的合法免費本機代理，禁止付費或重新登入已被拒外部行情來源。若需free資料，限合法可重現取得與權利檢查，不做金錢動作。券商現金生息/非美稅負UNKNOWN，必須顯示資料限制。
3. 執行**真正新增**的2017–2025 USD100000現金帳戶：A 70/30 ETF無G長抱、G0 G減碼後現金零收益、GBIL G同 cap但把**已交割**剩餘現金買 BIL、GSHY同法用SHY，QQQ/SPY長抱作參考。正常G=100%不持防禦ETF。要求股票目標和G訊號每日相同，並列因新增ETF交易/待交割造成的實際股倉延後，不可預借未交割賣款。防禦資產不是股票曝險，不得藉BIL/SHY暗加槓桿或隱藏其價格/久期風險。
4. 交年度NAV/報酬、CAGR/MDD、復原、平均股票／防禦ETF曝險、資金閒置/配息／實現carry、成本/票數/買力、重大2020及2022防禦窗口避損與再入反彈錯失、等股票曝險歸因和2017–21/2022–25兩段診斷。費用富邦公開25bps/side＋Section31、滑價0/10/25bps；若實際單邊費率/稅費、股息和價格資料不足，在報表明示 `EXPLORATORY_PROXY`／合成不可交易情境，不能宣稱正式淨績效。必須報相對無G持有與G現金各自的變動，不把小carry改善誇成達到50%CAGR志向。
5. 直接作 `KEEP_C1_G_TBILL_PARKING_CONDITIONAL`、`REJECT_C1_G_DEFENSE_PARKING`、`C1_G_TBILL_DATA_LIMITED_NO_GO` 三選一，採同口徑材料性與已登錄持續性標準。如果新回報在每年無實質改善、持倉太低導致可取得carry上限也很小，應如實淘汰這條G防禦資金假說，總管可選其他進攻/防禦候選，**不允許再以微調G訊號/ETF期限/券商費率做下張單**。
6. 在 `RESULTS/us-c1-g-defensive-parking-carry-matched-20261109/REPORT.md`、`METRICS.json`、`SOURCES.json` 和必要新回放程式/測試交成果並核相關CI/提交與SHA。此單完成 Writer停止、004總體仍 `ACTIVE_C1_COORDINATOR_CONTROLLED`，由總管fresh read決定下一個Roadmap Gate合格工單；C11不自動發布新TASK。

## 固定邊界與原生受理
原C11唯一Repo Writer與同帳戶計算者，原Native thread `01a1ac22-3621-7291-ac3e-3f6bf34c5f8a`，目前GitHub發布不等於原生受理；C11在原生 `do job` 後先fresh核HEAD/INPUT/TASK/DESIGN/STATE及原Writer真正停止，記native RUNNING後開始研究。最多2位宿主確有能力、身份/範圍驗證且不共享寫入的唯讀helpers；無合格helper則單線，不另派Writer、不在本總管跑研究。

2016暖機、2017–2025主研究、2026 SEALED；已交割USD100000，正常70%核心ETF／30%衛星，不入出金、不借款/放空/槓桿，零預算、不購資料、不用個人帳號、不得改002/003、總表、正式日/晚報已終止風控、正式股票池與券商實單、Champion/FREEZE/LIVE。G是唯一產生防禦資金停泊投資判斷的模組，Allocation/Trading只做權重、交割及費用計算，I/M不另啟動。完成時總管接球，C11不擅自擴大授權。
