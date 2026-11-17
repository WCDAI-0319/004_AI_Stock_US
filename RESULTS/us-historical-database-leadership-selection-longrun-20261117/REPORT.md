# 歷史資料庫與季度主線選股整包結果

D1–D4已實作並完成可支持範圍內的比較。這是有明確缺口的探索資料庫與選股結論，並非全市場資料驗收、正式策略定版或真實整股連續帳認證。主方法2024–2025八季對SPY、QQQ、SMH各勝3/8；無穩定優勢證據，不升C3、不切Champion或LIVE。2026持續封存。

本機資料庫位於 `DATA/local/us-historical-database-leadership-selection-longrun-20261117/historical.sqlite`。原始行情、申報原件與資料庫留本機；Git保存載入／更新／查詢程式、來源hash與研究輸出。唯一Writer為原C_AIStock_11，沿原INPUT與thread完成；未另派計算者。

## D1：實際資料庫與可重播更新

SQLite schema v1有來源版本、逐筆觀察、失敗回執。`sources`以來源SHA256及觀察種類去重；`observations`以來源版本、種類、邏輯鍵保存JSON欄位；`receipts`保存失敗與恢復。相同位元組NOOP，來源變更追加版本，局部讀取失敗回滾，前版本不刪。`financial_context_v2`是明確的解析版本，保留初版financial觀察；v2完整保存既有解析器所需的財報標籤，原105映射的1,365次季度查詢與舊原件解析結果逐筆一致。價格與財報選股均從資料庫讀取，不再靠未索引的財報檔直接計算。

|觀察種類|筆數|可用語義與限制|
|---|---|---|
|security_master|34,476|三張當時NYSE Group主檔截面，保存stock ID、CUSIP、ticker、venue、ETF/ADR及原欄；不是每日上市狀態|
|price|7,806,207|含來源錯誤標記；有效OHLCV另篩。寬池2022–2025、舊105與基準2016–2025；原價NULL|
|financial_context_v2|80,788|110份CIK映射來源，含原105＋TSM/ASML/LLY/PFE/F；filing/context/units/accession保留|
|historical_cohort|668|保留2017候選稽核503列及2020歷史母體165列，含缺資料與不合格／退出者；不是新完整市場|
|lifecycle|10|沿既有研究的改碼／合併截止邊界，如ARNC/RTN/UTX/XLNX；不是交易所退市生效證明或終端現金流|
|theme|34,476|歷史名稱／產業衍生細主題、粗風險群、多標籤及版本；不等於持股穿透|
|calendar|2,514|SPY觀察到的2016–2025日期，非另行認證的官方交易日曆|
|corporate_action|1|既有RGC公告線索，實際生效／調整因子仍未知，不能推廣成全期公司行動表|

財報只解析filed在2016–2025的context，`accepted`及真正首次可用時間保持NULL；filed日只是研究可用時鐘代理。原105使用凍結解析器，新增ADR使用可比20-F/6-K年度／報告期及USD/EUR/TWD；年度、單季、YTD不冒稱TTM。幣別相同的比率不需虛構匯率，現金流、CAPEX與營收須同期間／同accession。舊解析器既有productive-assets及utility分項政策仍保留，新ADR入口只接受已列明可比總CAPEX，兩者不可泛稱同等完整品質認證。沒有額外完整基本面評分，正FCF不等於已認證績優股。

原價、完整股息、split股數因子、停復牌與真正ticker生效區間仍UNKNOWN；主檔原IPO欄可供保守排除，但不能拿一張舊主檔當下一季所有存續證明。歷史退出者保留cohort與既有截止邊界，不用今天存續名單刪除，也沒有把其缺價當0。現有調整價／量的時點口徑與後續調價仍可能影響US$5及ADV門檻，未經證實的日資料不補值／carry。

手動重播：114個主載入來源＋7個分類／歷史／日曆來源全部NOOP；刻意缺檔測試後各類筆數不變，保留FAILED_RETAIN_PREVIOUS回執；首次價格header失敗與修復後成功載入也保留。本輪解析v2實際追加110個版本，沒有覆寫原觀察。目前231個來源／轉換版本。另實跑一份固定TSM來源的manifest更新入口，結果NOOP。合成測試驗證新版本追加與壞版本回滾，以及後來價格版本不改既定source-id上限的讀取。來源權利沿原證據，沒有因入庫便升為可公開散佈或正式行情准入。

