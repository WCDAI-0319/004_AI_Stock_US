# 004 原C3｜共同ETF價源 × A0/A1峰谷材料性：單張有界驗證與來源停止決策

task_id: us-c3-shared-price-extrema-joint-materiality-20261109
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
task_type: bounded_c3_joint_source_error_frontier_materiality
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
task_path: RESULTS/us-c3-shared-price-extrema-joint-materiality-20261109/TASK.md
design_path: RESULTS/us-c3-shared-price-extrema-joint-materiality-20261109/DESIGN.md
report_path: RESULTS/us-c3-shared-price-extrema-joint-materiality-20261109/REPORT.md
predecessor_task_id: us-c3-frontier-rolling-cost-source-materiality-20261109
predecessor_status: DECISION_READY_SOURCE_LIMITED
predecessor_writer_stopped: true
continuation_authorization: ACTIVE_C1_COORDINATOR_CONTROLLED

- **預計交付**：本張只針對已證C3最脆弱的A1/A0峰谷回撤差作一次新的有界組合級研究：鎖定前案25/50bps情境下四前緣A0/A1/C0/QQQ，對2021-12-27與2022-10-14共同峰谷、QQQ的2021-11-19與2022-11-03峰谷及演算法判定之鄰近日替代極值，用同一ETF同一天同一價格偏差同步作用於所有持有該ETF之帳戶，實算共同來源誤差×真持倉×成本/交割後的新MDD、回撤支配與前緣翻轉最小門檻；復用已保存合法Kibot QQQ評估日線/官方權息公告等獨立日期資料，明列原價/調價/除息可比性和未取得XLK/XLI/XLU獨立日線的材料性。一次交來源/差異與反事實完整數值、A0/A1/C0/QQQ逐年NAV/CAGR/MDD/成本/曝險/反彈是否影響、KEEP/FLIP/SOURCE_LIMITED明確C3決策與有界停止；不能只補四筆coverage或把單臂0.170%當成已發生資料錯誤，不跨入C4或正式鎖定。
- **Roadmap 對應**：Roadmap v3.0 原C3要求按材料性驗行情/權息/成本/成交及風險報酬前緣可鎖定性。前案3ba0317已完成42216個rolling窗口、50bps壓力、45筆年度發行人驗證，四組代理前緣仍非支配但皆NOT_LOCKABLE；其REPORT明確指出A1在50bps下對A0回撤優勢僅0.235pp且『僅擾動A1』0.170%對稱NAV誤差可能翻轉，尚未驗同源ETF價格誤差同時作用於A0/A1/QQQ/C0的真持倉和相鄰峰谷替代。這是當期**已被證實具有材料性**且可使用舊帳本、封存Kibot QQQ片段及SEC/發行人權息原件做有界定量檢驗的C3阻塞；本單直接交共同誤差翻轉／不翻轉的可核經濟結論及免費資料不可解除時停止判定，無須修改Roadmap、不重開C1失敗機制、不將後續資料補洞當作本單交付。

## 原始C3證據與新研究的可核必要性
前一C11已於 main `3ba0317e35e886054ed8dca22d97fe71de03af5c` 結案，`STATE f37833a2299f1fe8e24b0fc71ff2f4921a3a659b`及`TASK c747f52f3cd77a7997e1548af6175016c04cb8c2` 雙為 DECISION_READY_SOURCE_LIMITED、Writer stopped，原研究 `83fbf3012d1ad63cd1beea1bc1f714f6542b3f20` 的CI `42541216595` SUCCESS，132 local tests；結案沒有額外CI。REPORT `44b1d8f5260ac99acbab5e9e0434eba56ece3f8a` 已獨立讀回，四代理前緣在50bps費率仍非支配，45年度基金來源差不足推翻C0較QQQ之長期報酬。唯A1對A0的50bps MDD差0.235pp，而過去0.170%只是**一臂**假設誤差。新C3阻塞是同ETF同步價格異常是否真正會動搖共同峰谷A1風險資格，而非全市場SIP補齊。前案M111/G減碼/I固定20日/G停泊等已淘汰，不重開。

## 預先登錄（同發布Commit）
`RESULTS/us-c3-shared-price-extrema-joint-materiality-20261109/DESIGN.md` 與固定 INPUT/TASK/STATE 同一 GitHub commit發布，固定四臂、日期、鄰近日篩選演算法、共用ETF同日同價格擾動、3個風險圖樣/固定網格、已存Kibot QQQ合法評估來源與來源拒絕清單、受限來源的當單停止條件。不能看結果後新增更漂亮的資產/日子/費率/G改參。2017–2025屬已曝光研究，絕不稱新盲OOS。

