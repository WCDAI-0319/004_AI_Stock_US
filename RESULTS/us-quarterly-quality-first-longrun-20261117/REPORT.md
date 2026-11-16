# 品質先行季度選股：兩輪研究結果

**已完成兩輪：新版寬池八季、歷史受限母體36季，以及同母體資格／排序／去重交叉。所有數字為固定持有價格代理，不是已認證績優或連續帳戶CAGR。** 主方法事前固定Q1（正FCF）→原126日同尺度動能→合計Top20→去重Top10，未用結果改權重。

## 入口改變與採用判斷

財務hash與歷史CIK映射由98檔擴至105檔，新增ADP、AVGO、BR、FTV、LDOS、PAYX、XRX；來源均復用既有原件及2020身分，不重試403。原55個候選檔名中只有上述7檔完成映射，其餘48檔未准入。新版每季先入品質池，未知財務股票不再用動能補滿。ETF沿獨立股票型資格，無公司財務不扣分。主排序改共同126日報酬，不再由兩類分母百分位決定約3個ETF名額；沒有5/5或半導體保送配額。

「品質」限本單事前固定的正FCF及增長敏感度，並非全面基本面評鑑。申報嚴格早於截止且150日內，同accession可比營收／現金流；期間是原解析器最新可比報告期（可能為YTD），沒有偷稱TTM。金融業或幣別／CAPEX不明不猜值。原件與歷史身分仍屬有限代理，不可推廣至全市場。

|季|價量股票|財務可觀察|正FCF|正FCF且成長|ETF|主Top10數|
|---|---:|---:|---:|---:|---:|---:|
|2024Q1|1783|93|70|49|299|10|
|2024Q2|1878|91|64|43|298|10|
|2024Q3|1873|94|57|36|302|8|
|2024Q4|1896|93|67|46|308|9|
|2025Q1|1973|93|65|46|332|10|
|2025Q2|1982|89|66|48|364|9|
|2025Q3|2061|93|58|39|315|10|
|2025Q4|2130|92|66|48|329|9|

## 相對QQQ與SMH：是否改善

主成本單邊佣金25bps、滑價10bps及原Section31。下列為季初開盤至季末假設清算的成本後代理，非實際交易；未知權益不能因有數值便當已驗標籤。

|季|新版主Top10|舊版Top10|QQQ|SMH|ETF-only|
|---|---:|---:|---:|---:|---:|
|2024Q1|8.43%|7.95%|8.78%|29.63%|9.95%|
|2024Q2|-1.98%|-23.71%|7.09%|14.80%|-0.88%|
|2024Q3|5.62%|-15.65%|1.10%|-6.62%|-2.48%|
|2024Q4|-6.34%|-20.52%|4.26%|-1.66%|-10.17%|
|2025Q1|-14.88%|-35.61%|-9.33%|-14.12%|-9.06%|
|2025Q2|8.20%|12.27%|17.36%|31.27%|10.11%|
|2025Q3|19.41%|-15.84%|8.58%|17.08%|20.30%|
|2025Q4|5.86%|-3.54%|2.28%|10.62%|7.43%|

主方法相對QQQ：中位差 -2.95%；正增量 3/8；最差差 -10.60%。

主方法相對SMH：中位差 -4.72%；正增量 2/8；最差差 -23.07%。

主方法相對ETF_M1_DEDUP：中位差 -1.31%；正增量 2/8；最差差 -5.81%。

新版相對舊版同時改品質入口、共同排序尺度、覆蓋與名單，不能把全部差額稱品質alpha。以中位差、正增量季與最差差衡量，八季不足以認證穩定勝QQQ／SMH；保留研究介面與資料資格，但本包不採納任何候選為正式策略。ETF-only同樣如實列，不假設較低風險。

## 母體×排序×去重及成本

|比較|季末25/10|下季開盤25/10|季末50/10|
|---|---|---|---|
|品質入口|中位差 -0.82%；正增量 3/8；最差差 -5.35%|中位差 0.00%；正增量 3/7；最差差 -5.42%|中位差 -0.82%；正增量 3/8；最差差 -5.32%|
|同品質池排序|中位差 -2.66%；正增量 3/8；最差差 -11.96%|中位差 -2.01%；正增量 3/7；最差差 -12.38%|中位差 -2.65%；正增量 3/8；最差差 -11.90%|
|同形成法去重|中位差 -3.16%；正增量 3/8；最差差 -8.02%|中位差 -2.42%；正增量 3/7；最差差 -8.59%|中位差 -3.14%；正增量 3/8；最差差 -7.98%|
|成長資格敏感度|中位差 -0.66%；正增量 1/8；最差差 -1.94%|中位差 -1.27%；正增量 1/7；最差差 -1.96%|中位差 -0.66%；正增量 1/8；最差差 -1.93%|

