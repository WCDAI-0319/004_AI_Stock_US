# 004 GIM｜衛星品質Alpha × 市場防禦/再進場｜同帳戶配對研究

task_id: us-gim-satellite-defense-matched-20261108
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
task_type: research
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
task_path: RESULTS/us-gim-satellite-defense-matched-20261108/TASK.md
report_path: RESULTS/us-gim-satellite-defense-matched-20261108/REPORT.md
predecessor_task_id: us-gim-cross-sector-blind-audit-20261108
predecessor_status: DECISION_READY
predecessor_writer_stopped: true

使用者 2026-11-08 指示 003／004 各透過 GitHub 派工、本人再至原 Codex「do job」。本篇只發布 004 新工單，不視為原生受理／執行。優先重用原 C_AIStock_11，同一 Repo 唯一帳本與 Writer。已完成前輪可復用原 REPORT/TEST/SOURCES，不重做已完的 NVDA/CEG 四事件、LLY/XLV、SVB 事件或已淘汰 SPY 126D+VIX25 小幅調參。

**研究方向（依最新版 SPEC／RESEARCH_ROADMAP v2.2）：** 只有 G (市場總曝險/撤退/恢復)、I (事件與產業/發行人PIT風險限制)、M (基本面品質/成長/FCF/估值) 產生投資判斷；Allocation/Trading只是共同數學配置、成交/交割核算，不能自生動能進出規則。正常預算70%核心 ETF＋30%成長衛星；防禦期可降低總曝險；USD100000初始已交割、不入出金、不借款不放空；2016暖機、2017–2025連續研究、2026完整封存。富邦美股複委託公開牌告25bps/side為明示佣金情境，不是已證個人真費率；滑價/SEC費/股息權益分列。CAGR嚴格>50%是雄心研究目標，不能當達成門檻而改選偏誤樣本。

**前輪實證界線**：I 的事件→持股風險控制流程在受限小池已驗，但跨事件獲利增量 NOT_ESTABLISHED；QQQ/SPY連續長抱代理2017–2025約20.76%/14.88% CAGR，非50%；四事件各自重啟的短窗不能湊長期績效。M 僅局部 PIT/FCF與估值，尚非經證明的可長期複利衛星排序；先追問核心ETF以外的30%能否創造扣費、控制Beta與曝險之增量，並同時衡量G防禦退出/重入的複利代價。勿只不斷追新聞訊號或微調已否決的舊 G。

**研究到下一個可審核決策點**：
1. **事前凍結驗證設計**：先在沒有收益結果的條件下，定小而有可得PIT資格的衛星候選形成與更新規則，列當時可投資證券身份、失敗/退市/替換、SEC財報可得時點、對應同產業ETF或同Beta對照；不能拿2026持倉、今天的大贏家作2017起的historical alpha 證明。已見歷史資料的模型選擇曝光如實揭露，時間後綴不是完全未見的新OOS。
2. **M主試驗**：用最小免費合法 SEC/XBRL/價格資料，測有因果性的品質/成長/FCF/估值，與同池被動等曝險、QQQ/SPY／70:30無防禦長抱比較；先量化選股增量 vs Beta、產業集中度、交易成本和被淘汰候選。證據不支援就保留否定，不憑空換全市場Top5×30研究前置。
3. **G主試驗（非舊參數微調）**：預先定義可得的趨勢×波動×廣度×信用/流動性之最小可測多訊號風險狀態；對同一資產池、同成本比較常態持有、減碼、必要退出與多種有因果性的再進場。完整計算避開的回撤、錯過的反彈、假警報、恢復延遲和換手；缺指標做證據分級，不為補齊所有歷史資料卡死可測組合。G只能調全帳曝險，I不得因單一公司新聞直接把全市場升RED。
4. **配對交互而不是各自算佳績**：在**同一連續 USD 帳戶與同一價格/交易日/成本/結算**下比較 no-G/no-I/M基準、G+M、G+I+M，以及能分離I限制的 matched G+M vs G+I+M；70/30核心衛星對照、G防禦×衛星品質、退出×重入、成本×未成的交互與消融。I先保留發行人/ETF穿透風險限額，不把先前短窗單次正增量提升為選股alpha；ETF快照過期/未知不能當0。
5. **穩健性與交付**：2017–2025逐年與全期、CAGR/MDD/恢復期/最大持股曝險、現金/應收應付、交易票數/佣金/滑價/股利/權益及可執行性；先以已暴露的2017–2021/2022–2025分段和固定walk-forward做可重播測試，不拿2026調參。受限代理池可報PARTIAL_EVIDENCE但不宣稱正式或完全樣本外的 >50%。交 `RESULTS/us-gim-satellite-defense-matched-20261108/REPORT.md`、可重現程式/測試、明示來源manifest、原本基準精確復用/負例、對照矩陣與下一個具體科學決策。若關鍵PIT資料阻擋正式 alpha 推論，量化受影響的結論、交替代路線，不把其它有證據研究叫停。

**宿主分工**：原C11是唯一 Writer / shared USD ledger 計算者。可在當前宿主有真的工具及相容Agent時拆兩個唯讀包：①PIT衛星M資料/同Beta對照資格；②G風險指標/再入時點資料；C11預先定配對設計與帳本統整，依 repo reuse-first、來源及同scope政策。沒有能力就單線；GitHub packet不得冒充已spawn。明確 work_class L3，requested 與 observed 分開，L4/L5/L6不自動升級。GitHub commit、CI或一般checkpoint都不是完成新研究的證據。

禁實單/付款/服務權限修改/數據買入、003/002 Repo修改、自動Champ/Freeze/LIVE或2026解封；如果超出已核 GIM設計需新投資決策，只報可驗方案與風險，不逕自改核心。