## 同一張工單必交C3實質結果
1. 唯讀檢 `RESULTS/us-c3-frontier-rolling-cost-source-materiality-20261109/{REPORT.md,METRICS.json,SOURCES.json}` 與 `tools/replay_frontier_robustness.py` 已存本機日NAV/成交帳hash，及 `us-c2-soxx-g-frontier-interaction-20261109` 原G、SOXX身份與原帳務。既存四前緣A0/A1/C0/QQQ、主25bps與保守50bps、SOXX代理，禁止重算所有舊rolling/C1/C2或任何新G/I/M策略。完整帳戶沿2016暖機/2017–2025/USD100000/70/30及原富邦B_PHASE時鐘。
2. 僅對已註冊四個峰谷日及原NAV接近可替代的同區間鄰近日，驗同源價差應如何**同步**投影到兩個重疊ETF帳戶A0/A1及QQQ/C0；同資產同日必同一`δ`，帳戶屬於不同ETF配置/現金與G cap則差值按真持有數計。重建實際MDD峰谷/替代日期與Pareto，不可用僅一臂0.170%錯誤當真來源反例。若有委託須同時計入開盤價格、已交割現金/佣金與重放受影響的後續買回；若只是收盤mark情境，不能虛構實際全年成本/終值。
3. 用同一已封存QQQ Kibot訪客未調整日線及Stooq調價研究代理在這幾天做合法來源時鐘/價位/復權及配息對照，使用先前原收據與授權，不重新下載或繞過已拒來源。看 SEC/發行人過往公開配息事件是否落在錨定區間；口徑不同標INCOMPARABLE。XLK/XLI/XLU/SOXX若沒有合法獨立當日價格，精確指出未能驗的投影權重和可翻轉最小資產/日期風險邊界，不能把QQQ驗過外推到所有資產或假稱券商實際已支付股息。
4. 新的**共同shock材料性矩陣**：依同commit設計固定共用全部資產、QQQ相對產業、單一ETF三種shock圖樣及±0.05/0.10/0.17/0.25/0.50%因子；逐臂同時日價衝擊，四帳戶各出MDD/候選峰谷/如適用累計NAV、A1↔A0、A0↔QQQ、QQQ↔C0回撤排序及CAGR/MDD雙軸Pareto。主25bps/50bps都做必要新敏感度；報實際price source與合成shock**截然不同**。最低共同資產衝擊令A1失去50bps回撤優勢多少、是否超過已合法能證的同價源差；不得只做固定峰谷的一臂試算。
5. 每組列基準逐年NAV/淨報酬、CAGR/MDD/買力/現金/曝險/交易成本、2022回撤反彈與共源在有持倉時的敏感度。新證據只能來自具確定來源與可比口徑的片段；若未找到合法可比新資料，仍必須完成上述同資產組合矩陣和哪個價格/交易權益差額才翻轉的定量結果，**同本單**做`C3_JOINT_SOURCE_LIMITED_STOP`。資料缺口若不能改變任何經濟選擇，就`NO_REPAIR`且停止；無新增權限時不能繼續重發C3資料切片新工單。
6. 交 `RESULTS/us-c3-shared-price-extrema-joint-materiality-20261109/REPORT.md`, `METRICS.json`, `SOURCES.json`, 必要最小研究程式/回歸測試及真CI，真實證據、帳本/本機輸出SHA、前舊資料指紋/授權條款、已拒來源清單，不提交raw有版權價格。採同commit DESIGN三選一`C3_JOINT_PRICE_MATERIALITY_CONFIRMED_FLIP` / `C3_JOINT_PRICE_NO_VERIFIED_FLIP_PROXY_RETAIN` / `C3_JOINT_SOURCE_LIMITED_STOP`。不能承認正式LOCKABLE、FREEZE/Champion/開2026/付費實單，維持原4組代理風險前緣的既有歷史描述或清楚標明已實證翻轉。

## 執行及權限紅線
仍原C_AIStock_11 thread `01a1ac22-3621-7291-ac3e-3f6bf34c5f8a` 唯一Repo Writer/同帳戶計算者。這是GitHub發布，不是native DO；C11收到原生`do job`後先fresh核HEAD/INPUT/TASK/STATE/DESIGN SHA及前Writer stopped，記native受理再執行，結案Writer停寫，整體004`ACTIVE_C1_COORDINATOR_CONTROLLED`。不另開Writer/新工單/私人金融路徑。0元預算，2016暖機、2017–2025已交割USD100000現金不入/提款、不借貸槓桿放空、正常70%QQQ+30%衛星、2026SEALED；只有G/I/M能決定投資，本單沒有新增交易訊號，Allocation/Trading僅重放已核策略及現金/費用；不碰002/003/總表/停止風控、正式股票名單或任何實單。若真有合格原生唯讀helper可最多2個，但此單小範圍預設C11單線。
