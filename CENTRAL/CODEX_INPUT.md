# 004｜C（長線人工Thesis）＋B（自主品質選股）共用帳戶實證研究

task_id: us-cb-dual-sleeve-factorial-20261108
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
executor: C_AIStock_11
writer: C_AIStock_11
publication_status: PUBLISHED_NOT_ADMITTED
native_codex_started: false
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
task_path: RESULTS/us-cb-dual-sleeve-factorial-20261108/TASK.md
report_path: RESULTS/us-cb-dual-sleeve-factorial-20261108/REPORT.md
work_class: L3
requested_main_profile: SOL_HIGH
predecessor_task_id: us-pit-sector-30slot-20261107
success_gate: CB_FACTORIAL_EVIDENCE_DELIVERED

使用者明確批准「長線C＋短線B」架構並下達「先做 study，做你想做的任何研究，最後只要結論」，隨後說「派工吧」。請原 C_AIStock_11 在同一原生 Codex thread **實際執行**歷史交叉回測（不是只寫研究計畫）；保持先前已做的24組固定名單探索與2017Q1 Top5/30 slots代理結果作對照，禁止重跑已完的來源探索。前件`us-pit-sector-30slot-20261107` STATE=RESEARCH_CHECKPOINT、writer_stopped=true，原INPUT與證據不可改；新 task 為獨立主線後續。

C長線：使用者核准的ETF/龍頭名單與長線thesis，004優化買入/加減碼/退出/再入，不能自行替換使用者名單；若只取得用戶今日清單則標歷史RETROSPECTIVE_CONDITIONAL，不當成2017年選股alpha。B機會：004自主從**當時合法且真能證明身份/資格/價格**的ETF及品質股票找跨產業機會，對其選股和日常決策給品質、流動性和風險護欄；不要求每天交易。Top5產業×30 slots和GICS/FF49只是B待測候選方法，不再作整個C+B模型的資料前置。

**至少四組公平對照**：R1=C被動＋B預算停泊、R2=C被動+B自主、R3=C擇時+B停泊、R4=C擇時+B自主；但為避免錯把B新投入股票的市場Beta當選股alpha，**加B被動同資金/近似風險基準**，拆解Beta/選股/擇時。比較 C/B 90/10、80/20、70/30 三組情境，從USD100000/2017–2025連續帳戶、2016暖機、富邦公開一般網路佣金單邊25bps（非個人實收）、滑價與歷史SEC賣出費、實際上市日/股息/分拆、現金買力與T+3/2/1交割計算。2026封存。次數、曝險/ETF重疊與共用risk governor交互，從2017–2021選少量參數，2022–2025 OOS驗證。不得宣稱不完整PIT池是真全市場alpha，合法免費資料缺口需報告為`RESTRICTED_UNIVERSE`或`PARTIAL_EVIDENCE`。

**完成門檻不是回計畫**：交`RESULTS/us-cb-dual-sleeve-factorial-20261108/REPORT.md`一頁結論（推薦架構/比例/短線是否增益、可信度、風險）、四組×三配置和額外Beta基準的實數比較、逐年CAGR/MDD/終值、換手/成本/現金拖累、樣本外實證、共用帳務重播/單一交易淨額化、來源/版本/CI測試證據及可重跑程式；如B PIT不可免費完成則先交足以驗證的ETF子池定量方案並清楚標局部，不假充全期合格。原TASK給出交互矩陣、資料准入及完成條件。

主Writer唯一整合/寫入/核帳者 C_AIStock_11；若宿主存在真正空閒、同範圍相容的Agent，最多重用兩名唯讀助手：C層時機/歷史名單，B層ETF/品質候選與PIT資料；原Writer負責共用帳務與交互分析。無原生能力就單線，文件不當作agent真正啟動證據。使用者已授權正常合法免費資料研究、程式修改、測試/commit/push與下一檢查點，禁止付費/信用卡/真人KYC代填/實際下單/解封2026/自動Champion、Freeze、LIVE、擅改002/003。本任務發布後也須原生真正受理才能記RUNNING。
