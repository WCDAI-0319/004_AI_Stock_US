# 004 階段 0：研究基線與可行性 checkpoint

task_id: us-strategy-kickoff-20261105
日期：2026-11-05；輸入 blob `36e7bfac56112261afbef161aef8bb73856e4ccb`。本報告是研究設計與來源可用性調查，**沒有回測、沒有執行交易、沒有 2026 行情分析**。2017–2025 可得行情與 PIT 公司資料尚未驗收，所列參數是首批研究建議，並非使用者已選或經績效驗證的策略。

## 結論與最小路徑

保留兩個獨立候選家族：A 將既有動能／慢速／退出與資金規劃機制適配美股；B 以長期核心加主題衛星為起點，再獨立測試波動時衛星短週期。兩者共用因果資料、同一成交／現金引擎及成本、同期間 QQQ 和 SPY 對照。先建立有實際上市時間與來源身分的窄 universe 基線；若無全市場 PIT／退市資料，結果只能描述該 universe，不能稱全市場最優。

美股 2017–2025 的標準交割制度分三段：2017-09-05 前 T+3、該日起 T+2、2024-05-28 起 T+1；另須核實個別券商複委託買力。原 `SPEC` 寫 T+1 容易誤用整段歷史，已按 [SEC 2017 規則](https://www.sec.gov/newsroom/press-releases/2017-68-0)及 [SEC 2024 FAQ](https://www.sec.gov/exams/educationhelpguidesfaqs/t1-faq)修正。

## 策略及介面差異

對照來源為唯讀 003 commit `d0b340ba0e6d505ac77706b27320b7a3839781c6` 的 `MODEL/STRATEGY_160X_IMPLEMENTATION.md`、`CODE/portable160/STRATEGY.txt` 與 README。003 為台股規則及研究假設；下表是 004 研究建議，並非複製原帳戶或採用其績效。

| 機制 | 003 參考 | 004 建議與需替換部分 | 對其他環節的影響 |
|---|---|---|---|
| 時點／狀態 | 前一完成交易日訊號、每日盤前決策、接續狀態 | 保留因果與不可變前綴；美東交易／交割日曆分離 | 時區、提前收盤及假日決定訊號與買力 |
| 池與動能 | 流動性過濾、短中期動能、最多六個核心目標 | 美股當時可交易 universe、美元成交額與新上市暖機；流動性門檻研究另定 | 退市、改代碼及不同上市日影響排名，不能用今日贏家池 |
| 基本面 | 台灣月營收的成長及加速度作係數 | 不聲稱美股有相同月營收；先比較無基本面版本與季營收 PIT 假說 | 公告落後、修訂及外國發行人披露差異會影響選股、換手和可比樣本 |
| 市場／權重 | 市場參考、權重漂移與慢速動能混合 | A 以 QQQ 作候選市場參考；B 的 QQQ 核心與衛星權重獨立研究 | 影子淨值與實際帳戶分開；風控與慢速切換需計算交易成本 |
| 退出／恢復 | 個股相對市場與均線退出、分段恢復，釋出預算再分配 | A 保留為候選機制；B 另測高波動縮短衛星持有／降低曝險 | 不等於已成交；反覆切換和反彈落後可能抵消收益 |
| 下單與費用 | 台股限價、分票、特定股價跳動與每邊費率 | 只保留事前固定與資金預留概念；美股 tick、成交、佣金和滑價重定 | 下單門檻及可成交性直接影響空倉、換手與核心／衛星資金競爭 |
| 股利／公司行動 | 原始成交價及經濟權益分帳；台股研究有固定權益政策 | 美股拆股、除息／付款、併購與退市逐件編目；稅額情境另列 | 調整價不能再次作真實股數或重複加入股息；無日期／金額保持 UNKNOWN |
| 停泊 | 市場參考與條件性停泊分開 | B 的短債部位單獨測試；A 不預設固定停泊 | 短債 ETF 仍有交易、配息、結算與價格風險 |
| 交易限制 | 固定 ±10% 價格界線、整零拆票等台股模型 | 不沿用；依 [NYSE 市場熔斷與 LULD](https://www.nyse.com/trade/trading-information) 建模型，無資料時顯示限制 | 暫停交易／跳空與日線觸價不同；OHLC／OLHC 僅為敏感度，不等於排隊成交 |

### 可檢驗的季度基本面候選

只用當日盤前已公開的最新**單季**合併營收，與前一年同季比較；前一期季成長率也必須當時可得，兩者皆大於零且本期大於前期才標記「成長加速」。四季累計或半年／九月累計值，僅在原始相鄰季可由當時已發布文件正確相減時轉成單季；若口徑／期間／幣別不一致、修訂或前值缺失，標 UNKNOWN，不推論為零。財報以 SEC accession、實際發布／受理時點及報表期間記錄，符合決策截止後才進入下一次可用決策。先與 F=1 的價格基線配對，再考慮係數；**沒有美股資料驗證前不採原台股係數**。

## 資料與來源可行性

| 需求 | 已核來源及可行性 | 現階段缺口 |
|---|---|---|
| 原始股價／成交量與交易日曆 | [NYSE Daily TAQ](https://beta.nyse.com/data-products/catalog/daily-taq) 說明有 1993 起美股 consolidated trades／quotes；[NYSE 日曆](https://www.nyse.com/trade/hours-calendars)提供交易及提早收盤 | TAQ 需授權，未購買；完整 2017–2025 OHLCV 免費來源、日曆歷史版本、使用條款均未實測驗收 |
| 上市資格／退市／改代碼 | [Massive security master 說明](https://massive.com/knowledge-base/article/does-massive-have-a-downloadable-security-master)描述 historical date 和 inactive records；[事件說明](https://massive.com/knowledge-base/article/how-does-polygon-handle-ticker-changes-and-acquisitions)列代碼／併購 | 文件說明不等於本帳戶有權限或來源完整；無永久股號與部分退市日期缺失須留 UNKNOWN。未申請 key、未下載 |
| 分割／股利及調價 | [Massive 調整說明](https://massive.com/knowledge-base/article/is-massives-stock-data-adjusted-for-splits-or-dividends)指出歷史行情支援拆股調整、並非股利調整 | 分割、股利金額／資格／付款日及併購、清算事件是否足夠重建帳戶尚未驗收；不能只用 adjusted close 當實際成交價 |
| 申報與 PIT 財務 | [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)提供免 API key 的申報與 XBRL；[SEC as-filed 資料集](https://www.sec.gov/dera/data/financial-statement-data-sets.html)有 2009 起季度資料 | 需逐 accession 核受理時間、季度口徑、修訂與外國發行人覆蓋；現成最新公司值不能當歷史可得時點；尚未下載驗收 |
| ETF 上市日期 | [Invesco QQQ](https://www.invesco.com/qqq-etf/en/about.html) 1999、[QQQM](https://www.invesco.com/us/en/financial-products/etfs/invesco-nasdaq-100-etf.html) 2020；[iShares](https://www.ishares.com/us/literature/product-brief/ishares-us-treasury-bond-etfs-product-brief-en-us.pdf) 列 SHV 2007、SGOV 2020 | 具體可成交日與歷史報價仍待 manifest 核驗；同指數不等於同 ETF、相同成交或成本 |
| 稅務與成本 | [IRS](https://www.irs.gov/individuals/international-taxpayers/federal-income-tax-withholding-and-reporting-on-other-kinds-of-us-source-income-paid-to-nonresident-aliens)說明非居民美國來源股息通常 30% 或適用較低條約率 | 使用者稅務身分／券商費率未知；ETF 分配可能含不同性質，不能全部當 30% 或保證優惠 |

上述為文件可見性；沒有驗收任何真實資料、價格費率或付費權限。[Massive 的歷史覆蓋與方案說明](https://massive.com/knowledge-base/article/how-much-historical-stock-data-does-massive-have)顯示權限取決於方案，具體費用及可用權限未核實，不假設免費資料可覆蓋完整研究。

## 第一批可執行基線提案

以下是啟動規格建議，需在資料驗收後、首次回測前凍結版本；未宣稱已獲使用者選定：

1. **帳戶**：USD 100,000、2017-01-03 前已交割現金、無入出金、不借券或融資，至 2025 最後美股交易日連續記帳。2016 至少 241 個有效觀測作暖機，不計入 2017 起報酬；資料不足即阻擋相應候選。當時未上市不可使用。TWD 轉換另出報表。
2. **基準**：QQQ 及 SPY 各自 buy-and-hold，同一帳戶引擎、成本、起迄與股利口徑。QQQM 自 2020-10-13 成立後才可測；以 QQQ 持有 2017–2025 為主基準，QQQM 僅在上市後另做同期實際 ETF 比較，不把 QQQ 報酬稱為 QQQM 實績。
3. **A 機制移植家族**：首版價格動能／慢速／退出候選，以 QQQ 作市場參考及不可交易資產處理；季營收候選先與 F=1 對照。從符合 PIT 與流動性條件的 universe 選股；保留原機制身份與美股替換清單，不把台股閾值視為已驗證的美股最佳值。
4. **B 核心＋衛星家族**：基線先以 70% QQQ、30% SHV、每季最後交易日收盤後產生次交易日再平衡計畫；SHV 是當時可交易短債 ETF，不是 SGOV 的歷史績效。第二個獨立候選才加入 PIT 主題衛星與波動狀態，不能把未驗的主題選擇與基線混為一個結果。QQQM／SGOV 可作各自上市後的另版實際工具，不在歷史中回填。
5. **成交與風險**：盤前固定次日意圖；研究預設每邊總摩擦 10 bps，另固定 35 bps 壓力情境，兩者都是未經券商驗證的研究假設、不得疊加同一成分成本；每個買單使用事前已確認買力。OHLC／OLHC 分別記錄，不以觸價視為真實報價或保證成交。分紅主報 gross，非居民 30% 股息扣繳只作明確假設的獨立敏感度；基金配息先分類，個人適用率由帳戶資料確認。
6. **選擇與驗證**：A、B 和 QQQ／SPY 在相同資料截止、成本和連續帳戶比較，保留逐年、總倍數、MDD、集中與容量。先測各機制，再做少量交互；以相鄰參數、成本、路徑、上市與退市缺口檢查。歷史最高結果若資料或成交未達標，僅作研究結果；FREEZE 前不開 2026。

需先解的是真實行情／公司行動與可用 PIT universe，而不是繼續加大策略候選。若無完整免費來源，可先用文件化的窄 ETF 池做帳務工程驗證；不可憑此宣稱比較 A 的全市場選股。現時沒有資料使用／付費授權、真實券商費率或已核稅務身分。
