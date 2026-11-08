# 004 C1｜第二歷史衛星母體 × M 跨池配對績效與樣本依賴決策

task_id: us-c1-second-pit-satellite-pool-m-crosscohort-20261109
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
task_type: bounded_cross_cohort_substantive_research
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
task_path: RESULTS/us-c1-second-pit-satellite-pool-m-crosscohort-20261109/TASK.md
report_path: RESULTS/us-c1-second-pit-satellite-pool-m-crosscohort-20261109/REPORT.md
predecessor_task_id: us-v3-goal-driven-batch-research-20261109
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
scope_resume_authorization: THIS_SINGLE_TASK_ONLY

- **預計交付**：同一工單完成 2020/01/30 當時已披露 XLK 半導體／XLI 工業／XLU 公用事業「第二歷史衛星母體」與原 2016 固定九檔，在共同合法可比較的多年度區間（優先 2020/01/31–2025/12/31；不足部分必須標示起訖及覆蓋）的 M 選股跨池配對績效。以同一 USD100,000、核心70%/衛星30%、同費率/交易/日曆及可知公司行動計算，交出原 M 與第二池 M、同池等權、同池流動性/產業ETF 對照的逐年 NAV/報酬、CAGR、MDD、成本/換手、現金/集中度與相對差；另列跨池選股、ETF替代、存活者/權息缺口敏感度，以及「M增量能否跨母體成立」可核PASS/FAIL/資料受限決策。禁止只交單股排名/coverage/財報補洞；若完整跨池報酬被已證缺口阻擋，必須用可用的足夠長合法配對樣本給出量化結果，逐項量化缺口影響是否足以翻轉跨池結論，未達推論資格則明確NO-GO。
- **Roadmap 對應**：Roadmap v3.0 當前 C1「跨年度同帳戶策略候選實證」：前案19組 2017–2025固定九檔品質/淺防禦已證實選股優勢不穩（GE/EXC移除會翻轉）；本單直接交付 **第二個有PIT來源的歷史候選母體×相同市場期間的M選股配對帳戶績效**，解除 C1 中「固定九檔來源/分拆偏差使M跨樣本是否有效無法判斷」的已證研究阻塞，決定 M 是否繼續進 C2/需淘汰。2020/01/30歷史XLK/XLI/XLU申報持股與2016固定九檔來源已存；對照組同一實際可比較區間，不能拿2017–2019績效冒充2020才能上市/納入的標的。即使結果為負或資料受限，須提交足以支持C1保留/淘汰/NO-GO的量化跨池結論；下一張可能做什麼不能替本單通過。

## 原則及接續
使用者已明確授權「Go next，請派工」：限本張恢復004 C1實質研究，不解除上輪「其他後續研究/派工暫停」。只向原 C_AIStock_11 的 `01a1ac22-3621-7291-ac3e-3f6bf34c5f8a` 發布 GitHub Input；真正原生執行需使用者在原Codex呼叫 do job，並由C11核最新HEAD/INPUT blob/STATE/TASK與前Writer停止證據才可同步 RUNNING。不要把發布視為執行，沿既有唯一Writer/真實原生回執規則。
先讀最新 `RESEARCH_ROADMAP.md` v3.0、`CENTRAL/SPEC.md`、`CENTRAL/DISPATCH_CONTRACT.md`、`CENTRAL/CURRENT_STATUS.md`、STATE/TASK；前案 `RESULTS/us-v3-goal-driven-batch-research-20261109/{REPORT.md,DESIGN.md,METRICS.json,SOURCES.json}` 已提供 19 組固定九檔及兩個負候選。復用前案公平帳本與雜湊，不可重新跑CFTC、舊G、已被拒的Alpaca/QuantConnect採集、ODFL/J/URI單股補洞。當期唯一主線是 **M跨歷史母體的實際收益對照**，不可降為補更多排名或資料覆蓋率。

## 一、PIT第二歷史衛星池：時間合法的設計
- 載入已有 `RESULTS/us-m-historical-universe-quality-migration-20261108/{REPORT.md,RANKINGS.json,SOURCES.json}`、`RESULTS/us-2020-xli-six-sec-m-comparables-20261109/`、`RESULTS/us-2020-xli-missing-ohlcv-exits-20261108/`。2020/01/30 PIT開盤截面原有 XLK 半導體14、XLI工業69、XLU公用事業28（歷史披露基礎），**這是2020候選池而非2017全期候選池**。原2016九檔 NVDA/INTC/MU、GE/BA/LMT、NEE/EXC/DUK 作原始對照，須只在兩池都有資格且可比較的同一2020起區間配對。2025/11/28截面可作另一個 PIT 名單遷移/持續性診斷，但**不能用來提早挑選2020/2017標的**。
- 預註冊公平研究規格，與既有原 M 品質分數（營收同比成長×自由現金流率/正FCF資格）保持可比。候選池可依已知缺口材料性收斂，但不可事後按贏家/退市結果挑股票；用現存時點成分和原報告完整分母/拒入原因，必須保留基金行業和 ETF fallback。2020同窗固定候選池與真正每季 P-I-T 動態調整分開命名：沒有逐次當期公開新母體就只能叫 `2020_ASOF_FROZEN_COHORT_CONDITIONAL`，不能假稱全年動態選股。次級研究可以採已驗2025/11/28截面，但該截面不具2020–2025的前視選股權。
- 同三袖套各10%且核心 SPY70%或與前案完全一致的同口徑核心；原 M 首名、第二池 M 首名、同池可交易候選等權、同池流動性首名、產業ETF fallback，以及SPY/QQQ長抱作基準。別因名單差異同時改 G/成本/配置：**本輪先G/I固定或關閉，只辨認 M與母體效應**。進出場/資金按照同一既存富邦模擬時鐘、T+3/T+2/T+1及合法已交割買力。
- 2020 cohort 可能有 RTN/UTX/ARNC/FBHS/舊IR/INFO/NLSN/KSU 等後續退出；已有公司權益事件但跨境入帳尚 UNKNOWN。優先選不受權益缺口污染的足夠長相同配對窗口，或將已知併購換股和未核現金影響用單獨敏感度/最壞上下界標示。不可把現今ticker/存活股反填2020，不能用現價調整推定已付股息/可交易開盤；不可將缺價填0或默默排除輸家。

