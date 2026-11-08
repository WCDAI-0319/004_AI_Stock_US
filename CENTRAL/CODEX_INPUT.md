# 004 GIM｜退場過晚 × 再入過慢 × 複利損失｜交易時序交互研究

task_id: us-gim-exit-reentry-timing-20261108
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
task_path: RESULTS/us-gim-exit-reentry-timing-20261108/TASK.md
report_path: RESULTS/us-gim-exit-reentry-timing-20261108/REPORT.md
predecessor_task_id: us-fubon-buyingpower-gim-replay-20261108
predecessor_status: DECISION_READY
predecessor_writer_stopped: true

使用者 2026-11-08 明確要求004下一輪派工：研究G可能「下跌發生後退出太慢、漲勢重新開始後進得太慢」，令避跌與反彈損失抵銷，無法提高整體複利。**此為需檢驗的時序假說，不是預先接受G應提前退出或提前買回的結論**。G須在當時可得資料下決定曝險/撤退/回復，不得用後見峰底/跌幅切出當時理應交易的點。保持只有 G（整體市場總曝險）、I（發行人/產業事件限制）、M（基本面品質）作投資判斷；Allocation和Trading只實現GIM，不能偷偷增加獨立技術擇時。

**先承接前案不可重做的完成證據**：
- `us-fubon-buyingpower-gim-replay-20261108` 真實 `DECISION_READY`、C11 Writer停止；43舊帳戶稽核、81券商情境、A九帳位元相同、64測試及CI SUCCESS，保留所有歷史負結果與未證證據。富邦在途買力改善成交限制，但並未改善G防禦的CAGR。
- 2017–2025，USD100000連續現金帳、不借款不放空；2016暖機；常態核心ETF70%/成長衛星30%；富邦一般網路單25bps/side佣金情境、SEC及10bps滑價主敏感度；2026完全封存；所有資料PIT、來源/權息/券商買力不確定須標示。之前小池 M CAGR17.43%，M+G半倉13.76%，M+G全退五日約11.35%，均為受限代理研究，非正式alpha。
- 原 G 多訊號（趨勢×波動×廣度×信用）、半倉/全退與兩日/五日恢復研究的輸出精確復用。原 2020/2025 防禦期即使恢復日能回到大部分預定曝險，仍落後長抱；新研究聚焦**在G何日轉警戒/Red以及何日確認回復的決策延遲**，而非再調現金入帳或買力細節。

**研究到下一個真正可決策的科學 checkpoint**：
1. **先對既有G決策做時間歸因，不能先調閾值。** 使用已保存 2017–2025 day-level 報表/訂單、當時已知指標、實際 G 狀態與持股NAV，對至少所有主要防禦窗口及明顯假警報列：當時第一個可得警訊、第一次Yellow/降曝險、第一次Red/全退、行情事後峰/谷（僅供事後衡量）、當時第一個可得修復訊號、真正恢復買入交易日。量化下跌開始到實際減曝險的時間、被減倉前已承受的跌幅、第一次反彈至買回的延遲、錯過漲幅、回補滑價/費用、未入場和反覆交易。把訊號「預測不到」與「有訊號但等待確認」分開；按事後視窗歸因不等於可交易訊號。
2. **在一頁預先登錄最多少量有經濟理由的G研究候選**：包括 (a) 早期減曝險前兆（趨勢轉弱＋波動/廣度/信用等必要交互，而不是單一大跌後確認），(b) 分階段避險與快速恢復、(c) 尚未完全確認止跌但符合多訊號的階梯再入。要明示因果資料到達時間（FRED等總經/vintage不明必標研究代理）、不依賴2026收益或事後峰底，增加誤殺/快速來回成本。候選可以保留舊G不變作主對照；如果預警不具預測力就交否定結果，不得因已知2020結果設特殊年份規則。不可讓系統只在「大跌已確定結束」後才賣。
3. **同池、同帳戶、同券商條款的交叉矩陣**：固定M選股/季度投資意圖、I issuer限制與70/30預算；比較「舊退出 vs 提前退出」×「舊重入 vs 更早/分段重入」，另保留完全不G的買入持有對照。與原嚴格A買力和新B在途買力配對；若買力差異已證極小，以B主要、A必要敏感度，不重跑與本問題無關的81帳戶。給退出、重入、退出×重入的配對增量及log-wealth交互，並將G恢復的新增資金以當時已核M投資意圖投入，而非在Trading重新選股；需新增M選股規則則另列獨立假說，不在此任務暗改。可按資料支持增加G狀態下品質衛星與核心ETF共同曝險對照，避免半倉只是減Beta造成的機械性MDD下降。
4. **負例與穩健性**：相同免費合法來源2017–2025全期連續帳戶，不重設熊市單次窗口；至少對2020/2022及其它G事件/假警報、2017–2021與2022–2025分段、2016暖機/可交易池、滑價0/10/25bps、相鄰值及G前置指標各做足以支撐決策的敏感度與消融；過去已看見歷史價格，後綴只稱時間切分診斷，不能冒稱新OOS。報CAGR、MDD、最長修復期、下跌避損、反彈捕捉率、G狀態曝光分布、總股倉/資金利用率、現金拖累、成交/費用/限價未成/交割、逐年和期末USD；比較不是只追MDD。G若太快但多次假警報或年化淨複利差，維持前案負結果。
5. **先定診斷再有限研究，不無限小步調參**：沿固定G/I/M、固定資料與模型訓練/評估規格，採單機制/必要交互研究與walk-forward/negative controls；如無可信PIT市場訊號，明確區分可在代理研究中驗證和正式不能認證的結論。不得用當期券商買力條款回填2017為歷史認證。只有實際經配對+成本+因果性支持的候選才提出下一輪衛星/M或架構改動。
6. **結案**：在 `RESULTS/us-gim-exit-reentry-timing-20261108/REPORT.md` 先給「出口晚/入口晚各造成多少損益、是否有能改善淨複利的事前訊號、G是否應調整」的具體數字與否定案例，留事前候選/逐事件時序、帳本與來源hash、實作/測試/CI與成本敏感度；狀態到 `EXIT_REENTRY_TIMING_DECISION_READY` 或證據充分但無改善的 `DECISION_READY_NEGATIVE`，需要外部來源則留下量化blocked scope和唯一下一步；不要以中途checkpoint不必要停止研究。研究版本 ≠ Champion/FREEZE/LIVE。

**原生受理與分工**：保持原 C_AIStock_11 唯一Writer/共同USD帳本計算者；發布前案已真正 writer_stopped。只在原 thread 使用者 `do job` 後核INPUT blob、STATE及本TASK，先持真native receipt更新RUNNING，再開始。先做單線、重用已驗輸入；若可證實宿主有相容並行唯讀 helpers，最多兩包（G事件PIT時間證據、成交/收益窗口歸因），都不寫主帳本，C11統整；未驗證host不盲spawn。L3 SOL_HIGH是request非observed，L4/L5需理由、L6封印且需另授權。

限制：只改004；002/003唯讀，不改早晚報或風控排程；零付費、零實單、不連私人券商、不申請新權限、不放空或借款、不解封2026、不自動採納Champion/Freeze/Live；不更改已完成受理工單/原結果；研究至下一個有數字證據決策點。