數值交叉見 [CONTRASTS](CONTRASTS.csv)、[INTERACTIONS](INTERACTIONS.csv)；方法全部名單見METHOD_SELECTIONS。品質篩選改變可投資集合，本配對隔離的是已觀察財務集合內的門檻效果，不消除財務覆蓋偏誤。未挑全期最佳改主表，10個假說全部保留；第二輪無新增參數。

## 第二輪：2017–2025歷史共同子池

只用原105股歷史啟用時鐘加SPY/QQQ/SMH，2016暖機、2020新增不提前入池；此母體含舊完整行情覆蓋篩選的事後偏誤，ETF只有三基準，非新版寬池的九年績效，不與八季合成。財務資格、信號參數、成本和兩退出口徑一致；舊池產業只保留三產業群代理，去重比新版細產業粗，因此不是完整相同分類規則的外推。

|期間|相對QQQ|相對SMH|
|---|---|---|
|2017–2021|中位差 -3.85%；正增量 8/20；最差差 -19.82%|中位差 -3.17%；正增量 6/20；最差差 -21.04%|
|2022–2025|中位差 -1.98%；正增量 6/16；最差差 -18.10%|中位差 -4.74%；正增量 7/16；最差差 -32.02%|
|2017–2025|中位差 -3.57%；正增量 14/36；最差差 -19.82%|中位差 -4.15%；正增量 13/36；最差差 -32.02%|

逐年中位數／正增量／最差差見TIME_ROBUSTNESS，名義標的與主題集中度見CONCENTRATION（未穿透ETF，不能當真實經濟曝險）；下一季開盤／成本結果見LONGRUN_EFFECTS，分母見LONGRUN_COUNTS，逐季名單見LONGRUN_SELECTIONS。所有期間已曝光，時間診斷不是新OOS。長期原始股份口徑仍不足，EXC/CEG、GE/GEHC/GEV及NVDA拆股未完成法定股數與現金權益核帳；無法誠實建立本方案整股USD100000連續帳。故拒絕將每名10000美元分數股標籤拼成CAGR；具體阻塞另存LONGRUN_SOURCES。

## 八季使用者研究菜單

### 2024Q1

截止20231229、入場20240102、季末20240328、下一季退出20240401。

|排名|代號|類型|名稱|產業／主題|126日分數|FCF率|品質理由／推薦狀態|
|---:|---|---|---|---|---:|---:|---|
|1|URNM|ETF|Sprott Uranium Miners ETF|UNKNOWN／URANIUM|49.20%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|2|URA|ETF|Global X Uranium ETF|Open End and Miscellaneous Investment Vehicles／URANIUM|35.33%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|3|ARKF|ETF|ARK Fintech Innovation ETF|UNKNOWN／FINTECH|31.90%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|4|KRE|ETF|SPDR S&P Regional Banking ETF|Open End and Miscellaneous Investment Vehicles／FINANCIAL|30.58%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|5|KBE|ETF|SPDR S&P Bank ETF|Open End and Miscellaneous Investment Vehicles／FINANCIAL|30.03%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|6|AVGO|STOCK|Broadcom Inc|Semiconductors／SEMICONDUCTOR|29.98%|49.23%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|7|AMD|STOCK|Advanced Micro Devices Inc|Semiconductors／SEMICONDUCTOR|29.41%|5.32%|申報可觀察且正FCF；未入：個股產業重複|
|8|IAT|ETF|iShares U.S. Regional Banks ETF|Open End and Miscellaneous Investment Vehicles／FINANCIAL|26.87%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|9|XRX|STOCK|Xerox Holdings Corp|Electronic Office Equipment／TECH|26.75%|5.39%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|10|MSOS|ETF|AdvisorShares Pure US Cannabis ETF|UNKNOWN／HEALTH|26.53%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|11|BA|STOCK|The Boeing Company|Aerospace／INDUSTRIAL|23.44%|2.66%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|12|LDOS|STOCK|Leidos Holdings, Inc.|Computer Services／TECH|23.23%|6.43%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|13|GD|STOCK|General Dynamics Corporation|Defense／INDUSTRIAL|22.17%|9.52%|申報可觀察且正FCF；未入：10名額已滿|
|14|CTAS|STOCK|Cintas Corp|Industrial Suppliers／INDUSTRIAL|21.88%|9.83%|申報可觀察且正FCF；未入：10名額已滿|
|15|PCAR|STOCK|PACCAR Inc|Commercial Vehicles and Parts／INDUSTRIAL|21.43%|9.62%|申報可觀察且正FCF；未入：10名額已滿|
|16|UNP|STOCK|Union Pacific Corporation|Railroads／INDUSTRIAL|21.42%|18.94%|申報可觀察且正FCF；未入：10名額已滿|
|17|CAT|STOCK|Caterpillar Inc.|Machinery: Construction and Handling／INDUSTRIAL|21.39%|15.65%|申報可觀察且正FCF；未入：10名額已滿|
|18|ETN|STOCK|Eaton Corporation plc|Diversified Industrials／INDUSTRIAL|20.71%|10.52%|申報可觀察且正FCF；未入：10名額已滿|
|19|SMIN|ETF|iShares MSCI India Small-Cap ETF|Open End and Miscellaneous Investment Vehicles／REGIONAL|20.52%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|20|XHB|ETF|SPDR S&P Homebuilders ETF|Open End and Miscellaneous Investment Vehicles／CONSUMER|19.65%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|