[更新驗收](DATABASE_UPDATE_CHECK.json) · [更新入口範例](UPDATE_EXAMPLE.json) · [實跑回執](UPDATE_EXAMPLE_RECEIPT.json) · [來源與方法](SOURCES.json)。新增下載先完成既有合法性／身份檢查，再另存不可變原件及hash到DATA/local，用明確manifest追加；這個入口不自動授權新來源或切換已凍結研究來源。沒有新排程、服務或憑證。

## 三個異常與來源修補

|樣本|根因／修復|實測後的結果|
|---|---|---|
|QQQ|舊ETF篩選遇到空白asset，名稱NASDAQ-100未觸發舊股票型關鍵字，故基準可算而候選漏掉。以既有17檔股票型目錄加歷史主檔ETF身份補空白，仍檢禁詞／槓桿|13季均能參與品質後排序；八季名次64、86、58、146、231、265、204、79，均未進Top20，並未保送|
|TSM|原CIK未映射；US-GAAP/USD/10-K/Q入口不能處理IFRS/TWD/20-F。補獨立data.sec.gov companyfacts原件，保留期間與申報時效|2024Q3合格且入研究Top10；多數季因150日期限仍MISSING_OR_STALE。不能把台灣當期營收或後來20-F倒填|
|ASML|原CIK未映射，20-F/EUR被原入口排除；新增同accession年度可比上下文|2024Q2入選，Q3品質後第9但因TECH群已達3檔未選；2025Q2/Q3合格但排名不足，其餘過期季不補|
|SLVP|舊分類先中Global→INTERNATIONAL，未識別Silver/Metals/Miners；修為SILVER_MINERS＋RESOURCE|前12季ADV不足US$10M，仍不合格；2025Q4入選。與金／鈾共享粗風險群；不是用國際名稱當分散|

新增五份原件都保存HTTP200、CIK、URL、日期與SHA；TSM/ASML是已確認阻塞樣本，LLY/PFE/F是歷史母體中的非同產業對照，不依本輪未來收益挑選。LLY/F的可用CAPEX只有分項或不相容標籤時仍UNKNOWN，沒有填0；PFE按可比財報判定。這是有目的的五檔材料性補源，並不是隨機全市場擴樣，110映射仍有明顯選擇偏差。未重試前輪11個遭403的SEC www HTML網址。沿用AFRM／SEZL／NUTX既有歷史申報日期分類修正，沒有借今日分類回填。

來源快取是目前companyfacts的歷史context重建，並非逐日first-seen原件庫；過去filed標籤不能完全證明當時API就有該修訂值。這項偏差會阻擋正式PIT／定版認證。原始行情仍為既有Stooq個人探索授權來源，沒有跨來源逐檔拼價格。

## D2：歷史覆蓋與領先群漏斗

2021–2025目標20季逐季列示：2021Q1–2022Q3七季沒有可證的寬主檔，維持NO_BROAD_DATED_MASTER；擴充母體實算2022Q4–2025Q4共13季。2017–2025的36季原105發行人cohort結果原封保留作受限控制；沒有把2022／2024主檔倒填2017。可查[36季覆蓋分層](HISTORY_COVERAGE.csv)、[20季覆蓋](COVERAGE.csv)、[13季Top20](HISTORICAL_TOP20.csv)及[所有方法名單](METHOD_SELECTIONS.csv)。

|季|主檔截面|價量股票|ETF|財務可觀察股票|正FCF股票|
|---|---|---|---|---|---|
|2022Q4|20220927|1674|290|94|65|
|2023Q1|20220927|1643|291|94|63|
|2023Q2|20220927|1769|287|96|61|
|2023Q3|20220927|1762|273|95|62|
|2023Q4|20220927|1668|269|93|66|
|2024Q1|20220927|1783|300|94|71|
|2024Q2|20240328|1878|299|93|66|
|2024Q3|20240328|1873|303|97|60|
|2024Q4|20240328|1896|309|94|67|
|2025Q1|20241203|1973|333|94|66|
|2025Q2|20241203|1982|365|91|68|
|2025Q3|20241203|2061|316|96|61|
|2025Q4|20241203|2130|330|93|67|

