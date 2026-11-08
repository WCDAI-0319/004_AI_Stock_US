# us-cb-dual-sleeve-factorial-20261108

task_id: us-cb-dual-sleeve-factorial-20261108
status: RESEARCH_CHECKPOINT
publication_status: NATIVE_ACCEPTED
repo: WCDAI-0319/004_AI_Stock_US
branch: main
executor: C_AIStock_11
writer: C_AIStock_11
writer_stopped: true
native_codex_started: true
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
work_class: L3
requested_main_profile: SOL_HIGH
predecessor_task_id: us-pit-sector-30slot-20261107
predecessor_status: RESEARCH_CHECKPOINT
predecessor_writer_stopped: true
report_path: RESULTS/us-cb-dual-sleeve-factorial-20261108/REPORT.md
success_gate: CB_FACTORIAL_EVIDENCE_DELIVERED
completion_sha: null
accepted_input_blob_sha: a296882254582bc2e2e3009aac86771c792f70ca
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1b878-0638-7760-83ba-572cef7b73f3
native_turn_started_at: 2026-11-08T00:03:56Z
checkpoint_at: 2026-11-08T02:53:27Z
report_blob_sha: 32d0ddbcee44b32820b47a262896141c7bae156e
research_evidence_grade: PARTIAL_EVIDENCE
research_budget: NT$0 (existing legal free datasets; no payments)

## 使用者本輪命令與研究主線

使用者明確要求「先到這個架構去做 study，然後做你想做的任何研究。回頭告訴我具體應該怎樣設計，只想聽結論」，隨後明確授權「派工吧」。已完成只讀跨001／003／004研究架構審查，見 [研究分析](../us-dual-sleeve-cb-architecture-study-20261108/REPORT.md)。現在**執行真正的2017–2025 C+B雙層研究**，不重複只交架構圖或方法。最後主報告最前面只給明確設計結論、是否採B、長短線資金比例和剩餘科學不確定性；所有數字以可核實驗證結果支持。

**長線 C：使用者決定/核准核心 ETF、個股、長線 thesis，004 可給進出/加減碼/再進場與配置建議但不得擅自更換名單。** 
**機會 B：004 在品質、流動性、歷史合法可用資料與曝險風控下自主跨產業找 ETF/個股機會；可每日檢視，但不強迫每日成交。**
**Shared Governor/Execution/Settlement：同一USD100000連續帳戶負責曝險、現金、交割、淨額成交、分層績效歸因；不存在兩個互相獨立的可超支帳戶。**
Top5類股×10/8/6/4/2=30slots、GICS/FF49只列為B的**替代選股候選與分類工具**，不作C/B整體開研的硬前置。舊 `us-pit-sector-30slot-20261107` RESEARCH_CHECKPOINT、其 `PIT_UNIVERSE_SOURCE_GAP` 和2017Q1代理試算保留原狀不竄改，原Writer已停止。原C_AIStock_11同一原生thread受理新ID後才可寫NATIVE_ACCEPTED/RUNNING。

## 真正需要做的四個交叉研究組

在同一段真實可比歷史行情、同一USD100000帳戶、同一逐年成本與風險限制下，至少完成：

| 編號 | C | B | 目的 |
|---|---|---|---|
| R1 | 使用者核准ETF核心被動/偏離閾值再平衡 | B額度停泊現金/合法當時可上市短債ETF | 被動基準 |
| R2 | 同R1 | B自主有限資料選股及買賣 | 測B額外價值 |
| R3 | C依先前004買入/退出/再進場的低頻機制 | 同R1 | 測C擇時增量 |
| R4 | 同R3 | 同R2 | 測C/B交互/衝突/淨額交易 |

至少以90/10、80/20、70/30三種C/B名目策略預算進行；每組保留獨立虛擬PnL但實際一個資產負債／交割簿。共同風險控制合併ETF與股票的相關/穿透曝險（若原始成分不可得，至少公告期內持股＋代理相關性，缺項不可宣稱已驗穿透）；同票互反意圖淨額交易、策略績效歸因、買力和證券保管不能雙算。B不得擅自借用C預算、槓桿或放空。B無符合信號時可空倉/停泊，**不要求一定30檔持股**。

先**限制研究規模且做出真實回測**：C選當時合法存在的廣泛ETF基準QQQ、SPY，使用者已討論QQQM/SMH/SGOV和LLY/ETN/VRT等只作`TODAY_CURATED_RETROSPECTIVE`敏感度名單，不要將2026選股成功冒稱2017已知；QQQM上市前只能明標QQQ代理且須支付切換成本。B第一個能實測的版本先在**歷史上市可證、非事後選出的有限ETF/發行商類別可驗池**中實施品質代理＋動能/風險篩選；進一步在真PIT歷史身分/基本面可驗的較大股票池擴充。B ETF候選若實際基金已清算但未收錄，須明確標survivorship risk、不可用今年現成ETF名單宣稱歷史PIT輪動alpha；此時只當受限池研究，不能冒稱B全市場優勝。B TOP5/30可先僅作小樣本對照，不可阻塞R1–R4已驗的B第一階段。

## 資料、交易、核帳之硬限制