研究Top10：

|序|代號|類型|理由|
|---:|---|---|---|
|1|URNM|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|2|ARKF|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|3|KRE|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|4|MSOS|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|5|SMIN|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|6|XHB|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|7|AVGO|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|8|XRX|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|9|BA|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|10|LDOS|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|

不足10不以未知股票補滿。未入Top10：依Top20及固定ETF優先、主題／產業去重順序；不是使用者權重。主題不同仍不等於歷史持股不重疊。使用者重心：________　最終名單：________

### 2024Q2

截止20240328、入場20240401、季末20240628、下一季退出20240701。

|排名|代號|類型|名稱|產業／主題|126日分數|FCF率|品質理由／推薦狀態|
|---:|---|---|---|---|---:|---:|---|
|1|NVDA|STOCK|NVIDIA Corporation|Semiconductors／SEMICONDUCTOR|112.79%|44.35%|申報可觀察且正FCF；未入：與已選ETF同主題|
|2|AMD|STOCK|Advanced Micro Devices Inc|Semiconductors／SEMICONDUCTOR|84.04%|4.94%|申報可觀察且正FCF；未入：與已選ETF同主題|
|3|AVGO|STOCK|Broadcom Inc|Semiconductors／SEMICONDUCTOR|63.71%|39.24%|申報可觀察且正FCF；未入：與已選ETF同主題|
|4|URI|STOCK|United Rentals, Inc.|Commercial Vehicle-Equipment Leasing／INDUSTRIAL|62.55%|24.74%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|5|ARKF|ETF|ARK Fintech Innovation ETF|UNKNOWN／FINTECH|61.24%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|6|SMH|ETF|VanEck Semiconductor ETF|Open End and Miscellaneous Investment Vehicles／SEMICONDUCTOR|59.41%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|7|GE|STOCK|General Electric Company|Diversified Industrials／INDUSTRIAL|58.37%|5.27%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|8|AMAT|STOCK|Applied Materials Inc|Production Technology Equipment／TECH|53.28%|31.25%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|9|PCAR|STOCK|PACCAR Inc|Commercial Vehicles and Parts／INDUSTRIAL|51.86%|9.95%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|10|TDG|STOCK|TransDigm Group Incorporated|Aerospace／INDUSTRIAL|49.90%|33.54%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|11|MAS|STOCK|Masco Corporation|Building Materials: Other／INDUSTRIAL|49.58%|14.69%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|12|EFX|STOCK|Equifax Inc.|Professional Business Support Services／INDUSTRIAL|48.53%|9.79%|申報可觀察且正FCF；未入：10名額已滿|
|13|XHB|ETF|SPDR S&P Homebuilders ETF|Open End and Miscellaneous Investment Vehicles／CONSUMER|47.09%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|14|ETN|STOCK|Eaton Corporation plc|Diversified Industrials／INDUSTRIAL|46.91%|12.36%|申報可觀察且正FCF；未入：10名額已滿|
|15|SOXQ|ETF|Invesco PHLX Semiconductor ETF|UNKNOWN／SEMICONDUCTOR|46.23%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|16|GWW|STOCK|W.W. Grainger, Inc.|Industrial Suppliers／INDUSTRIAL|45.94%|9.62%|申報可觀察且正FCF；未入：10名額已滿|
|17|XMMO|ETF|Invesco S&P MidCap Momentum ETF|UNKNOWN／US_BROAD|45.12%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|18|HII|STOCK|Huntington Ingalls Industries, Inc.|Defense／INDUSTRIAL|44.88%|5.92%|申報可觀察且正FCF；未入：10名額已滿|
|19|XYL|STOCK|Xylem Inc.|Electronic Equipment: Pollution Control／INDUSTRIAL|44.00%|7.69%|申報可觀察且正FCF；未入：10名額已滿|
|20|CTAS|STOCK|Cintas Corp|Industrial Suppliers／INDUSTRIAL|43.49%|11.21%|申報可觀察且正FCF；未入：10名額已滿|

研究Top10：

|序|代號|類型|理由|
|---:|---|---|---|
|1|ARKF|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|2|SMH|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|3|XHB|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|4|XMMO|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|5|URI|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|6|GE|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|7|AMAT|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|8|PCAR|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|9|TDG|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|10|MAS|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|

