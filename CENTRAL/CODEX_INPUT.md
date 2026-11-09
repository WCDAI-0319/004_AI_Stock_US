# 004 原C3｜已知Pareto前緣滾動穩健性、成本與權息材料性批次

task_id: us-c3-frontier-rolling-cost-source-materiality-20261109
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
task_type: bounded_c3_frontier_rolling_cost_source_robustness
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
task_path: RESULTS/us-c3-frontier-rolling-cost-source-materiality-20261109/TASK.md
design_path: RESULTS/us-c3-frontier-rolling-cost-source-materiality-20261109/DESIGN.md
report_path: RESULTS/us-c3-frontier-rolling-cost-source-materiality-20261109/REPORT.md
predecessor_task_id: us-c2-soxx-g-frontier-interaction-20261109
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
continuation_authorization: ACTIVE_C1_COORDINATOR_CONTROLLED

- **預計交付**：本張按原Roadmap v3.0 C3「前後段／滾動穩健性與材料性驗行情、權息、成本、成交，交風險報酬前緣及可鎖定候選」直接完成新量化結果：鎖定既有A0(70%QQQ+3×10%XLK/XLI/XLU)、A1(同A+原凍結G)、C0(70%QQQ+30%SOXX)和QQQ長抱這四個已核Pareto方案，SPY僅背景；在2017–2025 USD100000同一連續帳戶、相同2016暖機/成交/交割來源下，實算固定252/504/756交易日滾動績效與勝負/最大回撤/恢復的分布、預先固定較高費率/滑價成本壓力、新舊權息/調整價來源缺口的翻轉門檻與可以真正核實的組合敏感度，交完整逐年NAV、全期CAGR/MDD、成本/曝險/現金、危機—反彈與前緣在多成本/資料口徑下是否存續，逐一判穩健保留/被支配淘汰/資料限制未具鎖定資格。不得重跑C1/C2完整舊矩陣、不增加投資機制、不把2026或已曝光時段稱新OOS、不自動Freeze/Champion。
- **Roadmap 對應**：現行Roadmap v3.0明確C3『穩健性與鎖定』：2017–2021前綴、2022–2025後段與滾動檢查，依材料性驗行情、退市、公司行動、費用、成交，交風險報酬前緣與可鎖定候選（不是直接FREEZE）。原C2 75b365e已完成SOXX×凍結G的2×2實算且判REJECT，仍有A0 19.29%/−30.88%、A1 17.54%/−30.25%、QQQ 20.76%/−35.12%、C0 SOXX 22.43%/−38.39%四個已核歷史代理非支配取捨；尚未回答C0對QQQ多1.67pp報酬及深3.28pp回撤在滾動樣本、真可能費率差與2017–2020權息價格口徑不完整下是否穩健，亦未量化A0/A1靠近回撤前緣是否會翻轉。本單**直接**以既有帳本的全期/滾動及新增成本與資料材料性對照完成原C3一部分並清楚判去留；不依靠改Roadmap、文件治理/coverage、下一單或重開已淘汰的G/I/M機制通過Gate。

## 前案收斂與本單定位
原 C11 已結案 main 75b365e（research 0779bd9 / CI 42538551087 SUCCESS），原 STATE/TASK均 DECISION_READY_NEGATIVE、writer_stopped=true。C2已驗SOXX×G C1 年化20.48%、MDD−37.45%，三滑價被QQQ20.76%/−35.12%支配，主交互−1.191 log pp；淘汰本次 G×SOXX交互，保留 C0 22.43%/−38.39% 的高風險事後Pareto；QUAL三日估值 `NON_MATERIAL_NO_REPAIR`。C1歷史G減碼順序/I固定窗/G債券停泊/M111及QUAL、固定逆波、E/F等前案負結果保持原狀，不重開。
目前 `RESEARCH_ROADMAP.md` v3.0原文仍寫C1為目前階段，但有既定C3「穩健性與鎖定」交付。依使用者授權從已有C1/C2可信前緣進入**原Roadmap C3研究工作包**，非改寫Roadmap以過關，不宣稱已正式完成C1/C2所有可能研究或進行任何策略FREEZE。

## 與派工同commit封存的C3實質設計
在新增回測前同時發布 `RESULTS/us-c3-frontier-rolling-cost-source-materiality-20261109/DESIGN.md`。只對A0/A1/C0/QQQ做 C3固定 252/504/756 交易日 rolling，同現有連續帳戶的每段NAV回報及MDD／恢復、固定2017–21/2022–25已曝光分段和2018/2020/2022/2025壓力—反彈。成本僅新增一種保守情境 **佣金每邊50bps+滑價每邊10bps**，其餘舊25bps+0/10/25bps只核指紋與引用，不因研究結果重選任何費率或ETF。第三軸以合法來源/已核價值差額量化SOXX/QQQ及A0/A1的權息/真成交口徑可能翻轉前緣之材料性，否則保留`SOURCE_LIMITED_NOT_LOCKABLE`而非無限補檔。
完整帳本只重播新增費率的四組與必要新rolling（舊25bps原每日帳本直接從封存讀回/最小parity核驗），不重跑27/C2 18/C1 G26/I23/債券18整個歷史研究矩陣。CAGR>50%不是可以用歷史挑ETF/權重/事件窗的理由；此次C3不是找新候選，而是驗原C1/C2前緣的穩健性。

