# 004 — GIM 三模組決策架構 v0.2（RESEARCH CANDIDATE；沿用原檔路徑）

日期：2026-11-08。身份：**設計假說/研究規格**；不是已回測、已正式採納、可執行交易或獲利承諾。2026封存、不自動實盤。主線以`RESEARCH_ROADMAP.md`最新版為準。

## 唯一決策架構與下游實作邊界

**正式研究決策只有 G／I／M 三個模組。Allocation 與 Trading 不是第四、第五決策層，不產生另一套獨立訊號、標的評分、交易策略或投資判斷；它們只是 GIM 結果的下游轉譯／執行。** 資金與交易的數學約束（可用現金、70/30預算、持股重疊、委託可行性、成本、交割）屬執行限制而非新的選股或擇時決策。後續若要新增交易時機規則，須回到 G/I/M 決策研究，不能暗藏在 Trading 層。

主流程：**G（整體風險/最高曝險）＋I（個股及產業資訊事件/條件）＋M（個股基本面與品質）→ GIM 決策結果（允許標的、信心、目標曝險意圖）→ Allocation（投資組合權重求解）→ Trading/Settlement（轉為可執行建議及核帳）**。三個決策模組可相互校驗，但下游不得以自己的新訊號推翻GIM。

## 定義與模組界線

| 模組 | 單一權責 | 主要輸入 | 必須輸出 | 不得越權 |
| --- | --- | --- | --- | --- |
| G — Market Risk | 全帳戶可用總曝險上限與重大風險/恢復狀態 | 可持續取得的市場趨勢、波動、廣度、信用/流動性；重大政策消息僅當風險脈絡，須市場證據確認系統性傳染 | market_state、max_risk_budget、confidence、reason_codes、reentry_gate | 不決定個股好壞、不因一則選舉標題自行全面退場 |
| I — Issuer/Industry Information | 個股、ETF底層成分、產業暴露的事件與重大訊息判斷；可比對新事件是否改變既有投資論點 | 公開官方政策/法規進度、SEC/公司IR與財報發布、公告/授信/訂單/CapEx、可靠新聞的事件線索；來源時間和事件狀態 | entity_event_ledger、impact_hypothesis、severity、confidence、affected_exposures、next_check、issuer_permission_or_cap_candidate | 不把政治預期當已實施法律，不把新聞情緒直接當EPS下降，不因新聞重要即自動成交 |
| M — Fundamental Quality | 逐股基本面品質和長線價值判斷 | 可用時點財報、獲利和FCF品質、資產負債、ROIC/競爭優勢、可驗成長與估值；創新藥/研發公司別用同一淨利框架 | fundamental_grade、quality_trend、valuation_context、reassessment_trigger、evidence_time | 不用短線價格動能代替基本面、不得把 I 新聞打分直接重複加到 M |
| Allocation（**下游計算，不是決策模組**） | 機械化將 GIM 的曝險意圖轉成核心ETF／衛星標的權重，處理現金與集中度約束 | GIM decision、預設70/30、ETF穿透/相關性、現金和集中風險 | target_weights、cash_or_short_treasury_weight、binding_constraint、portfolio_exposure_explain | 不額外選股、不另設訊號或風險評分，不突破 GIM 限制 |
| Trading／Execution／Settlement（**下游計算，不是決策模組**） | 把GIM經配置後的權重差額轉成委託建議、執行成本和交割核帳 | 上一完成session已知價格/量、Allocation目標、富邦費率與成交可行性證據 | draft_orders、execution_no_trade_reason、fills_and_NAV | 不自行產生進出/再入投資訊號；不可超出GIM決策或虛構成交 |

## 影響分層與權限先後

1. **G 是總預算上限**。市場多訊號惡化時允許70/30常態比率總曝險一起下降。B之前未過關的日/週高頻輪動不復活。
2. **I 是事件約束/有條件調整，不是直接的黑箱乘數**。高可信、重大且具體的個股事件可建議暫停加碼、降低單股上限、退出或重新評估M，不能自動把個股情緒分數套到所有ETF。對政策擬議、新聞傳言、監管真正生效、公司正式財務承認須有不同狀態。
3. **M 是基本面公司質量**。I確認重大事件後，只有財務推導有證據才能更新M，否則M保持原有資料但標註待確認的重大新事件，讓Allocation先做限額或觀察。
4. **Allocation = downstream_translate(GIM decision, 70/30 target, overlap, cash)**；它只是依三模組決策求解可行部位，不加入第四種投資判斷。不能把G×I×M當單一黑箱乘數，必須保留三模組的理由。
5. **Trading 是下游交易規劃與核帳**，按 GIM 決定的進出／重新進場意圖與 Allocation 權重差額計算股數、價格、成本與可行性；不獨立研究或生成另一套價格/動能/趨勢交易訊號。若研究價格訊號對決策的增量，必須事先明確歸入G（市場）或I/M（逐股）之研究規格，不偷加一層。