2024–2025財務可觀察只有91–97檔，不能把其餘約兩千股票叫基本面差；未映射、過期、CAPEX／營收不可比均保留原因。股票與ETF分開計數，ETF不需要公司財務。資格是截止前127個有效日線、調整價至少US$5、20日平均調整成交金額至少US$10M及歷史scope，門檻屬既有固定探索口徑，本單未拿未來報酬選門檻。

事前群體描述使用截止前126日中位動能及正動能廣度；完整[LEADERSHIP](LEADERSHIP.csv)保留所有群。下表僅為閱讀列每季至少5檔群的前三名，展示篩選不是交易規則。群名UNKNOWN仍列出，不當已分散。未來收益另欄標示diagnostic-only，未參與排名或主題命名；ETF與股票可能穿透重疊，群廣度是證券檔數代理。

|季|截止前領先群：動能／廣度／捕捉|
|---|---|
|2022Q4|ENERGY -6.26%／廣度30.84%／Top20→10 7→3；Consumer Staples -11.22%／廣度20.83%／Top20→10 0→0；POWER -11.62%／廣度11.11%／Top20→10 4→3|
|2023Q1|ENERGY 19.40%／廣度88.24%／Top20→10 5→3；RESOURCE 11.60%／廣度83.87%／Top20→10 0→0；INDUSTRIAL 9.49%／廣度71.20%／Top20→10 12→3|
|2023Q2|RESOURCE 26.56%／廣度83.33%／Top20→10 0→0；Basic Materials 24.40%／廣度87.30%／Top20→10 0→0；REGIONAL 22.33%／廣度100.00%／Top20→10 0→0|
|2023Q3|TECH 30.84%／廣度84.52%／Top20→10 15→3；Consumer Discretionary 18.09%／廣度75.52%／Top20→10 3→3；INDUSTRIAL 17.10%／廣度80.22%／Top20→10 2→2|
|2023Q4|ENERGY 17.64%／廣度83.33%／Top20→10 4→3；FINANCIAL 6.73%／廣度66.06%／Top20→10 1→1；TECH 6.47%／廣度60.14%／Top20→10 2→1|
|2024Q1|FINANCIAL 18.89%／廣度91.94%／Top20→10 3→3；TECH 10.42%／廣度68.71%／Top20→10 5→3；Real Estate 10.11%／廣度86.90%／Top20→10 0→0|
|2024Q2|FINANCIAL 26.80%／廣度94.44%／Top20→10 0→0；Basic Materials 25.57%／廣度84.75%／Top20→10 0→0；INDUSTRIAL 24.99%／廣度88.93%／Top20→10 9→3|
|2024Q3|BROAD 9.27%／廣度100.00%／Top20→10 3→2；RESOURCE 6.35%／廣度75.76%／Top20→10 0→0；UNKNOWN 6.29%／廣度82.67%／Top20→10 3→0|
|2024Q4|RESOURCE 20.82%／廣度80.56%／Top20→10 1→1；POWER 18.08%／廣度87.65%／Top20→10 5→3；Real Estate 17.67%／廣度82.42%／Top20→10 0→0|
|2025Q1|Telecommunications 22.32%／廣度77.78%／Top20→10 0→0；FINANCIAL 18.52%／廣度88.69%／Top20→10 2→0；POWER 12.72%／廣度84.09%／Top20→10 1→0|
|2025Q2|RESOURCE 10.41%／廣度61.11%／Top20→10 3→1；FINANCIAL 4.73%／廣度64.41%／Top20→10 2→2；POWER 4.42%／廣度65.52%／Top20→10 2→1|
|2025Q3|RESOURCE 45.52%／廣度92.86%／Top20→10 6→3；REGIONAL 17.52%／廣度98.28%／Top20→10 1→1；Telecommunications 12.42%／廣度74.42%／Top20→10 0→0|
|2025Q4|RESOURCE 82.26%／廣度96.30%／Top20→10 8→3；TECH 28.32%／廣度78.07%／Top20→10 10→3；BROAD 19.77%／廣度96.55%／Top20→10 0→0|

