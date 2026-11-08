# 004｜GIM 核心ETF70%＋衛星30%｜資訊到持倉決策實證（到下一個使用者決策點）

task_id: us-gim-70130-decision-checkpoint-20261108
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
executor: C_AIStock_11
writer: C_AIStock_11
publication_status: PUBLISHED_NOT_ADMITTED
native_codex_started: false
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
task_path: RESULTS/us-gim-70130-decision-checkpoint-20261108/TASK.md
report_path: RESULTS/us-gim-70130-decision-checkpoint-20261108/REPORT.md
work_class: L3
requested_main_profile: SOL_HIGH
success_gate: GIM_EVENT_TO_ALLOCATION_DECISION_READY
predecessor_task_id: us-cb-dual-sleeve-factorial-20261108
predecessor_status: RESEARCH_CHECKPOINT
predecessor_writer_stopped: true
predecessor_input_blob_sha: a296882254582bc2e2e3009aac86771c792f70ca
predecessor_report_blob_sha: 32d0ddbcee44b32820b47a262896141c7bae156e

使用者「Ok 派工到下個決策點」正式批准004從舊80/20 C+B ETF輪動研究**切換到Roadmap v2.2真正GIM實證**，沿原生Codex既有thread接手，到 `GIM_EVENT_TO_ALLOCATION_DECISION_READY` 才停止，研究允許合法資料取得/更改程式/測試/commit/push及自主追查來源失敗，不需中途一般GO。舊accepted TASK/REPORT、predecessor歷史保留不能竄改；新Input是獨立task，不是把舊受理指令原地改名。

**唯G／I／M三個投資判斷模組**：G=市場整體曝險上限/重大防禦退場/恢復；I=個股/產業消息與政策/事件確認程度、實際持股及ETF間接暴露、需要重新評估的時間；M=個股基本面品質/成長/財務健康/估值（**不是技術動能**）。GIM形成決策後，Allocation僅將GIM決定的風險與品質意圖轉為70/30核心ETF／衛星個股可行權重；Trading/Settlement僅將權重/狀態轉為可執行股數/價格/費率/交割及no-trade理由；**不得形成第四、第五個獨立策略判斷**。近期選舉與資料中心風險須讓I有事件→曝險→投資決策的可稽核接口，不只是早晚報新聞摘要。避免原美股風險七池眾多缺數據來源與002 GIM未驗證參數的同樣問題。

**本次只交一次具體下個決策點，但必有真實可回放證據**：
A. 不重做已完成SVB 2023-03-08 SEC→3/9盤前→3/10停牌事件；沿既有原證據，在2017–2025另取>=1件不同類重大消息與>=1件對照/偽警報，保留首次可知時間/官方source、事件狀態、影響ETF/公司、持續更新/結案、對持股的增/減碼/持有*理由*。2026選舉／資料中心案例可作**事後已曝光流程測試**，不能用于歷史調參或2026 OOS alpha聲明。
B. G用最小可持續市場資料來源驗危機曝險/退出/重入，M用已發布時點基本面財報對研究小池驗品質；不要要求全部67指標或全部美股PIT才啟動可得的部分。缺資料維持UNKNOWN、不造來源。
C. 用實際事件時間點與至少5個G×I×M情境（G綠但個股I嚴重、G紅M佳、I過期/未確認、G恢復而I未解除、ETF+衛星同票重疊）做**可測試決策輸出**：GIM持倉許可與曝險→Allocation權重→Trading買賣/未成/不買，真的出一份before/after表、程式diff、測試及唯一帳戶買力/交割/富邦佣金/滑價情境驗算。不只交架構敘述。
D. 以固定可比資料做G、G+I、G+M、G+I+M對照及I×M、G×I交叉；真PIT歷史新聞或財報缺口嚴重則限小池/事件窗的**數字材料性研究**，不能假稱全期2017–2025已驗50% CAGR。比較錯過反彈、過度恐慌減碼、交易費、誤報漏報和時間優勢；不要因追求>50%偷偷上槓桿/事後擇勝者。

必交 `RESULTS/us-gim-70130-decision-checkpoint-20261108/REPORT.md`：**結論優先**，明確回答GIM決策閉環已真驗/未驗、I的獨立增量是否證實、M資訊可得性、真數字CAGR/MDD僅在因果可比時列、資料/維護現況、最小可信研究路徑與需要使用者的下一個**單一決策**。成果與代碼必commit/push，有SHA/CI證據；達證據門檻則 `DECISION_READY` + Writer停止；不達且認證阻擋則 `EVIDENCE_BLOCKED_WITH_CONCRETE_OPTIONS`，說明兩條可以選的可實施路徑，仍交所有獨立成果。不可把單一SVB研究算完成GIM。

沿原`C_AIStock_11`當前mapping一位主Writer／一位唯一帳戶整合者。原生宿主真的有可重用且配置核對完成的Agent時，最多兩名唯讀：I來源/事件、G+M最小時點材料；主Agent整合互動/回測。一切真實agent跟進與model、receipt必由宿主回報，不能因GitHub commit宣稱已原生接手；沒原生子Agent時主Writer單線跑。富邦一般網路費率25bps/side僅公開情境，USD100000不借款不放空；2016暖機、2017–2025回測、2026封存；使用者核准正式標的，**不得自動Freeze/Champion/LIVE、交易、付費或改002/003**。
