# 004 C1→原C2｜SOXX高報酬前緣 × 凍結G市場風險的交互與復原

task_id: us-c2-soxx-g-frontier-interaction-20261109
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
task_type: bounded_c2_frontier_interaction_and_reentry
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
task_path: RESULTS/us-c2-soxx-g-frontier-interaction-20261109/TASK.md
design_path: RESULTS/us-c2-soxx-g-frontier-interaction-20261109/DESIGN.md
report_path: RESULTS/us-c2-soxx-g-frontier-interaction-20261109/REPORT.md
predecessor_task_id: us-c1-quality-semiconductor-riskbudget-batch-20261109
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
continuation_authorization: ACTIVE_C1_COORDINATOR_CONTROLLED

- **預計交付**：本張直接完成 Roadmap 原 C2『同池同帳本消融G與衛星配置及再入/恢復交互，拆解Beta、現金與成本』的實質研究：先把已核C1代理前緣A(70%QQQ+XLK/XLI/XLU各10%)、C(70%QQQ+30%SOXX)、QQQ與已淘汰機制分類並檢QUAL三日收盤補值對C1去留的材料性；在不變2016暖機/2017–2025 USD100000連續現金帳本、70/30和既有鎖定G信號前提下，預先登錄且實算2×2 A/C × 無G/同一凍結G 100/87.5/75 總股票曝險路徑，交逐年NAV、CAGR/MDD、最長回復、成本/換手、曝險/現金、事件危機退場—恢復—反彈損失和差中之差交互；與QQQ、SPY長抱及 C1原C/A結果同口徑比較，量化C是否因更深下跌值得G覆蓋或仍保留在高收益高回撤前緣。必交可驗KEEP_FRONTIER/REJECT_INTERACTION/SOURCE_LIMITED決策，不能再以C1新增小變體、單股coverage或純文件結案。
- **Roadmap 對應**：現行 Roadmap v3.0 仍列『C1｜同帳戶候選批次』為正在收斂階段，下一個**既有原文**階段是『C2｜交互與復原：同池同帳本消融 G／I／M、恢復與配置交互；分開選股、Beta、資金及費用貢獻』。C1前案 f4d7c97 27組已證 C(70QQQ+30SOXX)22.43%CAGR/−38.39%MDD，QQQ 20.76%/−35.12%，A 19.29%/−30.88%，C仍為RETROSPECTIVE_CONDITIONAL高風險前緣且無硬MDD上限；但尚未釐清『G同一風險控制在較高波動SOXX曝險是否發生有價值的風險/恢復交互』。本單**直接產生C2 2×2 新多年度績效/恢復路徑/交互貢獻與不依偏好任意刪除的Pareto決策**，同時直接關閉C1尚未評估的QUAL三日補價材料性；不修改 Roadmap 阶段文字、不重開原M111或微調已淘汰G/I規則，不以後續工單承諾替代本單交付。

## 原C1前案已核與原Stage選擇
f4d7c97 (research 050317e; CI 42536794198 SUCCESS)為完整前案C11結案。原STATE/TASK均DECISION_READY_NEGATIVE，Writer已停止；原C11回合 completed/idle，由本研究總管接球。原C1 M111、G袖套減碼順序、I20日、G BIL/SHY停泊、QUAL、固定逆波動及E/F混合依原證據各自不晉級。**SOXX C仍是實測高報酬、深MDD、事後高集中曝險前緣**：22.43%/−38.39%；QQQ20.76%/−35.12%；A19.29%/−30.88%。不能將未證alpha或未正式晉級寫成C全面經濟無效；沒有用戶核准硬MDD上限，先輸出完整Pareto供後續決策。

既有Roadmap v3.0列當前C1及下一個明確C2『交互與復原』。依使用者授權，本張既收斂C1成果，又**實作原C2的下一個交互實證**；不得為工單改寫Roadmap文字或任務階段，不另建C1治理/coverage單。C2交付就是本單新研究數字，不是只宣布跨階段。已見歷史不能當獨立OOS。

## 事前鎖定之唯一交互研究
與本GitHub同發布Commit的 `RESULTS/us-c2-soxx-g-frontier-interaction-20261109/DESIGN.md` 已固定2×2 A/C × G無/有以及C1原SOXX風險前緣身份；主新候選只是 `C1 = C0×既有完全凍結G`，不是重設G參數或新增M選股。C0/A0原已核，A1凍結舊G原帳戶作parity對照，C1為**唯一真正新的交互帳戶**。G=全市場總曝險上限與恢復；C/A ETF身份屬研究選擇的M研究材料，不把SOXX基金事後高報酬冒稱當年PIT優質個股的選股alpha。Allocation/Trading僅作固定權重/下一合法開盤代理下單/帳務；不得內嵌新的G、I、M擇時或修改原SOXX帳戶的基金。