不足10不以未知股票補滿。未入Top10：依Top20及固定ETF優先、主題／產業去重順序；不是使用者權重。主題不同仍不等於歷史持股不重疊。使用者重心：________　最終名單：________

### 2024Q3

截止20240628、入場20240701、季末20240930、下一季退出20241001。

|排名|代號|類型|名稱|產業／主題|126日分數|FCF率|品質理由／推薦狀態|
|---:|---|---|---|---|---:|---:|---|
|1|NVDA|STOCK|NVIDIA Corporation|Semiconductors／SEMICONDUCTOR|150.02%|57.50%|申報可觀察且正FCF；未入：與已選ETF同主題|
|2|GE|STOCK|General Electric Company|Diversified Industrials／INDUSTRIAL|55.65%|3.56%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|3|NRG|STOCK|NRG Energy, Inc.|Conventional Electricity／UTILITIES|54.02%|2.68%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|4|SMH|ETF|VanEck Semiconductor ETF|Open End and Miscellaneous Investment Vehicles／SEMICONDUCTOR|48.24%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|5|AMAT|STOCK|Applied Materials Inc|Production Technology Equipment／TECH|44.22%|24.20%|申報可觀察且正FCF；未入：與已選ETF同主題|
|6|AVGO|STOCK|Broadcom Inc|Semiconductors／SEMICONDUCTOR|43.63%|37.39%|申報可觀察且正FCF；未入：與已選ETF同主題|
|7|LDOS|STOCK|Leidos Holdings, Inc.|Computer Services／TECH|36.06%|1.16%|申報可觀察且正FCF；未入：與已選ETF同主題|
|8|SPMO|ETF|Invesco S&P 500® Momentum ETF|UNKNOWN／US_BROAD|33.58%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|9|ETN|STOCK|Eaton Corporation plc|Diversified Industrials／INDUSTRIAL|31.00%|4.91%|申報可觀察且正FCF；未入：個股產業重複|
|10|SOXQ|ETF|Invesco PHLX Semiconductor ETF|UNKNOWN／SEMICONDUCTOR|30.09%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|11|DXJ|ETF|WisdomTree Japan Hedged Equity Fund|Open End and Miscellaneous Investment Vehicles／REGIONAL|29.94%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|12|TDG|STOCK|TransDigm Group Incorporated|Aerospace／INDUSTRIAL|26.75%|21.06%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|13|XMMO|ETF|Invesco S&P MidCap Momentum ETF|UNKNOWN／US_BROAD|26.44%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|14|IGM|ETF|iShares Expanded Tech Sector ETF|Open End and Miscellaneous Investment Vehicles／TECH|25.72%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|15|WAB|STOCK|Wabtec|Railroad Equipment／INDUSTRIAL|24.64%|12.13%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|16|MTUM|ETF|iShares MSCI USA Momentum Factor ETF|Open End and Miscellaneous Investment Vehicles／US_BROAD|23.86%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|17|SPYG|ETF|SPDR Portfolio S&P 500 Growth ETF|Open End and Miscellaneous Investment Vehicles／US_BROAD|23.08%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|18|IVW|ETF|iShares S&P 500 Growth ETF|Open End and Miscellaneous Investment Vehicles／US_BROAD|22.96%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|19|VOOG|ETF|Vanguard S&P 500 Growth ETF|Open End and Miscellaneous Investment Vehicles／US_BROAD|22.92%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|20|JGRO|ETF|JPMorgan Active Growth ETF|UNKNOWN／US_BROAD|22.47%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|

研究Top10：

|序|代號|類型|理由|
|---:|---|---|---|
|1|SMH|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|2|SPMO|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|3|DXJ|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|4|IGM|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|5|GE|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|6|NRG|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|7|TDG|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|8|WAB|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|

不足10不以未知股票補滿。未入Top10：依Top20及固定ETF優先、主題／產業去重順序；不是使用者權重。主題不同仍不等於歷史持股不重疊。使用者重心：________　最終名單：________

### 2024Q4

截止20240930、入場20241001、季末20241231、下一季退出20250102。