## 本單必須交的研究數值及決策
1. Preflight先唯讀核 C1 `RESULTS/us-c1-quality-semiconductor-riskbudget-batch-20261109/{REPORT.md,METRICS.json,SOURCES.json}` 及 C2 `RESULTS/us-c2-soxx-g-frontier-interaction-20261109/{REPORT.md,METRICS.json,SOURCES.json}` 的報告sha、正確免費來源、經濟結果和交割帳本。2016 SOXX資格、2021指數變更、2024拆股、ETF配息調價口徑及 2026封存不改。C0/QQQ比價只稱回溯研究風險溢酬，SOXX的2026話題不是2017年的時點選股證據。
2. 真正新的**滾動視窗檢驗**：使用全期相同已成交現金帳每日NAV，固定 252/504/756 交易日逐窗列勝出比例/最低報酬/最深區間MDD、C0對QQQ及A0/A1勝負、同日局部反彈/回復；資料窗重疊明列不獨立。前2017–21/後2022–25僅已曝光診斷，不能稱OOS。
3. 新**費用情境**：沿同原 2017–2025 與 70/30 同引擎，對 A0/A1/C0/QQQ 跑25bps舊方案parity及50bps/side委託+10bps滑價壓力，交各年度NAV/年回報/全期CAGR/MDD/總費用/票數/換手/股票曝險/可用現金；同時固定驗舊0/10/25bps滑價，做成本×rolling前緣矩陣，不把增加的佣金宣稱使用者現行實收或調低舊費用。
4. **資料/權息材料性**：先算目前 C0對QQQ終值差約USD71,907 與3.28pp MDD較深的break-even估值/每段價格收益差。把issuer年總報酬、SOXX 2021/2023指數變更、2024 3:1 split及已驗2017–2020資料缺口按發行人年份/公開時點逐項核對，只有可能翻轉前緣結果的合法缺失才在同單補資料；若不具材料性寫明`NO_REPAIR`。絕不可以調整價假設富邦已收配息/券商稅費；正式SIP/股利/佣金仍需法定/實收證據，不應偽稱正式淨績效。
5. **逐候選 C3 判斷**：A0/A1/C0/QQQ各按事前 `C3_FRONTIER_ROBUST_PROXY_ONLY` / `C3_FRONTIER_NOT_ROBUST` / `C3_SOURCE_LIMITED_NOT_LOCKABLE` 做層次明確的研究結論，並交C3有效的代價/最強可信前緣；若 C0只在部分期間勝出、其他時段變差，不可依未知使用者MDD偏好替他定冠軍/淘汰經濟價值。可用前緣不能等同正式模型候選LOCKABLE；沒有免費真成交及權息時顯示受限、明確停止條件。
6. 成果同一 `RESULTS/us-c3-frontier-rolling-cost-source-materiality-20261109/REPORT.md`、`METRICS.json`、`SOURCES.json`、必要最小重播程式和測試、實際CI及sha，絕不只交治理/coverage或對舊報告抄表。C11 Writer結案停寫但004整體仍`ACTIVE_C1_COORDINATOR_CONTROLLED`。讀回後總管判斷C3能否形成可供使用者確認風險偏好與正式來源的選擇點，不自動另發工單。

## 原C11唯一Writer與不可變更授權
本GitHub工單發布不等於原生執行。原 C_AIStock_11 thread `01a1ac22-3621-7291-ac3e-3f6bf34c5f8a`，使用者在原生 `do job` 後由C11核HEAD/INPUT/STATE/TASK/DESIGN與前任Writer停止，記真RUNNING/native後才研究。原C11單Writer及唯一美元帳戶計算者，若宿主確有獨立且可查收據的唯讀helper最多2位、不另起平行Writer，不改已發布固定INPUT。零預算、2016暖機、2017–2025研究、USD100000現金連續複利、70%QQQ+30%衛星、2026 SEALED，不交易/不付費/不改正式名單/不借貸槓桿放空/不自動Champion/FREEZE/LIVE；只有G/I/M產生投資判斷，本單無新投資訊號，Allocation/Trading僅處理舊訊號權重、成交/交割，禁碰002/003、總表、已終止風控。
