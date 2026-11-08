# 004 C1｜品質ETF × 半導體產業 × G固定風險預算：三機制多年批次

task_id: us-c1-quality-semiconductor-riskbudget-batch-20261109
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
task_type: bounded_three_mechanism_long_horizon_research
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
task_path: RESULTS/us-c1-quality-semiconductor-riskbudget-batch-20261109/TASK.md
design_path: RESULTS/us-c1-quality-semiconductor-riskbudget-batch-20261109/DESIGN.md
report_path: RESULTS/us-c1-quality-semiconductor-riskbudget-batch-20261109/REPORT.md
predecessor_task_id: us-c1-g-defensive-parking-carry-matched-20261109
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
continuation_authorization: ACTIVE_C1_COORDINATOR_CONTROLLED
research_budget_twd: 0

- **預計交付**：在本單先收斂既有 M 完整111檔、G 減碼順序、I 固定20日、G 防禦停泊的負結論，不修改舊結果；預先固定3種具有不同經濟機制的新C1假說：M品質因子ETF(QUAL)、M半導體專業化ETF(SOXX)、G 2016年資料預估的固定衛星風險預算（不用減碼／擇時），加兩項預先固定交互與無變更長抱對照。在2016暖機、2017–2025 USD100000不間斷70%QQQ核心+30%衛星的同成本/成交/交割帳戶直接跑完整逐年NAV/報酬、CAGR/MDD、終值、現金/曝險/集中、費用/換手、回撤與反彈損益、beta/產業因子歸因、0/10/25bps及前後段敏感度，對每個機制作 KEEP/REJECT/SOURCE_LIMITED，列風險報酬Pareto與當前可信最強基準；若可合法取得的歷史基金行情、基金身分/2016方法證據不足，必須交已有可核多年度實算、缺口對去留的定量影響及該機制的NO-GO，不以單一資料覆蓋率/補洞/治理文檔結案，不追50%無限調參。
- **Roadmap 對應**：Roadmap v3.0現行C1『預先登錄並公平比較2–4個本質不同機制，交逐年NAV、CAGR/MDD、成本、曝險與反彈損失，保留或淘汰候選』。前案 d90717c 已證 G防禦停泊 carry不足且扣成本失敗；此前G減碼順序、I固定20日、原M111檔各自不晉級，C1仍缺直接提升複利又不靠退場微調的不同獨立經濟機制。本單在已有2016起ETF研究代理下檢驗(1)以發行人治理的基本面品質因子替代個股PIT缺口，(2)已存在半導體產業ETF的長期供應鏈資本投入曝險，(3)不擇時的G固定分散風險預算及必要交互，直接形成新的2017–2025多年帳戶C1研究決策。不能由下一張可能完成的工作、修Roadmap或提高CI/coverage替本單過Gate。

## 前案收斂＋研究禁止事項
原C11已完成d90717cb1b23的G停泊研究，原TASK和STATE同為DECISION_READY_NEGATIVE、writer_stopped=true，研究CI 42533930613 SUCCESS，結案本身不假稱有新CI。此單先在同TASK/REPORT用一張決策矩陣收斂已淘汰的 M111 完整PIT、G順序、I固定20日、G BIL/SHY停泊、舊B高頻ETF輪動與G全退/再入；**不重跑完整帳本、不再用單股coverage或G閾值/債券期限調參**。
本批只研究事前可辨、具有不同經濟來源的3個機制：(M1)既存因子基金QUAL的上市後基本面品質指數治理；(M2)既存半導體專業基金SOXX的長期製程/資本開支風險溢酬；(G1)用**2016單一年**完成日線波動預算作2017–2025固定衛星分散。既有2016 ETF身分與pre2017方法須核，不能以2026投資話題/收益選成2017的已知策略。基金歷史已存在不等於已完成可交易SIP/配息驗收。新研究必須是長期經濟曝險，不用月/週Top-N高頻輪動、短期 I新聞窗、G Red 減碼或 Trading獨立擇時。**只有G/I/M提出投資判斷**，本輪I不產生新事件，Allocation僅按M/G已批准目標算權重/股數，Trading只計成交/買力/交割。