|排名|代號|類型|名稱|產業／主題|126日分數|FCF率|品質理由／推薦狀態|
|---:|---|---|---|---|---:|---:|---|
|1|CHRW|STOCK|C.H. Robinson Worldwide Inc.|Trucking／INDUSTRIAL|52.47%|1.32%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|2|MMM|STOCK|3M Company|Diversified Industrials／INDUSTRIAL|47.20%|9.32%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|3|GE|STOCK|General Electric Company|Diversified Industrials／INDUSTRIAL|35.41%|7.79%|申報可觀察且正FCF；未入：個股產業重複|
|4|NVDA|STOCK|NVIDIA Corporation|Semiconductors／SEMICONDUCTOR|34.41%|50.79%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|5|NRG|STOCK|NRG Energy, Inc.|Conventional Electricity／UTILITIES|31.30%|8.30%|申報可觀察且正FCF；未入：與已選ETF同主題|
|6|EZA|ETF|iShares MSCI South Africa ETF|Open End and Miscellaneous Investment Vehicles／UNKNOWN|31.18%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題未知|
|7|LMT|STOCK|Lockheed Martin Corporation|Defense／INDUSTRIAL|30.70%|7.82%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|8|FXI|ETF|iShares China Large-Cap ETF|Open End and Miscellaneous Investment Vehicles／REGIONAL|30.66%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|9|SO|STOCK|The Southern Company|Conventional Electricity／UTILITIES|29.06%|0.79%|申報可觀察且正FCF；未入：與已選ETF同主題|
|10|AVGO|STOCK|Broadcom Inc|Semiconductors／SEMICONDUCTOR|28.58%|37.13%|申報可觀察且正FCF；未入：個股產業重複|
|11|ETR|STOCK|Entergy Corporation|Conventional Electricity／UTILITIES|28.23%|23.90%|申報可觀察且正FCF；未入：與已選ETF同主題|
|12|SILJ|ETF|Amplify Junior Silver Miners ETF|UNKNOWN／SILVER_MINERS|27.37%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|13|KWEB|ETF|KraneShares CSI China Internet ETF|Open End and Miscellaneous Investment Vehicles／TECH|26.75%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|14|MCHI|ETF|iShares MSCI China ETF|Open End and Miscellaneous Investment Vehicles／UNKNOWN|26.63%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題未知|
|15|REZ|ETF|iShares Residential and Multisector Real Estate ETF|Open End and Miscellaneous Investment Vehicles／UNKNOWN|26.43%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題未知|
|16|CQQQ|ETF|Invesco China Technology ETF|UNKNOWN／TECH|26.26%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|17|WAB|STOCK|Wabtec|Railroad Equipment／INDUSTRIAL|25.79%|9.57%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|18|EWM|ETF|iShares MSCI Malaysia ETF|Open End and Miscellaneous Investment Vehicles／UNKNOWN|25.67%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題未知|
|19|XLU|ETF|The Utilities Select Sector SPDR Fund|Open End and Miscellaneous Investment Vehicles／UTILITIES|25.65%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|20|LDOS|STOCK|Leidos Holdings, Inc.|Computer Services／TECH|25.62%|4.93%|申報可觀察且正FCF；未入：與已選ETF同主題|

研究Top10：

|序|代號|類型|理由|
|---:|---|---|---|
|1|FXI|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|2|SILJ|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|3|KWEB|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|4|XLU|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|5|CHRW|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|6|MMM|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|7|NVDA|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|8|LMT|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|9|WAB|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|

不足10不以未知股票補滿。未入Top10：依Top20及固定ETF優先、主題／產業去重順序；不是使用者權重。主題不同仍不等於歷史持股不重疊。使用者重心：________　最終名單：________

### 2025Q1

截止20241231、入場20250102、季末20250331、下一季退出20250401。

|排名|代號|類型|名稱|產業／主題|126日分數|FCF率|品質理由／推薦狀態|
|---:|---|---|---|---|---:|---:|---|
|1|UAL|STOCK|United Airlines Holdings Inc|Airlines／OTHER_UNKNOWN|101.45%|7.74%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|2|AAL|STOCK|American Airlines Group Inc|Airlines／OTHER_UNKNOWN|57.74%|4.05%|申報可觀察且正FCF；未入：個股產業重複|
|3|ARGT|ETF|Global X MSCI Argentina ETF|Open End and Miscellaneous Investment Vehicles／REGIONAL|51.57%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|4|AVGO|STOCK|Broadcom Inc|Semiconductors／SEMICONDUCTOR|40.71%|37.64%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|5|PNR|STOCK|Pentair plc|Electronic Equipment: Pollution Control／INDUSTRIAL|35.36%|20.21%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|6|DAL|STOCK|Delta Air Lines, Inc.|Airlines／OTHER_UNKNOWN|30.36%|4.99%|申報可觀察且正FCF；未入：個股產業重複|
|7|JETS|ETF|U.S. Global Jets ETF|Open End and Miscellaneous Investment Vehicles／AIRLINES|30.27%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|8|PWR|STOCK|Quanta Services, Inc.|Engineering and Contracting Services／INDUSTRIAL|27.59%|5.33%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|9|ARKK|ETF|ARK Innovation ETF|Open End and Miscellaneous Investment Vehicles／TECH|26.66%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|10|PH|STOCK|Parker-Hannifin Corporation|Diversified Industrials／INDUSTRIAL|25.35%|13.23%|申報可觀察且正FCF；未入：10名額已滿|
|11|KCE|ETF|SPDR S&P Capital Markets ETF|Open End and Miscellaneous Investment Vehicles／FINANCIAL|25.16%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|12|KRE|ETF|SPDR S&P Regional Banking ETF|Open End and Miscellaneous Investment Vehicles／FINANCIAL|23.69%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|13|SKYY|ETF|First Trust Cloud Computing ETF|Open End and Miscellaneous Investment Vehicles／TECH|23.27%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|14|WEC|STOCK|WEC Energy Group, Inc.|Multi-Utilities／UTILITIES|22.69%|11.01%|申報可觀察且正FCF；未入：10名額已滿|
|15|WAB|STOCK|Wabtec|Railroad Equipment／INDUSTRIAL|22.22%|12.66%|申報可觀察且正FCF；未入：10名額已滿|
|16|FLS|STOCK|Flowserve Corporation|Electronic Equipment: Control and Filter／INDUSTRIAL|21.99%|5.20%|申報可觀察且正FCF；未入：10名額已滿|
|17|IAT|ETF|iShares U.S. Regional Banks ETF|Open End and Miscellaneous Investment Vehicles／FINANCIAL|21.98%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|18|CHRW|STOCK|C.H. Robinson Worldwide Inc.|Trucking／INDUSTRIAL|21.37%|1.63%|申報可觀察且正FCF；未入：10名額已滿|
|19|MLPX|ETF|Global X MLP & Energy Infrastructure ETF|Open End and Miscellaneous Investment Vehicles／ENERGY|20.93%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|20|XLY|ETF|The Consumer Discretionary Select Sector SPDR Fund|Open End and Miscellaneous Investment Vehicles／CONSUMER|20.72%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|

