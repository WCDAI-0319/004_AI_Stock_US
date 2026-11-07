# 004 美股「長線 C＋機會 B」雙層研究架構評估

日期：2026-11-08（Asia/Taipei）
狀態：RESEARCH_DESIGN_RECOMMENDATION_NOT_BACKTEST_CERTIFIED
本文件為架構研究結論，不是正式策略、原生 Codex 已受理任務、已完成雙層回測、最優資金比例、Champion、Freeze、LIVE 或實盤交易授權。

## 結論

**建議 C（使用者控制長線名單與 thesis）＋B（品質與流動性約束下 AI 自主選股交易）＋共同投資組合風控／帳務。** 初始研究額度 C 80%／B 20%，與 90／10、70／30 做相同成本與風險條件比較；比例非事前定版。長線名單由使用者核准，004 只建議何時進出、增減碼及配置；B 對全產業保留發掘優勢機會的自由度，但只對能以時點資料驗證的市場做正式 PIT 選股回測。B 是「較快選股／更機動的機會層」，不是強迫每日交易或任何槓桿/放空。

**把先前 Top5 產業×10/8/6/4/2=30 slots 當 B 之候選策略之一，與品質＋動能、ETF 類別輪動對照，而非主架構的硬限制。** GICS 歷史資料、SEC SIC、FF49 應是可互換資料分類工具，不應成為 C 長線回測全域前置；B 必須避免把今日名單/今日 GICS 倒灌成 2017 年合法研究範圍。

## Repo 內證據

1. `RESULTS/us-curated-universe-trading-research-20261107/REPORT.md`：在今日固定觀察池的條件式2017–2025研究中，共24組／2,262日，月度動能相較高波動切換日頻/週頻較佳，固定等權重設期末較高，初始持有組回撤較淺。注意：**不是歷史動態B候選的對照研究**，無法推導「所有短期交易無效」或可正式自動採納。
2. `RESULTS/us-pit-sector-30slot-20261107/REPORT.md`：2017Q1以歷史大盤產業ETF申報持股，主 40/35/25 與替代 65/35排名各有30席，重疊僅16檔；財報可用率門檻直接改變前五產業。正式2017–2025 36季完整 PIT、交易所身份、歷史ETF分類缺 `PIT_UNIVERSE_SOURCE_GAP`，不能拿這個局部代理結果宣稱B策略選優。
3. `CENTRAL/SPEC.md`、`DATA/US_TRADING_COSTS.md`：USD100,000 連續帳戶；富邦複委託公開一般網路佣金單邊25bps僅作公開方案情境，不當作個人實收；滑價、賣出費、歷史T+3／T+2／T+1、限價未成交、拆股股息、資料缺價均須記帳；2026獨立封存。
4. 003 `MODEL/STRATEGY_160X_IMPLEMENTATION.md`與001 `MODEL/Allocation/Allocation_V0.0.1.md`／`MODEL/Sizing/Sizing_V0.0.1.md`可以借鑑「候選→分數→曝險→委託→NAV」分層，不直接複製台股票數、費率、方法或其研究倍數。

## 外部研究支持的範圍與限制

- Vanguard針對再平衡提出「定期檢視＋偏離閾值觸發」方法，指出高頻一律重新配置會增加成本；因此建議**每日檢查、滿足條件再成交**，而不是按日交易：
  https://investor.vanguard.com/investor-resources-education/portfolio-management/rebalancing-your-portfolio
  https://corporate.vanguard.com/content/dam/corp/research/pdf/the_rebalancing_edge_optimizing_target_date_fund_rebalancing_through_threshold_based_strategies.pdf
- AQR《Quality Minus Junk》支持將盈利、成長、財務安全列為可測的品質維度，不表示任何當前標的必勝，亦不證明本004已獲alpha：
  https://www.aqr.com/insights/research/working-paper/quality-minus-junk