## 事件流（MVP，先確保資料完整性和可維護）

`event_id, published_at, captured_at, asof_session, source_url, source_type, issuing_authority, affected_issuers, affected_industries, etf_exposure_known, event_type, status[rumor|proposal|confirmed|implemented|retracted|expired], direction, mechanism, severity_candidate, confidence, baseline_thesis, key_assumptions, decision_effect[none|watch|pause_add|cap|reduce_candidate|exit_candidate], next_review_trigger, last_review_at, superseded_by`

- 新消息先進事件簿和曝險圖，**不直接操作**；同一事件更新版本/決策紀錄，避免每篇新聞重新記一次而無歷史延續。
- I必須回答「誰受影響／為何／是否已證實／何時會實現／既有持倉有哪些ETF間接暴露／下一次何時複核」；發布時點早於決策才可用。
- 例如選舉結果→政治風險、可能監管提案，若影響廣泛ETF/市場先通知G作候選風險脈絡；資料中心審批/電價/資本開支成本→I定位hyperscaler、資料中心營運商、電力/設備/半導體上下游，**將推測與正式政策或訂單/財報明確區分**。已知現有引用僅支持2026年11月市場反應/預期，不證明措施已生效。
- 保留 **高重要度但不確定** 事件，即使G為Green、M正常也可建議減少同題材新增曝險，最終以投資者同意的權限執行；不能因為PIT新聞史沒有完整資料而把I效用記為已回測成功。
- 缺資料分為 `MISSING|STALE|CONTRADICTED|UNCONFIRMED`；不自動升為Green或假定0風險。若I消息不全，不硬砍既有核心但暫緩新增高事件風險部位；真正確證嚴重事件不因其他缺資料而永遠無法提案。
- 定期合併相同來源、新事件新聞引用，與已核金融數據作核對。**每日一次資料取得與事件增量更新，事件驅動覆核；不要求全網所有新聞或所有歷史公司。** 事件完成/否定後維持audit trail而不無限維護舊狀態。

## 小型跨層交叉矩陣（操作是研究候選、非交易命令）

| G | I | M | GIM 決策 → 下游配置/委託結果 |
| --- | --- | --- | --- |
| Green | 無負面事件 | High | 正常核心/衛星選擇，仍看估值、集中與成交成本 |
| Green | 已確證重大負面公司事件 | High(尚未更新) | 暫停該證券加碼，先核事件對未來現金流影響；必要時個股降上限，不能因舊M好就忽略I |
| Green | 正面新聞未確認 | Weak | 不因一則好消息替代財報或立即加碼 |
| Yellow | 政策提案/資料中心供應鏈疑慮，影響同題材多檔 | High | 控制總題材重疊/衛星曝險、階段減碼候選；G及I若共用同一市場反應不可雙重扣分 |
| Red | 受影響公司基本面仍High | High | G可強制壓縮總曝險，保留企業長線品質，但須驗反彈回補、交易成本及錯失機會 |
| Green | I未知/來源過期 | High | 訊息完整度低時凍結依賴該資訊的新加碼，對已持有部位設明確複核時間；不是假設事件負面已坐實 |

## 與舊US風險表/002GIM之關係

- 2026-10-16美股風險表 `US_MARKET_RISK_VIEW_1` 有市場`overall_light=RED`，但`red_fast=UNKNOWN`與`reentry_permission=null`，不能以其當日快照直接產生004交易或聲稱2026歷史可驗；舊七池感測器是參考、**不原樣重建/掛在004的前置**。
- 002 原G/MarketSafety有7池、資料/PIT缺口，Job5 GIM 職責「G總曝險、I資訊品質、M機會資金排序」僅是可參考角色，不自動套台股公式。004 **依使用者重新定義I=個股事件資訊、M=個股基本面品質**，不與002的I/M語義混用。
- 004持續是獨立repo/策略，當前`MODEL/LATEST_MODEL.md`仍`current_model: NONE`，本候選不構成正式模型採用。

## 研究優先順序與成功門檻

P0 用最近選舉/資料中心報導作**事件事後審計**，分開「當時能知道」和「事後看到」，以真時間戳重建最早正當風險線索和何時有資格調整當期持倉建議，**不利用2026結果選擇2017–2025回測參數**。P1 建MVP G市場、I事件資訊、M基本面三個決策介面以及下游配置/委託的asof接線，固定來源可得性/維護界線。P2 2017–2025只對可驗PIT歷史新聞和財報做定量事件消融；不夠則事件前後研究標`CASE_STUDY_ONLY`，不能宣稱Alpha。P3 做四種交互對照 `G only|G+I|G+M|G+I+M`（各情境使用完全相同的下游Allocation/Trading執行算式），其下另分核心/衛星與退出/恢復、費用與OOS；與核心70/衛星30長抱比較，報CAGR、MDD和防禦錯失代價。CAGR >50%仍是研究志向而非成功保證。任何實盤須使用者批准。