研究Top10：

|序|代號|類型|理由|
|---:|---|---|---|
|1|ARGT|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|2|JETS|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|3|ARKK|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|4|KCE|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|5|MLPX|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|6|XLY|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|7|UAL|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|8|AVGO|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|9|PNR|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|10|PWR|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|

不足10不以未知股票補滿。未入Top10：依Top20及固定ETF優先、主題／產業去重順序；不是使用者權重。主題不同仍不等於歷史持股不重疊。使用者重心：________　最終名單：________

### 2025Q2

截止20250331、入場20250401、季末20250630、下一季退出20250701。

|排名|代號|類型|名稱|產業／主題|126日分數|FCF率|品質理由／推薦狀態|
|---:|---|---|---|---|---:|---:|---|
|1|SHLD|ETF|Global X Defense Tech ETF|UNKNOWN／DEFENSE|26.07%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|2|MLPX|ETF|Global X MLP & Energy Infrastructure ETF|Open End and Miscellaneous Investment Vehicles／ENERGY|21.34%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|3|RSG|STOCK|Republic Services, Inc.|Waste and Disposal Services／UTILITIES|21.31%|12.98%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|4|ARGT|ETF|Global X MSCI Argentina ETF|Open End and Miscellaneous Investment Vehicles／REGIONAL|20.27%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|5|PAYX|STOCK|Paychex Inc.|Professional Business Support Services／INDUSTRIAL|17.55%|35.40%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|6|UAL|STOCK|United Airlines Holdings Inc|Airlines／OTHER_UNKNOWN|17.33%|6.71%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|7|EPOL|ETF|iShares MSCI Poland ETF|Open End and Miscellaneous Investment Vehicles／REGIONAL|16.88%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|8|CQQQ|ETF|Invesco China Technology ETF|UNKNOWN／TECH|16.31%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|9|EUFN|ETF|iShares MSCI Europe Financials ETF|Open End and Miscellaneous Investment Vehicles／FINANCIAL|16.18%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|10|BR|STOCK|Broadridge Financial Solutions, Inc.|Investment Services／FINANCIAL|15.38%|3.14%|申報可觀察且正FCF；未入：與已選ETF同主題|
|11|GDXJ|ETF|VanEck Junior Gold Miners ETF|Open End and Miscellaneous Investment Vehicles／GOLD_MINERS|14.62%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|12|FXI|ETF|iShares China Large-Cap ETF|Open End and Miscellaneous Investment Vehicles／REGIONAL|13.96%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|13|WM|STOCK|Waste Management, Inc.|Waste and Disposal Services／UTILITIES|13.54%|9.79%|申報可觀察且正FCF；未入：個股產業重複|
|14|VRSK|STOCK|Verisk Analytics Inc|Professional Business Support Services／INDUSTRIAL|12.64%|31.93%|申報可觀察且正FCF；未入：個股產業重複|
|15|GDX|ETF|VanEck Gold Miners ETF|Open End and Miscellaneous Investment Vehicles／GOLD_MINERS|11.69%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|16|RING|ETF|iShares MSCI Global Gold Miners ETF|UNKNOWN／GOLD_MINERS|11.45%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|17|XLE|ETF|The Energy Select Sector SPDR Fund|Open End and Miscellaneous Investment Vehicles／ENERGY|11.14%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|18|IYE|ETF|iShares U.S. Energy ETF|Open End and Miscellaneous Investment Vehicles／ENERGY|10.76%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|19|MCHI|ETF|iShares MSCI China ETF|Open End and Miscellaneous Investment Vehicles／UNKNOWN|10.66%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題未知|
|20|FENY|ETF|Fidelity MSCI Energy Index ETF|Open End and Miscellaneous Investment Vehicles／ENERGY|10.64%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|