- CFA Institute研究提醒 walk-forward、樣本選擇偏差、look-ahead、肥尾與 regime 斷裂：
  https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/backtesting-and-simulation
  https://www.quantconnect.com/docs/v2/writing-algorithms/key-concepts/research-guide
- SEC投資者教育提醒回測績效是假設性表現，不能把最好年份或最好的現今股票名單當可實際取得的歷史回報：
  https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins-47

## 具體推薦架構（第一版研究預設，非已驗最優）

| 層 | 選擇權 | 研究頻率 | 初始預算 | 執行規則 |
| --- | --- | --- | --- | --- |
| 長線C | 使用者指名／批准ETF＋龍頭股，004能提名但不得自動換核心 thesis | 月度覆核長線權重；季度重審選股；每日只監看事件、曝險/退出條件 | 80%目標預算情境 | 不因一般短期波動機械出清；成本與偏離門檻驅動買賣，進出場/再進場由004建議 |
| 機會B | AI自主在**具實際時點資料**的品質、流動性、量能與動能範圍選ETF/個股，跨產業 | 每週重選候選與分數；每日檢查進出及風險；達門檻才有交易 | 20%上限情境，不要求滿倉 | 優先不槓桿、無放空；初期最多5–10實際標的；未通過門檻停泊現金/短債 |
| 共用Risk/Allocation/Execution | 不選股，只作防護、淨額化、排序與成本 | 每日一次規則決策，風險觸發可提前 | 全帳戶USD100,000連續複利 | C/B合併曝光、同票只成交淨差額、買力/交割檢查；真實帳戶一個，內部兩份虛擬損益帳 |

提醒：80／20與5–10持倉為**研究初始假設**，最終僅依OOS後淨績效、回撤、成本與因子集中結果調整；不受其固定綁死。核心與機會池的現金不需強制放滿。短線B有自主探索能力，但在品質/波動/流動性不合格或資料UNKNOWN時應保持空席位。

**C 名單資料類型**：
- 正式前瞻日誌：`symbol_id,approved_at,approved_by_user,effective_from,reason,core_risk_band`，避免一個2026手選股回填2017而宣稱選股alpha。
- 2017–2025 回溯研究：單獨標`RETROSPECTIVE_CONDITIONAL`，只測試「若當年已在池，較佳買賣時機是什麼」；與QQQ/SPY持有策略對照，不聲稱使用者當時曾選中後來贏家。
- C可先以當時已上市的核心ETF做代理建立連續帳戶，所有代理起迄、切換成本及真品上市時點需保存。

**B PIT 選股及資料採用階梯**：
- 第一個可實證版本：**歷史上確實上市可交易、規則明確的產業/主題ETF，且剔除事後新創或清算遺漏**；優先研究相對動能/品質代理和波動控制，無須先建立全市場 GICS歷史分類。要核基準成分及ETF成立日、歷史存續，不能用今天ETF清單回填成當年所有可選ETF。
- 第二個擴充版本：當期可核上市/證券類別、SEC/PIT財報與退市事件的美國大型優質股；用盈利/FCF/成長/槓桿+價格量能，研究不依賴用戶目前持有或熱門科技股的候選。缺完整PIT母體必須標`RESTRICTED_UNIVERSE`，不能宣稱全市場最優。
- 半導體/AI/GLP-1/太空等`theme_tag`是加分/研究切面，不是B的唯一容許產業。GICS History 若免費合法且完整可取得可直接用；否則基礎第一版B不因歷史GICS授權缺口停擺。
- 原主題Top5×30slots為一個**替代B選股器**，不是直接當作所有B策略共同前置；名額是候選/不是持倉/資金權重。

