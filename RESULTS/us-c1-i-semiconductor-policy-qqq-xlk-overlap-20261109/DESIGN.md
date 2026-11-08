# 004 C1 事前登錄｜I 半導體出口事件 × QQQ/XLK 共同曝險

task_id: us-c1-i-semiconductor-policy-qqq-xlk-overlap-20261109
status: PREREGISTERED_BEFORE_NEW_BACKTEST
roadmap: v3.0 C1
scope: 2017–2025_CONTINUOUS_ACCOUNT
warmup: 2016
2026: SEALED
hypothesis_identity: I_INFORMATION_ONLY_NOT_TRADING_SIGNAL
data_tier: EXPLORATORY_PROXY_MAXIMUM
event_policies: FIXED_NO_OUTCOME_SELECTION

## 研究假說與取捨
H1：首次可得、具法律約束或發行人披露之「AI高階晶片出口限制」負面I事件，應對QQQ＋XLK的共同半導體曝險施加**預先固定的產業曝險上限**。在市場總股票曝險維持100%、核心/衛星預算維持70/30情況下，將XLK曝險於活躍事件期間分配至XLI及XLU，可能減少與QQQ高度相關的尾部損失並改善扣費複利，而非靠減少總曝險/短線輪動。

H0：I事件的價格影響已反映，額外轉換費用、事件後反彈和因子曝險替換使其不優於70/30無I長抱；即使表面改善，也可能只是無條件低配半導體或市場狀態。I判斷本身僅涉及消息確認和影響對象，不根據事件後報酬改變事件權重/期限；G市場總曝險保持固定，M品質模型不啟動。

## 在行情/回測前固定之事件母體與事件時鐘
僅以下「可核官方來源」固定候選事件，不依事後漲跌選例。政策或公司文書為**可公開時間下界**：若僅知公開日期而不知時間，當日不得下單，首個合法成交是**下一個完整美股交易日開盤**。發布後仍須驗最早來源時間、交易日和事件狀態；若無法核，該事件 UNKNOWN 不得憑標題發動交易，但必須納入 coverage/缺口統計並評估對策略材料性。

| 預先固定事件 | 官方首次可核日期或時點 ET | 保守首次可交易日 | 研究類別與來源 |
| --- | --- | --- | --- |
| NVIDIA A100/H100 限制 8-K | 2022-08-31 17:00:22 SEC accepted | 2022-09-01 | 確認的發行人產品限制；https://www.sec.gov/Archives/edgar/data/1045810/000104581022000146/0001045810-22-000146-index.htm |
| BIS 高階計算出口限制 | 2022-10-07 日期已證，分鐘未知 | 2022-10-10（需交易日核對） | 官方政策限制；https://www.bis.gov/press-release/commerce-implements-new-export-controls-advanced-computing-semiconductor-manufacturing-items-peoples |
| BIS 更新高階計算限制 | 2023-10-17 日期已證，分鐘未知 | 2023-10-18 | 官方政策限制；https://www.bis.gov/press-release/commerce-strengthens-restrictions-advanced-computing-semiconductors-semiconductor-manufacturing-equipment |
| BIS 既有法規澄清 | 2024-04-04 日期已證，分鐘未知 | 2024-04-05 | 政策澄清，預設MONITOR/NO_AUTO_TRADE，除非原文直接證明新限制；https://www.bis.gov/press-release/commerce-releases-clarifications-export-control-rules-restrict-prcs-access-advanced-computing |
| AI Diffusion 公開檢閱 | 2025-01-10 日期已證，時間UNKNOWN | 2025-01-13 | 官方約束框架事件；https://www.govinfo.gov/content/pkg/FR-2025-01-15/pdf/2025-00637.pdf；原004短窗來源 |
| NVIDIA H20 出口許可限制 | 2025-04-15 8-K（4/9通知公司非公開日；精確SEC受理時分待核） | 2025-04-16（保守，不用4/9） | 發行人正式披露；https://www.sec.gov/Archives/edgar/data/1045810/000104581025000082/nvda-20250409.htm |
| AI Diffusion 不執行公告 | 2025-05-13 日期已證，分鐘UNKNOWN | 2025-05-14 | 僅關閉該Diffusion事件；H20等獨立限制**不得**因之自動解除；https://www.bis.gov/press-release/department-commerce-announces-rescission-biden-era-artificial-intelligence-diffusion-rule-strengthens |

先讀 `RESULTS/us-gim-cross-sector-blind-audit-20261108/{SAMPLING.md,EVIDENCE.json,REPORT.md}` 與 `us-gim-70130-decision-checkpoint-20261108/REPORT.md`。原已證 NVDA／CEG 短窗不重跑；CEG PJM/Calpine與一般NVDA財報設固定「無明確本產業負面限制→不交易」事件分類對照，不能拿作獲利性挑選窗口。原事件後續版本只用當時已公開版本，不看2026解釋文件。