研究Top10：

|序|代號|類型|理由|
|---:|---|---|---|
|1|SHLD|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|2|MLPX|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|3|ARGT|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|4|CQQQ|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|5|EUFN|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|6|GDXJ|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|7|RSG|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|8|PAYX|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|9|UAL|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|

不足10不以未知股票補滿。未入Top10：依Top20及固定ETF優先、主題／產業去重順序；不是使用者權重。主題不同仍不等於歷史持股不重疊。使用者重心：________　最終名單：________

### 2025Q3

截止20250630、入場20250701、季末20250930、下一季退出20251001。

|排名|代號|類型|名稱|產業／主題|126日分數|FCF率|品質理由／推薦狀態|
|---:|---|---|---|---|---:|---:|---|
|1|NRG|STOCK|NRG Energy, Inc.|Conventional Electricity／UTILITIES|74.05%|7.52%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|2|SHLD|ETF|Global X Defense Tech ETF|UNKNOWN／DEFENSE|58.94%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|3|GDXJ|ETF|VanEck Junior Gold Miners ETF|Open End and Miscellaneous Investment Vehicles／GOLD_MINERS|56.21%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|4|RING|ETF|iShares MSCI Global Gold Miners ETF|UNKNOWN／GOLD_MINERS|54.53%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|5|EPOL|ETF|iShares MSCI Poland ETF|Open End and Miscellaneous Investment Vehicles／REGIONAL|54.03%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|6|GDX|ETF|VanEck Gold Miners ETF|Open End and Miscellaneous Investment Vehicles／GOLD_MINERS|51.29%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|7|GE|STOCK|GE Aerospace|Aerospace／INDUSTRIAL|50.62%|13.10%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|8|SIL|ETF|Global X Silver Miners ETF|Open End and Miscellaneous Investment Vehicles／SILVER_MINERS|45.78%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|9|SILJ|ETF|Amplify Junior Silver Miners ETF|UNKNOWN／SILVER_MINERS|44.82%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|10|EWP|ETF|iShares MSCI Spain ETF|Open End and Miscellaneous Investment Vehicles／REGIONAL|43.45%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|11|URA|ETF|Global X Uranium ETF|Open End and Miscellaneous Investment Vehicles／URANIUM|41.96%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|12|EUFN|ETF|iShares MSCI Europe Financials ETF|Open End and Miscellaneous Investment Vehicles／FINANCIAL|38.98%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|13|MU|STOCK|Micron Technology Inc.|Semiconductors／SEMICONDUCTOR|38.41%|6.12%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|14|EWY|ETF|iShares MSCI South Korea ETF|Open End and Miscellaneous Investment Vehicles／REGIONAL|36.18%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|15|EWI|ETF|iShares MSCI Italy ETF|UNKNOWN／REGIONAL|35.78%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|16|EWG|ETF|iShares MSCI Germany ETF|Open End and Miscellaneous Investment Vehicles／REGIONAL|33.17%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|17|JCI|STOCK|Johnson Controls International plc|Electronic Equipment: Control and Filter／INDUSTRIAL|31.47%|5.31%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|18|IDV|ETF|iShares International Select Dividend ETF|Open End and Miscellaneous Investment Vehicles／REGIONAL|29.63%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|19|EWZ|ETF|iShares MSCI Brazil ETF|Open End and Miscellaneous Investment Vehicles／REGIONAL|29.12%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|20|ECH|ETF|iShares MSCI Chile ETF|Open End and Miscellaneous Investment Vehicles／REGIONAL|27.85%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|

研究Top10：

|序|代號|類型|理由|
|---:|---|---|---|
|1|SHLD|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|2|GDXJ|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|3|EPOL|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|4|SIL|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|5|URA|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|6|EUFN|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|7|NRG|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|8|GE|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|9|MU|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|10|JCI|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|

不足10不以未知股票補滿。未入Top10：依Top20及固定ETF優先、主題／產業去重順序；不是使用者權重。主題不同仍不等於歷史持股不重疊。使用者重心：________　最終名單：________

### 2025Q4

截止20250930、入場20251001、季末20251231、下一季退出UNKNOWN（2026封存）。