**共同風險護欄與交互風險**：
- 預算內C可以有未投資部位，但B預算不得擅自侵蝕C，除非配置規則明示、正式獲核。對使用者現有全球資產/台積電工作與持股相依可另做總資產壓力測試，但不將不同專案的帳戶或資料混進004 USD主回測。
- 同一ETF/個股若在C與B均有買賣意圖，先按C/B目標量合併淨額交易，再在虛擬簿按策略歸因；互反買賣不造成兩次對外費用。跨QQQ/QQQM/SMH/NVDA/AI主題持股之穿透/相關度在資料允許下去重計總曝險。
- 風險護欄優先級：無借款/無放空/不得超買力→真實身份/價格有效→總風險/集中/同因子曝險→成本與預期優勢閾值→交易順位。若現金不足，先檢查已交割買力與退出單真正成交，不預支應收賣款。
- 初期可*研究測試*直接個股風險名目上限約每檔8%總帳戶、B每檔不超B預算25%、單一主題總曝險30–40%，但這些並非實證最優且對單一ETF須另外考慮底層集中度，不能直接用ETF名稱判斷分散程度。
- 止損與波動觸發不應等同每天反覆切換；以最小成交金額／預期風險改善超過預估交易費用的 no-trade zone 避免無意義轉倉。避免只用單一均線或短期新聞決策長線C的出售。

## 有必要且足夠的交叉分析

不要全參數網格或挑全部最佳月報。先做四個同數據、同本金、同成本、同成交引擎比較：

| | B不啟動 | B自主選股＋進出 |
| --- | --- | --- |
| C被動持有/門檻再平衡 | **R1：C被動基準** | **R2：純B的增量**（其他條件等同） |
| C由004擇時+有限進出 | **R3：C擇時增量** | **R4：全雙層+交互** |

每組再比較80/20、90/10、70/30與成本敏感度、ETF/個股候選品質門檻。R4是否真正增量，需要用差分：
`selection_effect_B = R2 − R1`
`timing_effect_C = R3 − R1`
`interaction = R4 − R3 − R2 + R1`
這是同一定義績效指標下之差分，**不是直接以CAGR相減作風險調整勝負**，必須在同帳戶、同benchmark、同價格、同費用下計算終值、風險及成本歸因。B子策略另比「歷史ETF輪動」、「品質股票」、「Top5產業10/8/6/4/2」；若資料不同不拿不公平樣本比較。

**評價次序**：2017–2025同一USD100000連續帳戶，逐年淨報酬、年化/終值、MDD、相對QQQ/SPY、換手、費用、現金拖累、歷史最差情境、核心/衛星的重疊/共同暴跌；用walk-forward/OOS而不是年年挑贏家。2026封存待策略及資料方法正式freeze才啟封，不因方案選得好就繼續看2026調參。

## 現況與研究結論邊界

- **已做**：回讀004原生GitHub的兩份研究報告、最新資料/帳務限制，交叉對照001及003，檢視外部品質/動能/PIT/再平衡實證與研究風險，完成上述雙層架構審查。
- **未做**：沒有原生Codex工具直接發起本次雙層回測，沒有C+B的歷史收益/MDD真實計算，沒有取得使用者最新正式核心名單、沒有取得免費合法完整PIT全股歷史分類/全股票池；所以不聲稱80/20最優、不宣稱B能增益。
- **不變更**：本研究只在004 Repo新增獨立設計研究文件，不更新已受理的`CENTRAL/CODEX_INPUT.md`、`CENTRAL/CODEX_JOB_STATE.md`、原TASK、`MODEL/LATEST_MODEL.md`或實盤相關狀態；保留當前Top5研究checkpoint做比較資料。

## 我建議的下一個真正研究實驗

原C_AIStock_11唯一Writer，在原生受理後先用**相同可靠ETF價格和帳務**重播上述R1–R4、80/20等三組情境，以完整逐年/CAGR/MDD/成本／交互報告驗證哪一個層級有獨立增量；B PIT股票候選資料準入後再擴大，正式策略採納需使用者另外批准。這比繼續把所有時間壓在美股完整GICS History、Top5/30 slots 及全市場分類更能直接回答使用者關心的長期複利、靈活機會與資本風險。
