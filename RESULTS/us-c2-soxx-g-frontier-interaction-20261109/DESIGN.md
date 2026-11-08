# 004｜C1前緣交接至原C2交互／恢復：事前登錄
task_id: us-c2-soxx-g-frontier-interaction-20261109
preregistration_status: FROZEN_BEFORE_NEW_RESEARCH_OUTCOME
roadmap_reference: RESEARCH_ROADMAP.md_v3.0_C1_to_C2
analysis_scope: 2017-2025_SINGLE_CONTINUOUS_USD100000
warmup: 2016
holdout: 2026_SEALED
core_satellite: QQQ_70_SATELLITE_30
research_identity: EXPLORATORY_PROXY_WITH_SOXX_RETROSPECTIVE_CONDITIONAL
no_model_adoption: true

## 依已核證據定義的研究問題
C1已證 A=(70%QQQ+10%XLK+10%XLI+10%XLU) 2017–2025代理年化19.29%、MDD−30.88%；C=(70%QQQ+30%SOXX)22.43%、MDD−38.39%；QQQ長抱20.76%、MDD−35.12%。C 比 QQQ 高1.67pp CAGR，同時多3.28pp回撤，為可行的歷史風險—報酬 Pareto 對照，**不是已證成alpha或2026正式推薦**；使用者尚未核准MDD硬上限，因此不得自行用單一閾值淘汰C。

過往A上固定G淺防禦 (G總股票目標 100%/87.5%/75%) 已實測減少MDD而犧牲複利。G市場風險與C高產業beta／較深回撤可能有**不同交互**，當前既有 C1 結果無法判定對C的效果；只准回答這個新問題，不能反過來搜尋G訊號、再入天數、指標、費率或新ETF。
H1：C和凍結G疊加，相對A和G疊加有可觀測且材料性的G×高半導體曝險交互，可能改善C較深的2022、2025回撤，而保留與QQQ不同的風險收益前緣。
H0：高beta SOXX使停泊與反彈錯失更昂貴，G×C未提升風險/報酬前緣，現有C的報酬優勢主要只是科技/半導體集中而非新增alpha。

## 固定同帳戶2×2（不屬於四個新C1假說）
- A0：原2017–2025 70/30 A長抱，不加G，須依原報告 SHA 與逐日帳戶parity，勿重跑舊27組矩陣。
- A1：相同A，採**完全未調參**的 `tools/replay_v3_batch.py`／`tools/replay_g_etf_priority.py` 已封存G shallow_path（當日只用上一完成交易日SPY對63交易日高點回撤與9個產業ETF既有100日廣度，cap100%、87.5%、75%，原恢復/買回日期不改）。此臂先驗與前案 G等比例縮曝險約17.54%/−30.25%的相同口徑帳戶parity。若舊資料/原碼不相容，先核因果原因，不創新G替代版。
- C0：原70%QQQ+30%SOXX長抱，C1資料/程式/報表SHA核查與逐日回放parity，2017–2025資料不改2016已存在的基金身分、2021指數變更、2024拆股調價。
- C1：相同C，在**與A1逐交易日完全一致**的G市場cap路徑按同一比例同時縮放QQQ/SOXX股票權重，G恢復即按同一上限重入；不讓Trading加自己的買回/停損決策。標的、時鐘、比例皆在交易前已定，不增加第三種G政策。
- QQQ/SPY長抱為共同參考，C相對QQQ的高集中超額不能先驗視為alpha。正常市場所有ETF股票配置保留70%核心＋30%衛星；只有已凍結G可合法降低全帳戶股權曝險，剩餘停泊**零息現金**（不可重開已失敗BIL/SHY停泊）。

## 公平比較及預註冊指標
2016暖機；2017–2025逐日共用既有合法Stooq代理封存資料 `d_us_txt.zip` 原 SHA `cebc2bab22fdda0149cbaa83b019eb1e0c4adb4bdf46694b92f8372ce14930b8`、富邦B_PHASE/USD100000現金帳、整股、T+3/T+2/T+1及富邦已知公開單邊25bps＋Section31、模擬滑價單邊10bps主情境/0、25bps敏感度。各帳戶**獨立**模擬同一無入提款不借款不放空的現金帳，C0/A0要與C1封存數據全日parity，A1與前G報告同設定parity。回放有缺價與交易/權益阻塞時只停受影響的正式宣稱，已有合法子分析仍交分母和材料性；不補2026行情報價。
指標：四臂逐年期末NAV/淨年報酬、全期CAGR/MDD、最長修復、期末美元、每日cap和實現曝險/現金、基金重疊/集中/回撤、佣金/滑價/監管費/成交票/換手與當期交割日。主交互以期末對數財富 `log(C1/C0) - log(A1/A0)` 及相同日期C1/C0比A1/A0的風險報酬來解釋；需量化相同G cap但因整股/買力/成交而有的實現股權曝險差。多年度比較採2017–2021、2022–2025（已曝光非新OOS）及2018/2020/2022/2025回撤—反彈路徑，分解原G避險、反彈錯失、股權beta/產業成分/現金費用，分別列確實能計算的數字與剩餘UNKNOWN。
C0較A0高報酬但更深MDD，正當研究目的是建立**不預設使用者效用函數**的Pareto；不可虛構硬MDD上限、宣稱C正式晉級或負論述抹掉C的高報酬。

## 材料性：QUAL三個補價日，只在本單一併審
2025-05-22/23/29 QUAL 三個收盤缺口係上一批用公眾可核收盤估值補入，前案已證在27帳均沒有委託/重試、年末NAV不變，且其主MDD峰谷落在其他日期。本單只核原SHA/委託日/年末NAV／最大MDD／交互順位是否受到這三日估值差影響，材料性小於任何可翻轉Pareto的閾值則作 `NON_MATERIAL_NO_REPAIR`。不再建立獨立QUAL行情補洞，也不變更原C1報告。

## C2決策/停止
`C2_GxSOXX_FRONTIER_RETAIN_CONDITIONAL`：C1（SOXX＋凍結G）與A1/Q​​QQ及C0形成真實風險回報非支配前緣，且從同成本/時間/目標G曝險交互可實算，回撤改善不能只靠不可執行資金或數據缺口；保留為RETROSPECTIVE_CONDITIONAL，**不是正式alpha/Champion**，需要下一階段材料性/使用者風險偏好方可決策正式採用。
`C2_GxSOXX_INTERACTION_REJECT`：C1被C0、A0/A1或QQQ在CAGR與MDD同時支配，或新增G×C交互改善不足、成本和再入使不利，未形成獨立有意義前緣。此判定不等於C0長期高風險對照無經濟價值。
`C2_GxSOXX_SOURCE_LIMITED`：凍結G對照、SOXX拆股或配息、合法日線不能有經濟上可比的多年回放；交已能真實算的幾個同窗多年帳戶及已證材料性/負結論，不只coverage/文件。缺口若不影響前緣判斷，就不額外補洞。

固定2×2和已登錄敏感度一次跑完即可停止；不得再為湊>50%或找正alpha掃G閾值/新ETF/保護期限；保留原C1的所有負決策，無2026新資料/Champion/正式交易。