## 固定兩種I減曝險機制及公平對照（僅兩種新機制）
基準70% QQQ、10% XLK、10% XLI、10% XLU，每季原設定再平衡（同所有帳戶）；假設總股票100%。`I` 在已確認**新負面出口/許可限制**事件的首個合法交易日觸發一個**固定20個交易日**的研究限制窗；相同政策重複申報不重啟倒數，不同正式新限制可另計一次；重疊窗口合併，沒有二次加碼/同日多次成交。20日為統一研究期限，**不等於法規已解除**；結案需明說事件持續風險。對已證新資訊使事件正式撤回，僅結束該ID限制；未撤回其他仍有效的事件。

- A 無 I：70/30 原樣，無事件交易。
- B I輕度：負面事件期間，`XLK 10%→5%`，釋出5%平均分至 XLI/XLU（12.5%／12.5%）；QQQ固定70%。這是I對聯合產業曝險的5pp下降約束。
- C I強度：`XLK 10%→0%`，釋出10%平均分至 XLI/XLU（15%／15%）；QQQ固定70%。是同一事件時鐘與策略不同強度，不另設新觸發器。
- U 常態低配：無I交易時鐘、整段固定QQQ70%、XLK5%、XLI12.5%、XLU12.5%，只按基準季調。用來分辨B的獲利是否只是事後低配半導體。
- P 日期placebo：使用相同B的5pp交易和相同20交易日持有窗，把每個合格負面事件的**首個合法可交易日往前平移63個已完成交易日**作先驗對照；如和已證另一正式限制窗口碰撞則標 `PLACEBO_OVERLAP_UNKNOWN` 並跳過、不換個漂亮日期。全部先用日期日曆計算，不以報酬挑時段。非事件同政策公告不當獲利觸發；另外呈現QQQ/SPY長抱公平基準。
- 所有帳戶使用同一ETF原始資料代理及同一交易/費率/日曆，B與C同事件時點、同總曝險，不因QQQ／XLK重疊推算單一NVDA真權重。**QQQ+XLK名義配置80%只是產業代理上界，不是NVDA真持股權重**。必須另核每個事件前可公開的QQQ/XLK持股快照與NVDA/受限發行人穿透權重；若無，標 `LOOKTHROUGH_UNKNOWN` 並不得宣稱有已證真issuer減曝險alpha。若事件範圍與基金底層成分不匹配，同樣保留為探索而非確證I風險管理。

## 固定比較與保留／淘汰
主帳本2016暖機、2017–2025完整連續同一USD100,000，富邦公開佣金25bps/side＋Section31交易日適用規則，主滑價10bps/side，預訂0/25bps敏感度，T+3/T+2/T+1買力。前一完整交易日以前公佈的消息才能決策；絕不能用當日未公開的公告下同日開盤單。每年NAV、年報酬、全期CAGR、MDD、費用、票數、年換手、平均現金/曝險、事件起迄與恢復後反彈錯失，後段2022–2025事件子期間及逐事件增量；尤其不可用2017–2021無事件的相同績效冒稱9年獨立檢驗。核心與衛星始終70/30，G不減總曝險，M無選股；Allocation/Trading只依I上限算權重／成交。維持相同股票曝險、但產業風險因子不同，必須揭露Beta/相關與變動是否僅常態低配產業。

`KEEP_C1_I_ETF_OVERLAP_CONDITIONAL`：B或C扣費後對A在至少兩個不重疊的事件年度組有正向可重現增量、也優於無條件低配U與日期placebo P的同持倉變化，MDD未明顯惡化且至少一段事件前QQQ/XLK穿透證據證明該限制確實降低受限產業或公司曝險。即使過關也只能留作 `EXPLORATORY_PROXY` 待C2驗證、不能正式採納。
`REJECT_C1_I_ETF_OVERLAP`：公平對照未改善淨複利/風險或僅反映低配與交易成本；事件分類混亂/時鐘無關事件也交易；負結果同樣有效。
`C1_I_EVENT_CLOCK_OR_LOOKTHROUGH_LIMITED`：缺足夠時點/成分、可回放證據不足以識別效果；必須交全部可合法完成的長期連續帳戶或有界年度配對與量化缺口材料性，以及不能宣稱alpha的具體理由。不能靠下一張只補一個ETF持股表過關。

禁止調事件樣本、I窗口天數、ETF代號、閾值、費率或時鐘以事後挑贏家；已見樣本不稱盲 OOS。C11唯一Repo Writer/帳本計算者；完成後整體004保留 `ACTIVE_C1_COORDINATOR_CONTROLLED`。