所以不能從「近年AI重要」推導每季必有半導體。2023Q3科技是截止前領先群，Top20有15檔、研究Top10留3檔；2024Q3 TSM/NVDA/SMH競爭後佔TECH三檔，ASML被限額排除。2025Q4資源群在當期先前126日已強，Top20有8檔，研究Top10保留3檔。這與未來該季贏家是不同問題。

[逐檔漏斗](SELECTION_FUNNEL.csv)分財務來源未知、品質門檻未通過、排名不及Top20、Top20未進Top10及已選；[漏斗計數](FUNNEL_COUNTS.csv)另列已選但下季非正毛報酬。價量不合格原因見SOURCES的price_filters，身份／ETF範圍排除見master_filters，重點樣本的精確階段見[DIAGNOSTICS](DIAGNOSTICS.csv)。不在寬主檔的歷史標的不因為無資料就判作沒機會，也不把事後漏選收益假定全部可賺。

## D3：事前固定方法與所有交互

[PROTOCOL](PROTOCOL.md)在新結果計算前寫入本地，本次成果才一併提交Git；並非已有事前Git鎖版或未見樣本。全歷史已曝光，沒有OOS或可供新參數訓練的乾淨保留集；M2沿前案既有公式，無新模型訓練。M1為原126日調整報酬，M2為該報酬／126日日報酬年化波動，下限5%、分數限[-5,5]；共同尺度直接比較ETF與股，並列ticker同分規則。

原覆蓋105／擴充110 × M1／M2，均用相同修正後身份與分類、政策A（ETF優先，同細主題硬排個股），形成必要2×2。它隔離財務擴樣效果，**不是與前案完全舊母體的所有修正總差**。前案原結果與原105的36季結果均未改寫。政策B按共同分數競爭、Top20內每粗群最多3檔、不優先ETF，不強制5/5。主表事前固定NEW_M1_B，不事後改用看來較好的M2。另保留可觀察但不要求正FCF的OBS控制、舊細分類群限額控制、ETF-only，以及Top20和純前十等權。

|八季配對（季末、25bps佣金）|正增量季|差額中位數|差額平均|最差差額|
|---|---|---|---|---|
|NEW_M1_A − OLD_M1_A|0/8|+0.00 pp|+0.00 pp|+0.00 pp|
|NEW_M2_A − OLD_M2_A|0/8|+0.00 pp|+0.00 pp|+0.00 pp|
|OLD_M2_A − OLD_M1_A|4/8|-0.36 pp|+1.78 pp|-3.61 pp|
|NEW_M2_A − NEW_M1_A|4/8|-0.36 pp|+1.78 pp|-3.61 pp|
|NEW_M1_B − NEW_M1_A|4/8|+1.13 pp|+1.14 pp|-6.69 pp|
|NEW_M2_B − NEW_M1_B|4/8|-0.54 pp|+0.14 pp|-10.00 pp|
|NEW_M1_B − OBS_M1_B|3/8|-0.23 pp|-1.23 pp|-5.83 pp|
|NEW_M1_B − NEW_M1_LEGACY_GROUP|5/8|+1.36 pp|-0.31 pp|-9.00 pp|
|NEW_M1_B − ETF_ONLY|5/8|+1.19 pp|+0.54 pp|-12.31 pp|
|NEW_M1_B − PRIMARY_TOP20|6/8|+2.18 pp|+0.02 pp|-7.68 pp|
|NEW_M1_B − PRIMARY_PLAIN_TOP10|2/8|-0.83 pp|-1.36 pp|-5.83 pp|

八季財務擴樣在政策A下兩種排序均未改變最後名單／效益；但政策B的2024Q2、Q3能接納ASML／TSM，說明資料效果會被ETF優先與主題排除遮住。13季中政策A的M1在2023Q2因擴樣有+1.13pp，其他季未改變；M2沒有新增樣本增量。不能把「這五份補源在這套規則下增益有限」說成所有資料擴充無用。

B相對A八季僅4季較好；B相對純前十僅2季較好。正FCF相對同一財務可觀察母體的OBS八季僅3季較好；分類修正與粗群限額有5季較好、但平均差額仍負。因此本輪沒有證明品質門檻、共同風險群限額或去重的穩定收益增益。限額改善名義集中並非自動改善報酬，且10檔不足時3檔會超過30%：2024Q2僅7檔，單群3/7；2025Q4僅8檔，單群3/8。這只是檔數研究，沒有ETF穿透權重承諾。