## 一次完成可重播C2實驗
1. C11 原生 `do job` 後 fresh核當前HEAD/INPUT/STATE/TASK/DESIGN與原C11上一單Writer真實停止，保存宿主native回執；固定INPUT不熱修改。先唯讀復核 `RESULTS/us-c1-quality-semiconductor-riskbudget-batch-20261109/{REPORT.md,METRICS.json,SOURCES.json}` 的C0/A0及QQQ全帳本SHA、`us-c1-g-core-etf-sleeve-priority-matched-20261109` 的G燈號日期/成本/已完成凍結SHA，還有 `tools/replay_v3_batch.py` 和 `tools/replay_g_etf_priority.py` 原始風險路徑。核QUAL三日2025缺收盤估值無任何交易且無造成MDD/年度NAV/前緣變化；只有可證翻轉去留才處理價格，否則 `NON_MATERIAL_NO_REPAIR`。
2. 不重跑舊27個C1機制或任何G 26/BIL18/I23矩陣；只重播必要A0/C0/A1 parity＋**全新C1=70%QQQ+30%SOXX在前一日資料生成的原G cap100／87.5／75下同比縮股權、後於同G時鐘復原**。G來源和2020/2022/2025風險訊號、持倉季度檢視與重新進場條件不可修改；凍結原 G SHA/新DESIGN SHA。QQQ/SPY長抱作已核基準，不產生新風險訊號。
3. 同一 USD100000、2016暖機、2017–2025全期交易日、富邦公開佣金25bps/side＋適用Section31、主滑價10bps及0/25bps、T+3/T+2/T+1按既有富邦B_PHASE已交割買力；相同一組2016上市身分SOXX 2021指數/2024拆股調價口徑，不加第二次股息。原股票帳戶一致，不能預借、放空或槓桿，所有差異按實際持有曝險 vs 原G上限列出。
4. 每組2017–2025逐年NAV/淨報酬、CAGR/MDD、期末美元、最大修復期、費用/票數/換手/現金占比、QQQ×SOXX相關/科技beta、事件前後谷底避損與錯失反彈，2017–21/2022–25已曝光兩段、2020/2022/2025同窗恢復經濟影響。交 `log(C1/C0)-log(A1/A0)` 真正交互、持股組成×G總曝險×成交/費用×現金等待分解；不可拿C1較高/較低市場曝險冒充新alpha或套用未知正式券商成交口徑。列風險—報酬 Pareto（A0/A1/C0/C1/QQQ/SPY）而不先設MDD硬門檻。
5. 結論 `C2_GxSOXX_FRONTIER_RETAIN_CONDITIONAL`、`C2_GxSOXX_INTERACTION_REJECT`、`C2_GxSOXX_SOURCE_LIMITED` 三選一；原C0高集中對照不得因C1失敗而被誤改為經濟上無效。若有Pareto仍成立，僅保留供後續已定C2/C3與使用者風險效用取捨，不升正式Champion；若C1被支配或新增效果無材料性則淘汰交互本身，不再掃G參數。資料缺口只在可能翻轉風險前緣時才修，不能發純coverage。
6. `RESULTS/us-c2-soxx-g-frontier-interaction-20261109/REPORT.md`、`METRICS.json`、`SOURCES.json`、必要一次新回放程式/相關本機測試/真實CI，保存原始來源SHA及所用市場調整價/權息/交割限制；原始有版權資料保留local，不提交公開原始價序。結案STATE/TASK記 native收據、commit/CI/SHA/決策/Writer stopped。整體004繼續 `ACTIVE_C1_COORDINATOR_CONTROLLED`（C2為原Roadmap下一研究工作包，不改整體現行Roadmap stage），由總管讀回再選下一個材料性工作。

## 不可變更的權限／分工
原 C_AIStock_11 thread `01a1ac22-3621-7291-ac3e-3f6bf34c5f8a` 唯一 Repo Writer、唯一研究帳戶計算者，不另起平行Writer或新 Agent；若宿主有真正合規獨立唯讀工具可讓最多2位helper核數，但無必要就單線。GitHub派工僅發布，**不代表原生已受理**，總管先核收回執後使用者在原C11 `do job`，宿主驗證真identity才開始。2016暖機、2017–2025研究、2026 SEALED；已交割USD100000全額複利、正常70%QQQ核心/30%衛星、零預算無付費/實單/槓桿/借款/放空、不得修改002/003/總表/已停止風控、不得自動採納/Champion/FREEZE/LIVE。富邦個人費率、SIP及實際股息/成交未知，只能說EXPLORATORY_PROXY或RETROSPECTIVE_CONDITIONAL。