## 二、實質驗收（不以coverage或單股診斷取代）
- **時間/收益資料 Gate**：先用現存合法可計算的歷史股票/ETF報價、企業行動和財報 P-I-T，查2020/01/30後跨年可比較窗口。不要先要求全體111檔全期正式SIP來阻擋代理研究。明確登錄每年可觀測日期、候選可排名、可成交證據層級、未觀測/退市/出場機制，以及對NAV材料性。
- **直接執行跨池配對**：優先在2020/01/31–2025/12/31共同區間完成完整多年度同帳戶重播，逐年NAV/報酬、CAGR/MDD、期末資產、同成本/現金/換手/集中度、M vs matched ETF/等權/流動性及原固定池差。若正式全期受未證權益/開盤所限，先執行已有資料可證的多年度代理配對與受影響股票的區間/成本敏感度，不得以「等資料完善」拒絕所有研究。2020–2025與原2017–2025結果**不可直接比CAGR差**，需把原池同一2020起區間截出、用同資金時點重置公平比較；重置只限獨立配對帳戶，不得將它串接成既有2017年連續帳戶。
- **至少回答四個問題**：（a）M在新池相對同池等權/流動性/產業ETF是否有正淨增量？（b）2016固定9池與2020當期池選擇差是否使2020同窗CAGR/MDD/終值顯著改變？（c）在剔除/保留分拆公司、退市缺失、財報缺口的有界情境下，結果是否翻轉？（d）所得證據能否支持將M進入C2（而非只是beta、倖存者效應或事後池）？
- **資料實在不足**：不得虛構長期績效或不合法抓取禁用資料；交合法最長多年度可比子區間的實算、時間覆蓋、最小可觀察分母及missing-not-at-random/權益價值上下界。若無任何足以比較 M 增量的合法同窗，應直接交 `C1_CROSSPOOL_UNIDENTIFIABLE_NO_GO`，有數字證據說明「哪些缺口可翻轉哪個結論」、不得聲稱完成跨池配對或繼續單股補洞。完整 C1 跨池正/負結果必須有真正的配對帳本，若未能計算則誠實 `SOURCE_LIMITED`。
- 最終 `RESULTS/us-c1-second-pit-satellite-pool-m-crosscohort-20261109/REPORT.md`、`DESIGN.md`、`SOURCES.json`、聚合 `METRICS.json`、必要可重播研究程式與回歸測試，明列資料期間、時點母體、原始/調整價格語義、所有控制組的相同起訖日與交易成本、年度收益表、CAGR/MDD、候選篩選/淘汰結論與是否已解除固定九檔樣本依賴。原始版權受限行情不得提交公開GitHub；原來源/雜湊/權利限制保留。研究報告用 `EXPLORATORY_PROXY` 或 `RETROSPECTIVE_CONDITIONAL`，不能宣稱 `FORMAL_VALIDATED`（正式SIP仍未通過）。不重算2026。

## 三、工單收斂與分工
C11唯一 Repo Writer 與唯一共用帳戶計算/決策者；若宿主可驗同配置且確實能並行，最多2位唯讀helper：一位查歷史成分/退市與法人行動材料性，一位獨立驗原M vs ETF基準/成本配對。否則C11單線，禁止假稱原生分派。若看似有4+任務仍整合為**一張**TASK，在同一工單內順序完成，不能衍生一張張新資料補洞任務。回報結果／下一步／接球人，研究完成須在現有STATE與原TASK記真終態、Writer停止/完成SHA/CI真實狀況。除下一次使用者再明確授權外，004後續仍暫停研究及自動派工。

## Fixed financial/safety constraints
零預算；2016暖機、2017–2025研究邊界、2026_SEALED；同一USD100000已交割本金、無入出金/借貸/放空/槓桿；常態70%核心ETF＋30%成長衛星；富邦公開25bps/side情境、滑價另列及分項SEC賣出費與交割；無實單/無LIVE/無付費新帳號/無權限更動/無Champion/Freeze或跨002/003寫入。