全部9方法加Top20／純10及三基準、成本與退出標籤都留在[PAIRED_EFFECTS](PAIRED_EFFECTS.csv)；[配對差額](CONTRASTS.csv)、[逐季2×2交互](INTERACTIONS.csv)、[年度／分段統計](TIME_ROBUSTNESS.csv)可重算。沒有因某方法負值就刪除或擴出無限家族。

## 八季Top20與研究Top10

完整逐列[Top20](TOP20.csv)有160列、[研究Top10](TOP10.csv)有75列，含歷史名稱、類型、主題／粗群、財報日期／form／幣別、成長與FCF、分數及精確選取／排除理由。每季最多10，缺額不補UNKNOWN；使用者最終選擇[USER_CHOICES](USER_CHOICES.csv)保持空白。

**2024Q1**（截止20231229；主檔20220927）

Top20：URNM、URA、ARKF、KRE、KBE、AVGO、AMD、IAT、XRX、MSOS、BA、LDOS、GD、CTAS、PCAR、UNP、CAT、ETN、SMIN、XHB。

研究Top10：URNM、URA、ARKF、KRE、KBE、AVGO、AMD、IAT、BA、GD（10檔）。

**2024Q2**（截止20240328；主檔20240328）

Top20：NVDA、AMD、ASML、AVGO、URI、ARKF、SMH、GE、AMAT、PCAR、TDG、MAS、EFX、XHB、ETN、SOXQ、GWW、XMMO、HII、XYL。

研究Top10：NVDA、AMD、ASML、URI、GE、PCAR、TDG（7檔）。

**2024Q3**（截止20240628；主檔20240328）

Top20：NVDA、TSM、GE、NRG、SMH、AMAT、AVGO、LDOS、ASML、SPMO、ETN、SOXQ、DXJ、TDG、XMMO、IGM、WAB、MTUM、SPYG、IVW。

研究Top10：NVDA、TSM、GE、NRG、SMH、SPMO、ETN、TDG、WAB、SPYG（10檔）。

**2024Q4**（截止20240930；主檔20240328）

Top20：CHRW、MMM、GE、NVDA、NRG、EZA、LMT、FXI、SO、AVGO、ETR、SILJ、KWEB、MCHI、REZ、CQQQ、WAB、EWM、XLU、LDOS。

研究Top10：CHRW、MMM、GE、NVDA、NRG、LMT、SO、AVGO、SILJ、KWEB（10檔）。

**2025Q1**（截止20241231；主檔20241203）

Top20：UAL、AAL、ARGT、AVGO、PNR、DAL、JETS、PWR、ARKK、PH、KCE、KRE、SKYY、WEC、WAB、FLS、IAT、CHRW、MLPX、XLY。

研究Top10：UAL、AAL、ARGT、AVGO、PNR、DAL、JETS、PWR、ARKK、PH（10檔）。

**2025Q2**（截止20250331；主檔20241203）

Top20：SHLD、MLPX、RSG、ARGT、PAYX、UAL、EPOL、CQQQ、EUFN、BR、GDXJ、FXI、WM、VRSK、GDX、RING、XLE、IYE、MCHI、FENY。

研究Top10：SHLD、MLPX、RSG、ARGT、PAYX、UAL、CQQQ、EUFN、BR、GDXJ（10檔）。

**2025Q3**（截止20250630；主檔20241203）

Top20：NRG、SHLD、GDXJ、RING、EPOL、GDX、GE、SIL、SILJ、EWP、URA、EUFN、MU、EWY、EWI、EWG、JCI、IDV、EWZ、ECH。

研究Top10：NRG、SHLD、GDXJ、RING、GDX、GE、EUFN、MU、JCI、IDV（10檔）。

**2025Q4**（截止20250930；主檔20241203）

Top20：URA、AVGO、MU、SILJ、SLVP、SIL、ARKK、CHAT、GDXJ、NVDA、NRG、RING、ARKQ、XME、GDX、PWR、XSD、AMD、BAI、SMH。

