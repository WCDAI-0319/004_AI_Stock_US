# 八季營運改善選股與路由驗收

2024–2025 八季已交付每季 Top20 與研究 Top10。主要退出口徑在同成本下勝 SPY 2/7 季、QQQ 2/7 季、SMH 2/7 季。母體價量合格 1,783–2,130 檔，財報可比率 59.7%–66.3%，因此排名代表歷史可觀察子母體的結果。價格、業務群覆蓋及權益仍限制正式績效判定。完整帳戶 CAGR 為 UNKNOWN。

## AI Routing

原 C11 受理固定 INPUT `35f089f7ec32e80a22a53f7145b9eb0d39216091`。兩個原生團隊入口均接受指定高推理請求並回傳結果，但同一案例皆漏掉三基準配對，實際推理級別與用量無宿主回執。Desktop 跟進入口仍未列 6.2。新版映射供待驗查詢，現行解析及既有快照保留，L6 仍封印。請求、觀測與試驗限制見 [路由紀錄](ROUTING.md) 和 [映射輸出](ROUTING_MAPPINGS.json)。

## 廣泛母體與營運證據

沿前案資料庫 231 版與歷史價量母體逐檔重播，八季候選完全一致。名單依三張當時證券主檔截面，127 日暖機，調整價至少 USD 5，20 日調整成交金額平均至少 USD 1,000 萬。樣本只有三個歷史截面的證券身分證據。IPO 欄與既有有效日線有衝突時另列核對，像 ANET 2024-12-04 是發行人列示的拆股生效日，僅用主檔欄誤稱新上市會刪去既有歷史。 [價量檢查](PRICE_GATE.csv) · [暖機與日期例外](IPO_WARMUP.csv) · [ANET 發行人](https://investors.arista.com/Communications/Press-Releases-and-Events/Press-Release-Detail/2024/Arista-Networks-Completes-Four-for-One-Stock-Split-2024-UzV4VbnUJu/default.aspx)

以歷史主檔名稱對 SEC 歷史 SUB 唯一識別，名稱衝突及未及時出現者保持 UNKNOWN；受理時可驗的舊 CIK 代理另標來源。取得 2,106 份實際財報原件，對應 2,106 個歷史候選發行人與 15,576 筆價量合格公司季。新 SEC www 批次檔拒絕的區段保留回執。既有可用三包 SEC 財報主表與獨立公司財報 API 的原始檔、下載及其 SHA 留本機，報告保存來源與時鐘。API 歷史 context 是目前可得重建，初始公開版本的可得性仍有限。 [SEC 主表資料規格](https://www.sec.gov/dera/data/financial-statement-data-sets.html) · [SEC 公司財報 API](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) · [來源及歷史截止](SOURCES.json)

同一 accession、報表口徑、幣別及相近的同年同期日數，先查營收同比為正與毛利率同比上升，毛利缺時使用同口徑營業利益率，優先最短可比期間。年、季及累計期保留不同標籤。當季市場確認須正動能且贏 SPY。每天收盤價與當時可得 filing 分開，接受時間可核才用 accepted，否則嚴格早於截止的 filed。臨床開發、營收口徑或股本缺證據留觀察；僅憑產業名稱不能核定臨床階段。同行業中位數只比較同期間類型與同利潤口徑。

|季|價量合格|有 CIK|營運可比|營運改善|市場確認且有財報|雙通過|具 accepted 時鐘|公司產業代理聚集|
|---|---|---|---|---|---|---|---|---|
|2024Q1|1783|1528|1147|484|524|237|0|13|
|2024Q2|1878|1566|1207|522|519|270|0|21|
|2024Q3|1873|1561|1223|519|336|202|0|14|
|2024Q4|1896|1566|1169|551|489|284|0|17|
|2025Q1|1973|1588|1177|535|599|320|0|16|
|2025Q2|1982|1706|1310|615|501|268|1294|18|
|2025Q3|2061|1773|1366|625|603|328|87|16|
|2025Q4|2130|1843|1357|617|578|312|0|21|

[覆蓋分母及失敗原因](COVERAGE.csv) 保留財報不足、名稱未映射、時效、營運未通過等分開數字。全部逐檔漏斗，包括價量、分數、時鐘、是否觀察、排名與排除原因，存在本機 `DATA/local/us-routing-fundamental-leadership-screen-20261118/PANEL.csv`。

## 通過率聚集與業務層證據

歷史主檔細產業以每發行人一份計算通過比例。群體至少五筆可比、觀察覆蓋至少五成，且雙通過率高於可比市場至少 10 個百分點才列代理聚集。門檻先於選股結果固定，無主題名額。分部與產品按實際申報維度可多標籤，仍每公司只買一次。已有 9,284 筆同維度營收同比觀察，覆蓋 2025Q2、2025Q3；其餘季及跨公司真正業務分母不足。收入、分部利潤與尚未認列的訂單量分列。較窄群或單一公司示例不升格市場主線。 [歷史同業分母](GROUPS.csv) · [分部和產品點時證據](SEGMENT_EVIDENCE.csv) · [分部樣本分母限制](SEGMENT_GROUPS.csv)

## 每季研究 Top10 與同口徑費後效果

每季前一季最後收盤後，以當時資料排名，執行價代理為當季開盤。每名等額 USD 10,000 分數股效果，以當季末收盤或次季首開盤作退出，25／50bps 佣金、每邊 10bps 滑價與 Section 31 費用。下表為 25bps 季末效果，次季退出與全部成本列於效果表。對照 ETF 相同持有時鐘與費用，歷史調價為研究代理，使用者選擇留白。

|季|研究 Top10|費後季末|SPY|QQQ|SMH|季內價格 MDD|目標權重換手|
|---|---|---|---|---|---|---|---|
|2024Q1|AAOI、AFRM、ALT、RYTM、EYPT、COIN、BBIO、STTK、CCCC、ASPN|+3.69%|+10.35%|+8.78%|+29.63%|-14.68%|UNKNOWN|
|2024Q2|ROOT、CLSK、IBRX、CRDF、SOUN、OCUL、MARA、KYMR、EYPT、HIMS|-20.26%|+3.50%|+7.09%|+14.80%|-21.14%|+90.00%|
|2024Q3|WGS、ALAR、ROOT、NXL、ARQT、VITL、EBS、SG、NVAX、NVDA|-9.05%|+4.74%|+1.10%|-6.62%|-27.42%|+90.00%|
|2024Q4|WGS、ADMA、CDNA、ZETA、SEZL、ALHC、RKLB、CRS、CVNA、TVTX|+24.66%|+1.84%|+4.26%|-1.66%|-17.10%|+90.00%|
|2025Q1|IONQ、RKLB、LUNR、ALGS、APP、XMTR、BYRN、SEZL、WGS、UPST|-35.46%|-5.47%|-9.33%|-14.12%|-43.56%|+70.00%|
|2025Q2|QBTS、PRCH、ROOT、PDYN、IONQ、INOD、WGS、APP、RKLB、EAT|+46.01%|+10.39%|+17.36%|+31.27%|-15.21%|+60.00%|
|2025Q3|AEVA、ASST、SEZL、NUTX、GRAL、PGY、EYE、PRCH、ATRO、HRTG|-0.62%|+7.63%|+8.58%|+17.08%|-21.68%|+90.00%|
|2025Q4|IREN、ONDS、ASST、BE、APLD、LPTH、AMPX、TDUP、ATAI、BKKT|-17.04%|+2.41%|+2.28%|+10.62%|-38.77%|+90.00%|

[Top20](TOP20.csv) · [研究 Top10](TOP10.csv) · [使用者空白欄](USER_CHOICES.csv) · [全方法名單](METHOD_LISTS.csv) · [所有持有與費用效果](EFFECTS.csv) · [回撤、集中及換手](RISK.csv)。換手以同等權目標權重差計算，MDD 為季內每日毛價格路徑，不延伸成連續帳戶。按同一公司母體的動能排序做營運／市場兩因素，與全價量股票的純動能、前案固定名單、歸群後排名及每粗產業最多三檔的敏感度一併保留。

|主方法相對對照|期末勝／可比季|期末中位差|次季開盤勝／可比季|次季開盤中位差|
|---|---|---|---|---|
|MATCHED_MOMENTUM|5/8|+8.59 pp|5/7|+10.37 pp|
|OPERATING_ONLY|0/8|+0.00 pp|0/7|+0.00 pp|
|MARKET_ONLY|5/8|+8.59 pp|5/7|+10.37 pp|
|PRICE_MOMENTUM|7/8|+12.31 pp|7/7|+13.06 pp|
|INDUSTRY_CLUSTER_MOMENTUM|2/8|-8.62 pp|2/7|-2.99 pp|
|INDUSTRY_CLUSTER|3/8|-17.28 pp|3/7|-17.71 pp|
|MAIN_SECTOR_CAP3|2/8|-2.86 pp|2/7|-3.33 pp|
|PRIOR_FIXED|2/8|-14.68 pp|2/7|-14.00 pp|
|SPY|2/8|-11.02 pp|2/7|-6.76 pp|
|QQQ|2/8|-9.68 pp|2/7|-7.03 pp|
|SMH|2/8|-19.52 pp|2/7|-15.37 pp|

主方法相對同財報可觀察母體的純動能，在次季開盤口徑中有 5／7 季改善，中位差 +10.37 pp。主方法和只篩營運的 Top10 有 8／8 季完全相同。只篩市場確認和同母體純動能也有 8／8 季完全相同，因動能順位最前的名單已達市場確認線。新增效果要歸於營運門檻，市場確認沒有帶來名單增量。主方法仍落後三基準，2025Q1 季內毛價格最大回撤達 43.56%，不具策略定版所需的優勢證據。全價量純動能在 2025Q3 含 RGC，其歷史拆股調整尚未認證，相關全池差額保留該限制。 [配對結果](CONTRASTS.csv) · [兩因素交互](FACTORIAL_INTERACTION.csv)

同一出口下，產業代理聚集本身的中位差 +17.00 pp（7 季可比），在聚集產業內再要求個股雙通過的中位差 +1.36 pp（7 季可比）。八季小樣本及期間內歷史曝光限制外推。估值過濾增量 UNKNOWN，寬池原始價與同期每股財務仍缺可比股本基礎，直接相除會引入拆股偏差。 [各方法名單](METHOD_LISTS.csv)

## 凍結後的主題與證券身分檢查

公開分部數字可解釋單一公司篩選結果。NVDA 於 2025-08-27 公布資料中心營收同比 +56%，公司 GAAP 毛利率同比下降 2.7 個百分點，可見分部營收成長和公司毛利門檻可以有不同訊號。LLY 於 2025-08-07 公布同季全球 Zepbound +172%、Mounjaro +68%、Verzenio +12%，各產品的適應症及收入不應合算成同一個藥品市場。ETN 同季 Electrical Americas 營收約 +16%，積壓訂單同比 +17%，兩者是不同會計口徑，不能由積壓直接推算當期認列。這些分部／產品抽核沒有進入排名。 [NVDA 公告](https://nvidianews.nvidia.com/news/nvidia-announces-financial-results-for-second-quarter-fiscal-2026) · [LLY 原申報](https://www.sec.gov/Archives/edgar/data/59478/000005947825000204/lly-20250630.htm) · [LLY 產品百分比](https://investor.lilly.com/news-releases/news-release-details/lilly-reports-second-quarter-2025-financial-results-and-raises) · [ETN 分部公告](https://www.eaton.com/es/es-es/company/news-insights/news-releases/2025/eaton-reports-record-second-quarter-2025-results.html) · [ETN 訂單簡報](https://www.eaton.com/content/dam/eaton/company/investor-relations/quarterly-earnings/filings/2025/q2/2Q-2025-analyst-presentation.pdf)

QQQ、SMH 是固定基準，與所有股票依各自相同時鐘比較。Space Exploration Technologies Corp. 的 SPCX 由 EDGAR 發行文件核得 CIK 0001181412，生效交易為 2026-06-12；2024–2025 排名排除。只核歷史研究的身份界線。 [NASDAQ 上市認證](https://www.sec.gov/Archives/edgar/data/1181412/000135445726000562/SPCX_8A_Cert_0001181412.pdf) · [發行文件](https://www.sec.gov/Archives/edgar/data/1181412/000162828026042466/spaceexplorationtechnologi.htm) · [指定樣本逐季漏斗](FOCUS_DIAGNOSTICS.csv)

## 完整帳可行性與驗收

原固定名單及三基準合計 54 代號，已有 54 個代號的未調整日線測試回覆，原固定選股與基準共 99 筆公司季具完整日線日期。新名單併入後共 119 個不同代號，其中 119 個有測試原價。涵蓋率只驗日期與欄位，不保證同交易場地的成交時間。SPY／QQQ／SMH 可核發行人現金分配分別 8／8／2 筆，部分拆股、GE 分拆亦驗到單獨事件。依逐季買賣、交割、原價格與完整權益前置核對，目前整股連續帳所需的執行及權益資料不足，固定 USD 100,000 完整帳 CAGR 為 UNKNOWN。下一季開盤跨 2026 的部分全部保留 UNKNOWN。 [原價與權益限制](RIGHTS.md) · [帳務逐欄核對](ACCOUNT_PREREQUISITES.csv)

用獨立現金流公式核對 360 筆可算效果，保留 24 筆 UNKNOWN，並逐筆重現 128 筆前案固定名單及原基準標籤。選股流程、正式策略採納與原生 routing 的證據分開。 [驗收數據](AUDIT.json)

在 004 原工作目錄重播已固定資料，不需要重新下載原件。

```powershell
python -m tools.fundamental_price_gate
python -m tools.fundamental_leadership --source-receipts DATA/local/us-routing-fundamental-leadership-screen-20261118/frozen-companyfacts-receipts.json
python -m tools.fundamental_rights
python -m tools.fundamental_audit DATA/local/us-routing-fundamental-leadership-screen-20261118/frozen-companyfacts-receipts.json
python -m tools.fundamental_report
```

本機 234 項測試與 GitHub 測試／治理檢查已通過，研究提交 `ee01d5c7477715e6b7e780f0d8a644f79da4b224` 已推送並讀回。結案提交保存受理工單的終態與 CI 回執。 [GitHub CI 44298961254](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/44298961254) · [CI 回執](CI_RECEIPT.json)