|排名|代號|類型|名稱|產業／主題|126日分數|FCF率|品質理由／推薦狀態|
|---:|---|---|---|---|---:|---:|---|
|1|URA|ETF|Global X Uranium ETF|Open End and Miscellaneous Investment Vehicles／URANIUM|107.98%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|2|AVGO|STOCK|Broadcom Inc|Semiconductors／SEMICONDUCTOR|97.84%|42.40%|申報可觀察且正FCF；未入：與已選ETF同主題|
|3|MU|STOCK|Micron Technology Inc.|Semiconductors／SEMICONDUCTOR|92.75%|6.12%|申報可觀察且正FCF；未入：與已選ETF同主題|
|4|SILJ|ETF|Amplify Junior Silver Miners ETF|UNKNOWN／SILVER_MINERS|90.51%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|5|SLVP|ETF|iShares MSCI Global Silver and Metals Miners ETF|Open End and Miscellaneous Investment Vehicles／INTERNATIONAL|83.04%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|6|SIL|ETF|Global X Silver Miners ETF|Open End and Miscellaneous Investment Vehicles／SILVER_MINERS|81.87%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|7|ARKK|ETF|ARK Innovation ETF|Open End and Miscellaneous Investment Vehicles／TECH|81.38%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|8|CHAT|ETF|Roundhill Generative AI & Technology ETF|UNKNOWN／TECH|76.47%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|9|GDXJ|ETF|VanEck Junior Gold Miners ETF|Open End and Miscellaneous Investment Vehicles／GOLD_MINERS|73.13%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|10|NVDA|STOCK|NVIDIA Corporation|Semiconductors／SEMICONDUCTOR|72.18%|43.67%|申報可觀察且正FCF；未入：與已選ETF同主題|
|11|NRG|STOCK|NRG Energy, Inc.|Conventional Electricity／UTILITIES|70.78%|4.69%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|12|RING|ETF|iShares MSCI Global Gold Miners ETF|UNKNOWN／GOLD_MINERS|69.58%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|13|ARKQ|ETF|ARK Autonomous Technology & Robotics ETF|Open End and Miscellaneous Investment Vehicles／TECH|68.37%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|14|XME|ETF|SPDR S&P Metals & Mining ETF|Open End and Miscellaneous Investment Vehicles／MATERIALS|66.86%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|15|GDX|ETF|VanEck Gold Miners ETF|Open End and Miscellaneous Investment Vehicles／GOLD_MINERS|66.20%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|16|PWR|STOCK|Quanta Services, Inc.|Engineering and Contracting Services／INDUSTRIAL|63.15%|2.04%|申報可觀察且正FCF；入選：正FCF資格、順位及產業去重|
|17|XSD|ETF|SPDR S&P Semiconductor ETF|Open End and Miscellaneous Investment Vehicles／SEMICONDUCTOR|59.20%|UNKNOWN|ETF獨立股票型資格；入選：ETF獨立資格、順位及主題去重|
|18|AMD|STOCK|Advanced Micro Devices Inc|Semiconductors／SEMICONDUCTOR|57.48%|16.24%|申報可觀察且正FCF；未入：與已選ETF同主題|
|19|BAI|ETF|iShares A.I. Innovation and Tech Active ETF|UNKNOWN／TECH|56.08%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|
|20|SMH|ETF|VanEck Semiconductor ETF|Open End and Miscellaneous Investment Vehicles／SEMICONDUCTOR|54.33%|UNKNOWN|ETF獨立股票型資格；未入：ETF主題重複|

研究Top10：

|序|代號|類型|理由|
|---:|---|---|---|
|1|URA|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|2|SILJ|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|3|SLVP|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|4|ARKK|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|5|GDXJ|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|6|XME|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|7|XSD|ETF|ETF獨立資格；依已固定順位與去重，不代表使用者名單|
|8|NRG|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|
|9|PWR|STOCK|正FCF率、申報早於截止且150日內；依已固定順位與去重，不代表使用者名單|

不足10不以未知股票補滿。未入Top10：依Top20及固定ETF優先、主題／產業去重順序；不是使用者權重。主題不同仍不等於歷史持股不重疊。使用者重心：________　最終名單：________

## 資料限制與驗收

[ELIGIBILITY](ELIGIBILITY.csv)列每季價量合格者的可觀察／品質／UNKNOWN；價量前的主檔及排除分母在SOURCES。AI/半導體含TSM與SOXX逐季理由見AI_SEMICONDUCTOR_REASONS；無資料不強迫納入已知贏家。ARKW、2025 ARKF、RGC及其他極端拆股原限制承接；不因漲幅高而普遍剔除。申報／名錄／調整價仍不能代替完整當日證券生命週期或原始權益。

主方法各季固定初始等權、不季中重平衡的每日收盤價格路徑回撤見HOLDING_DRAWDOWN；此為未含完整權益與實收成本的調整價路徑，不是全帳回撤。

本包已完成預定兩輪、十方法、八季主表及36季受限診斷；拒絕穩定績效或績優認證，保留可核研究結果與所有負值。不自動下一輪掃參。2026未輸入，2025Q4跨年退出UNKNOWN；正式策略／排程／LIVE未變。