研究Top10：URA、AVGO、MU、SILJ、SLVP、ARKK、NRG、PWR（8檔）。

## D4：同口徑效益、路徑與完整帳限制

以下是各名等額US$10,000的分數股固定持有標籤平均；每季重設標籤，未建立US$100,000資金／整股／交割連續帳。25／50bps為雙邊公開佣金情境，另各邊10bps滑價與當日Section31。少於10名時平均是已選名的可比效果，**沒有假定缺額現金收益，也沒有視作滿額帳戶回報**。benchmark同樣每季入開盤及相同退出／費用；這是選股效果比較，不等於ETF長抱帳戶成本。

Stooq調整價的股息／分割政策未全期認證，因此只能稱調整價格的報酬代理；不是已驗含息總報酬，更不是富邦實收淨報酬。股息稅、實際成交、15票及買力／當期交割不能由這個標籤平均證明。

|季|研究10|Top20|純10|ETF-only|SPY|QQQ|SMH|
|---|---|---|---|---|---|---|---|
|2024Q1|5.02%|11.27%|10.85%|3.10%|10.35%|8.78%|29.63%|
|2024Q2|2.44%|0.35%|5.41%|2.58%|3.50%|7.09%|14.80%|
|2024Q3|5.51%|1.79%|0.79%|-0.32%|4.74%|1.10%|-6.62%|
|2024Q4|-3.78%|-4.24%|-2.45%|-5.78%|1.84%|4.26%|-1.66%|
|2025Q1|-20.65%|-12.98%|-20.65%|-8.34%|-5.47%|-9.33%|-14.12%|
|2025Q2|7.40%|4.90%|7.16%|6.94%|10.39%|17.36%|31.27%|
|2025Q3|22.01%|18.94%|27.43%|24.02%|7.63%|8.58%|17.08%|
|2025Q4|12.85%|10.58%|13.17%|4.28%|2.41%|2.28%|10.62%|

|範圍／方法|勝SPY|勝QQQ|勝SMH|對QQQ中位差|對SMH中位差|
|---|---|---|---|---|---|
|MAIN8／OLD_M1_A|3/8|4/8|3/8|-1.87 pp|-6.46 pp|
|MAIN8／NEW_M1_B|3/8|3/8|3/8|-4.21 pp|-4.33 pp|
|MAIN8／NEW_M2_B|4/8|4/8|3/8|-0.18 pp|-6.80 pp|
|MAIN8／ETF_ONLY|2/8|3/8|3/8|-2.96 pp|-5.23 pp|
|ALL13／OLD_M1_A|4/13|5/13|3/13|-4.73 pp|-7.17 pp|
|ALL13／NEW_M1_B|4/13|4/13|3/13|-4.65 pp|-6.13 pp|
|ALL13／NEW_M2_B|6/13|5/13|4/13|-0.93 pp|-7.02 pp|
|ALL13／ETF_ONLY|3/13|4/13|3/13|-4.50 pp|-6.34 pp|

前案完全舊主方法八季勝QQQ3/8、SMH2/8；本單OLD_M1_A雖保留舊覆蓋與ETF優先，已共享修正後候選／分類，結果勝QQQ4/8、SMH3/8。不能把這項差額全歸因新增財報或排序。主方法仍未勝出；M2也沒有穩定超過三基準，維持探索負結論。

|退出標籤|雙邊佣金bps|勝QQQ|QQQ中位差|勝SMH|SMH中位差|
|---|---|---|---|---|---|
|MARK_CLOSE|25|3/8|-4.21 pp|3/8|-4.33 pp|
|MARK_CLOSE|50|3/8|-4.19 pp|3/8|-4.30 pp|
|NEXT_OPEN_EXIT|25|2/7|-4.20 pp|2/7|-7.02 pp|
|NEXT_OPEN_EXIT|50|2/7|-4.18 pp|2/7|-6.98 pp|

2025Q4可以列2025年末估值，不代表已平倉；下一季首開盤跨2026，所以28筆方法／成本退出結果維持UNKNOWN，不補0。[TIME_ROBUSTNESS](TIME_ROBUSTNESS.csv)的逐年數字是當年季度標籤統計，沒有把平均季報酬乘4或連乘成真實帳戶CAGR。