- 採用004既有Stooq合法個人研究ZIP及2016暖機、2017–2025行情、先前已真實執行24組固定名單回測成果作**校準與回歸**；盡量重用原程式、資料及回執，不重複下載數百MB或重跑已通過單獨測試。2026絕不納入選參（即使今日已可看到2026資料）。
- 2017–2025每日NAV、可用現金、未交割應收付、實際持倉、股票/ETF上市/退市與公司行動、原價/調整價口徑；正確交易日訊號僅用前一完成session、下一session可成交價格，停牌缺價與限價未成保留真義，不把缺市值硬補0。T+3/T+2/T+1依各期SEC生效與交易日歷；禁止未成交賣款預支。
- 富邦美股複委託已確認，公開一般網路單佣金25bps/side作**PUBLIC_FUBON_SCENARIO**；合理滑價敏感度含0/10/25bps each side，且分項核SEC 31費/TAF(若有)/ADR費和股利扣稅。個人議價、歷史全期富邦實收與盤中流動性未知不可稱REALIZED_NET_RETURN；代理模型需明示。
- 至少同時列已回測完整年度2017–2025與連續CAGR/倍數、逐年收益、MDD、平均及最大曝險、現金拖累、交易票數、成本、成本惡化區間、年度落後QQQ/SPY、年度Beta/相關性或可核替代曝險。使用同一公平帳務與交易日表列。歸因至少R2-R1、R3-R1、R4-R3-R2+R1在**相同終值或年報酬（同一尺度）**下比較，另列MDD/風險不可直接相減歸結真因果。
- 優先OOS/walk-forward：先用2017–2021做有限機制/參數選擇，2022–2025固定規則後檢驗；同期間使用無前視PIT信號，做相鄰參數、與初始市場/產業狀態及交互影響的敏感度。若資料不支持某組同池比較，必須分層，不硬以不同資料覆蓋的最佳結果混比。
- 不因單日新聞或單一均線設短線高頻。2026留封存，正式Champion/FREEZE/LIVE必須獨立使用者批准。

## 可複用資料與任務

1. `RESULTS/us-dual-sleeve-cb-architecture-study-20261108/REPORT.md` — 本輪架構評估及研究假說。
2. `RESULTS/us-curated-universe-trading-research-20261107/REPORT.md` — 24組固定今日名單的歷史買賣診斷及`tools.evaluate_watchlist_timing`重播。不是B PIT選股的已驗結果。
3. `RESULTS/us-pit-sector-30slot-20261107/REPORT.md` — 7份SEC財報/4日期身分試驗、2017Q1粗類Top5×30代理結果，完整36季仍不足。
4. `CENTRAL/SPEC.md`、`RESEARCH_ROADMAP.md`、`DATA/US_TRADING_COSTS.md`、`DATA/PROJECT_DATA_TRUST_POLICY.md`：USD100000、富邦成本、交易/權益、PIT分級、2017–2025/2026規則。

## 報告門檻：不要只回「準備完成」

必交 `RESULTS/us-cb-dual-sleeve-factorial-20261108/REPORT.md`，包含一頁式**結論優先**（建議雙層與否、C/B比例、是否採用B、核心交易節奏、主要風險護欄、信心/資料等級），同頁附R1–R4×3預算的**實際數字交叉表**、2017–2025逐年數據、OOS分段、成本/滑價敏感度、交互归因與資料限制；有可重跑程式/參數/原件SHA、測試回執、真commit/PUSH以及關鍵未覆蓋項。允許逐步從能核准的ETF子池交第一個局部定量結果，再擴充成熟股；僅有局部數據不能標`CB_FACTORIAL_EVIDENCE_DELIVERED`全設計達標。若完整B PIT選股必需商用身份資料而零成本確實不可取得，提出一個可重現、資料限制標清的縮減B方案及科學上不能宣稱的結論，保留`PARTIAL_EVIDENCE`而非假充完工。

## 分工與自主授權

主Coordinator/唯一004 Repo Writer: 原`C_AIStock_11`，正式整合與帳務計算。**若宿主真有已核可信的空閒/可重用Agent**：允許2名不共享寫入的唯讀助手，其一C層核心名單/交易機制與時間身分，另一B層PIT選股/ETF資料/退出頻率；由主Writer執行風控共用帳務、回收兩份證據、作R1–R4交互矩陣。先驗模型profile/mapping/scope、權限與原生回執才實際followup；無Agent時主Writer單線，不因子Agent無法分派而停止。禁止在006/002/003寫入、不洩漏券商資料／受限原始行情、不自動模型升級、付款/信用卡/開戶KYC/實盤交易/解封2026/Champion與LIVE；一切普通合法免費研究改程式、測試、Push已授權，不再逐步要求GO。

只有原生工具回執才可將`status`升RUNNING或COMPLETE；本文件/INPUT/STATE在GitHub發布本身不是執行。原本`us-pit-sector-30slot-20261107`保留原研究結果與停工checkpoint；新任務只沿同Codex thread啟動，不改其歷史內容。

## 必要的公平對照修正

R1/R3的B額度「現金/短債」只是無B交易的風險預算基準，**不能僅以R2-R1增量宣稱B選股alpha**，因為R2可能只是由0%曝險變為有股票曝險。額外用**同B預算、同起止日且盡量相近風險曝險**的被動ETF（例如SPY/QQQ按歷史可交易起點）與B簡單定期再平衡作投資替代對照；把「B投入風險資產的beta效果」、「B擇股」、「B買賣時機」分項量化。不能拿完全不同風險預算的兩版CAGR直接排名或歸因。C名單預設QQQ/SPY只是研究可行先行基準，使用者後續實際批准的長線C清單需另做回測，並且不能稱今日名單2017就被選中。

已完成受限 ETF 研究檢查點，詳見 [報告](REPORT.md)。B 個股 PIT 選股及每日決策仍未驗收。