## 事前 DESIGN 與固定帳戶
同本GitHub發布commit封存 `RESULTS/us-c1-quality-semiconductor-riskbudget-batch-20261109/DESIGN.md` 並與INPUT/STATE/TASK同一identity。C11 do job之前核DESIGN SHA，不能改假說/基金/2016權重資料/費率以追收益。固定A原70%QQQ+30%三產業ETF等額、A2 70%QQQ+30%SPY、B 70%QQQ+30%QUAL、C 70%QQQ+30%SOXX、D原三產業ETF用2016前綴inverse-vol固定風險預算、E QUAL/SOXX 15/15固定交互、F SOXX/XLI/XLU按相同2016 inverse-vol固定G風險預算交互；另外QQQ/SPY長抱。所有策略使用相同一個2017–2025 USD100000不間斷現金帳戶、同本地交易日曆/調價口徑、富邦單邊公開佣金25bps+Section31、10bps主滑價和0/25bps敏感度、季度再平衡、T+3/T+2/T+1及已交割買力。沒資料的臂記SOURCE_LIMITED，不可換ETF/假補零/以2026行情替代。

## 這張工單的實質批次不得遞延
1. 新結果計算前核既有 Stooq本地ZIP hash、2016 ETF上市身份、QUAL/SOXX實際基金歷史代號與2016–2025可得開/收/成交日、拆股、ETF股利/費用口徑；需要前2017基金規則才能說在2016已知品質/半導體選擇邏輯。只讀舊已保存來源/負例及同引擎QQQ/SPY/原A的帳本hash，不再跑舊26/23/18組矩陣。遇合法free來源受拒不盲重試、不改身份/購資料。
2. 照 `DESIGN.md` 完成可合法臂A/A2/B/C/D/E/F及QQQ/SPY的真新多年匹配帳本，2016年只暖機/供G固定inverse-vol，**2017–2025權重不得按研究結果改動**；完整逐年 NAV、年報酬、全期CAGR/MDD/期末資產、最長恢復、費用/雙邊換手/票數、日均現金/曝險/科技與同發行人重疊，2018/2020/2022壓力和後期反彈的得失，0/10/25bps及2017–21/2022–25兩段。不可把B/C較大科技Beta當alpha；以SPY/QQQ及同預算 ETF、beta/波動、同風險調整對照拆解。
3. 研究交互矩陣：品質×半導體衛星混合 E相對B/C各自退讓/改善，半導體C×G固定風險F相對 C/D 的交互，獨立計效應與Beta/產業曝險/交易成本；不再從結果中創造第四個新規則。使用相同成本、同一USD本金/日曆。
4. 結案**每一機制獨立KEEP/REJECT/SOURCE_LIMITED**：依DESIGN事前條件，說明是否可能進C2交互/穩健性，最大可信基準為何；若所有候選不達相同資本/公平曝險而失敗，直接保留已核長抱基準，不無限重新掃品質ETF／SOXX替代商品／波動視窗／權重。若完整新行情/歷史ETF方法真無合法來源，給已能真算的A/D多年表、因為哪些缺口無法回答哪個機制，以及受影響30%衛星的可量化材料性，標 `C1_NEW_CANDIDATES_SOURCE_LIMITED`，不得以文件本身當研究完成。
5. 同工單輸出 `RESULTS/us-c1-quality-semiconductor-riskbudget-batch-20261109/REPORT.md`、`METRICS.json`、`SOURCES.json`（新同源/來源/SHA/特定年代身份）、新研究程式與回歸測試以及實際CI和readback；受限個人原始行情留本機，不推GitHub。向總管只交結果/證據/唯一下一步/接球人。

## GitHub單Writer／長線護欄
原C11 thread `01a1ac22-3621-7291-ac3e-3f6bf34c5f8a`唯一 repo Writer 和同帳本計算者。**本次GitHub發布≠原生受理；用戶在原C11執行 do job，C11先fresh核HEAD、INPUT/STATE/TASK/DESIGN blob、前案Writer停止後更新真RUNNING，再做真研究。** 可用最多兩名宿主真實可驗且無交疊寫權的唯讀helper，否則單線；不建立新TASK、平行Writer、排程或研究總表改動。此單完成只停止本 Writer，004維持 `ACTIVE_C1_COORDINATOR_CONTROLLED` 並交總管讀回續派。
2016暖機、2017–2025主研究、2026_SEALED；正常70%QQQ研究核心/30%衛星，不額外借款/槓桿/放空，不付費、不實單、不更改正式使用者股票名單、Champ/FREEZE/LIVE，不改002/003/總表/已終止風控；富邦個人實際費率/股息稅負/SIP開盤未核，研究最高 `EXPLORATORY_PROXY`／`RETROSPECTIVE_CONDITIONAL`，不可宣稱已達CAGR>50%或真實淨績效。