|季|檔數|季內毛價格MDD|最長未回高交易日|RESOURCE|TECH|新進名稱|
|---|---|---|---|---|---|---|
|2024Q1|10|-5.92%|22|2|3|7|
|2024Q2|7|-9.69%|33|0|3|6|
|2024Q3|10|-14.51%|50|0|3|7|
|2024Q4|10|-7.50%|49|1|3|7|
|2025Q1|10|-25.77%|48|0|2|9|
|2025Q2|10|UNKNOWN|UNKNOWN|1|2|8|
|2025Q3|10|-2.70%|13|3|2|7|
|2025Q4|8|-11.15%|29|3|3|6|

[HOLDING_PATH](HOLDING_PATH.csv)只驗各季收盤路徑，沒有連續帳戶跨季高水位或2026退出風險；未回高期間只截至當季。2025Q2的MLPX在5/22、5/23、5/29缺有效日線，故該季MDD／恢復UNKNOWN，即使起訖價格可算收益也不能假裝路徑完整；缺日與停牌未知見[PRICE_GAPS](PRICE_GAPS.csv)。名單換手只是名稱進出，真實股數、成交額及費用換手仍未知。[CONCENTRATION_TURNOVER](CONCENTRATION_TURNOVER.csv)保留名義群與前季重疊，ETF共同持股未知。

完整帳實際執行的是逐季逐檔前置欄位核驗，檢查本資料庫中研究10與三基準的原價／股數因子／股息／費用，而非假稱已執行成交引擎。157列核驗見[ACCOUNT_FEASIBILITY](ACCOUNT_FEASIBILITY.csv)，均缺已驗原價及完整權益，故在整股／交割引擎前拒絕建帳；沒有造股數、現金餘額或15票合規紀錄。本結論只證本包資料庫的前置缺欄，不宣稱外部永遠找不到資料。舊來源中已核的少量SPY／QQQ配息或個別公司行動不能擴為13季所有新名單完整權益。

沒有真實連續帳，CAGR、完整帳最大回撤／恢復、同風險核心配置升階皆未認證。費用後標籤700筆獨立以股數／費用現金橋重算一致，28筆UNKNOWN保留；231個使用來源／轉換版本的實際檔案hash均讀回核對；這些證明計算與版本一致，不證明策略有效或資料完整。

## 重播與最終判斷

在原004工作目錄執行：

```powershell
python -m tools.historical_research_db
python -m tools.database_catalog
python -m tools.database_selection --source-limit 231
python -m tools.database_audit
python -m tools.historical_research_db --query financial_context_v2 --asof 20240328 --source-limit 231 --limit 3
python -m tools.historical_research_db --update-manifest RESULTS/us-historical-database-leadership-selection-longrun-20261117/UPDATE_EXAMPLE.json
python -m unittest discover -s tests -v
python tools/governance.py
```

相同來源可重播，來源上限固定於本輪231；查詢回傳版本觀察而非自動聲稱當時可得，日期意義依種類解讀（價格交易日、主檔截面日、財報filed代理日、分類參照日）。既定比較來源清單在SOURCES；更新測試會新增測試失敗回執及更新最新執行回執，但不改既有觀察、策略參數或來源資料。`HASHES.json`記各非敏感研究產物及計算程式SHA。

D1交可增量的受限探索資料庫；D2交13季主線／資料／品質／排名／取捨漏斗與36季分層；D3交固定9方法及必要2×2、品質與分類控制；D4交可核代理效益、路徑、成本與完整帳前置缺欄。整包研究交付可結案，科學採納仍NOT_ESTABLISHED。缺口是2017–2022Q3寬母體、全市場財務與逐日身份／權益及真正first-seen版本，沒有把這些限制藏成全市場DATA_READY。未自動發布下一張工單或開始新研究家族。


最後驗收：230項本機測試與治理PASS；研究提交`c98ff39587081e2ee10e5b0f63b0bfbeff2f8afe`已推送並讀回，GitHub [CI 44054880143](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/44054880143)的測試／治理步驟均success，[實際回執](CI_RECEIPT.json)。後續收尾commit只保存完成狀態／驗收記錄，不另更改研究程式、資料或結果；本單釋放Writer，2026封存。
