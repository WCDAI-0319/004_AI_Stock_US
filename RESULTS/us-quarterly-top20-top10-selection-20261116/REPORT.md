# 2024–2025 八自然季 Top20→Top10 與固定持有選股比較

**已完成八季合計Top20、研究Top10與同季持有的價格代理計算。未驗證績優、歷史事前能力或可交易完整帳戶績效。** 2026行情未讀。研究結果僅八個反覆曝光的自然季，跨類百分位不是可比未來報酬預測。

## 如何形成名單

ETF與股票各自在當季合格母體按126日報酬標準化百分位，再合併前20，同分ETF優先，無5/5配額。研究Top10僅從合計20挑選：ETF優先，同主題去重，再依可觀察財務混合分優先選股，缺財務者明示僅動能代理；產業及已知ETF曝險去重。Top20入選理由均為類別內動能百分位，**不是已做基本面品質篩查**。品質覆蓋優先、母體改動及去重效果不能混稱品質alpha。完整事前規則見 [PROTOCOL](PROTOCOL.md)。

本單沿前案較寬歷史主檔代理，不退回105股／17ETF；但財務映射仍限舊有98檔來源池，可用者比全部股票少得多。ETF不套公司財報，未知不填零；負FCF仍可觀察。詳見每季分母、CSV成分分數與filed。現有財務覆蓋只支持有條件診斷，不能把其餘新產業叫績優。

主檔較舊、ticker延續／退市／停牌及ETF歷史穿透未認證，調整價的5美元與成交額門檻可能失真；原價與拆併股／分派鏈未知。ARKW與2025 ARKF資格隔離，SOXX及已知不合格資產排除，Closed End Investments類別獨立計數；RGC有資料可在附榜，但不列研究建議。極端動能標待核而非普遍刪除。前案11份SEC HTTP403保持原件未取，不重試。源身份與全部排除分母見 SOURCES.json。

## 主成本季末估值比較

單邊25bps佣金、10bps滑價、既有Section31；每名同10000美元名目、分數股固定持有。下表為季初開盤至季末收盤的**假設清算成本後代理**，費用不是實際成交；下一季首開盤退出另表。缺價完整等權結果UNKNOWN，另附可計子集均值，不將缺價填0。不得把各季平均相乘成全帳戶CAGR；股息稅／FX／富邦實收未知。

|季|Top20等權|單純前10|研究Top10|研究−單純前10|SPY|QQQ|SMH|研究可計/選中|
|---|---:|---:|---:|---:|---:|---:|---:|---|
|2024Q1|-1.58%|-4.85%|7.95%|12.80%|10.35%|8.78%|29.63%|10/10|
|2024Q2|-20.36%|-23.47%|-23.71%|-0.25%|3.50%|7.09%|14.80%|9/9|
|2024Q3|0.13%|-14.76%|-15.65%|-0.89%|4.74%|1.10%|-6.62%|10/10|
|2024Q4|-18.58%|-20.24%|-20.52%|-0.28%|1.84%|4.26%|-1.66%|10/10|
|2025Q1|-44.83%|-43.67%|-35.61%|8.06%|-5.47%|-9.33%|-14.12%|10/10|
|2025Q2|16.06%|11.50%|12.27%|0.77%|10.39%|17.36%|31.27%|10/10|
|2025Q3|-3.68%|-7.43%|-15.84%|-8.41%|7.63%|8.58%|17.08%|10/10|
|2025Q4|1.98%|0.58%|-3.54%|-4.12%|2.41%|2.28%|10.62%|10/10|

## 同財務覆蓋排序比較

ETF加當季可觀察財務股票為共同子池；兩臂完全同母體，以動能或原70/15/15混合分排序，各類標準化再合併。以下**不去重**，隔離排序；去重版本亦保存，不能用主推薦同時改池的差當純品質。

|季|全池股票|有財務股票|共同子池動能前10|混合前10|混合−動能|
|---|---:|---:|---:|---:|---:|
|2024Q1|1783|87|12.43%|7.66%|-4.76%|
|2024Q2|1878|85|3.81%|5.75%|1.94%|
|2024Q3|1873|88|2.18%|-0.53%|-2.71%|
|2024Q4|1896|87|-9.08%|-9.36%|-0.28%|
|2025Q1|1973|87|-14.24%|-9.05%|5.19%|
|2025Q2|1982|84|7.72%|10.56%|2.84%|
|2025Q3|2061|87|27.43%|28.78%|1.36%|
|2025Q4|2130|87|15.61%|7.06%|-8.55%|

## 實算結論與採用／拒絕

研究去重前10相對單純前10，完整季末價格代理可配對 8 季，其中 3 季正增量；算術平均差 0.96%。這個差同時含ETF優先、財務覆蓋優先和去重，不能單稱選股品質因果。
共同財務子池混合排序相對動能，完整季末價格代理可配對 8 季，其中 4 季正增量；平均差 -0.62%。只判本設定的探索結果，不換權重挑勝者；資料偏差與八季樣本不足以認證泛化。

保留這套已固定、可重算的季度菜單作人工研究介面；拒絕把排行榜叫績優認證或將價格代理結果升為正式策略。品質排序與去重若有正值亦只留候選結論，尚不採納為定版；沒有正增量的季與負結果全部列明。原始公司行動驗證不足，對材料疑點標籤不能當正確訓練真值。

### 兩標籤與成本壓力

|口徑|佣金/單邊滑價bps|研究−單純前10 平均差／正增量季|同財務混合−動能 平均差／正增量季|
|---|---|---|---|
|MARK_CLOSE|25/10|0.96%／3/8|-0.62%／4/8|
|MARK_CLOSE|50/10|0.95%／3/8|-0.62%／4/8|
|NEXT_OPEN_EXIT|25/10|1.37%／2/7|0.70%／4/7|
|NEXT_OPEN_EXIT|50/10|1.36%／2/7|0.70%／4/7|

下一季開盤退出、50bps壓力、逐檔分布／正比例／最小最大及對三基準差見 [EFFECTS.csv](EFFECTS.csv)、[LABELS.csv](LABELS.csv)、[RELATIVE.csv](RELATIVE.csv)；2025Q4跨2026退出全部未成熟。季末估值標籤與退出標籤不得混成一條連續策略。

## 2024Q1

截止 20231229；季初開盤 20240102；季末收盤 20240328；下一季開盤 20240401；主檔 20220927。合格ETF 299、股票 1783、財務可觀察股票 87；合計Top20中的ETF 3。TSM：QUALIFIED，個股榜第1067名，ADR/ADS。

### 合計Top20（一列一檔）

|排名|代號|類型|名稱|主題／產業|126日漲幅|動能百分位|財務混合分|20日成交額代理 百萬USD|入／未入Top10原因|
|---:|---|---|---|---|---:|---:|---:|---:|---|
|1|URNM|ETF|Sprott Uranium Miners ETF|URANIUM / UNKNOWN|49.20%|1.0000|UNKNOWN|45.77|ETF優先／同主題去重|
|2|AAOI|STOCK|Applied Optoelectronics Inc|OTHER_UNKNOWN / Telecommunications Equipment|224.16%|1.0000|UNKNOWN|70.64|無財務，僅動能代理補位|
|3|AFRM|STOCK|Affirm Holdings Inc|FINTECH / Payments and Consumer Credit|220.55%|0.9994|UNKNOWN|1209.65|與ETF已知主題重疊|
|4|ALT|STOCK|Altimmune Inc|HEALTH / Biotechnology|218.70%|0.9989|UNKNOWN|164.46|無財務，僅動能代理補位|
|5|EJH|STOCK|E-Home Household Service Holdings Ltd|OTHER_UNKNOWN / Consumer Services: Misc.|182.89%|0.9983|UNKNOWN|11.28|無財務，僅動能代理補位|
|6|RYTM|STOCK|Rhythm Pharmaceuticals Inc|HEALTH / Biotechnology|178.78%|0.9978|UNKNOWN|37.89|個股產業重複|
|7|GCT|STOCK|GigaCloud Technology Inc|OTHER_UNKNOWN / Diversified Retailers|170.64%|0.9972|UNKNOWN|26.55|無財務，僅動能代理補位|
|8|URA|ETF|Global X Uranium ETF|URANIUM / Open End and Miscellaneous Investment Vehicles|35.33%|0.9966|UNKNOWN|62.96|ETF同主題重複|
|9|EYPT|STOCK|EyePoint Pharmaceuticals Inc|HEALTH / Pharmaceuticals|165.63%|0.9966|UNKNOWN|59.63|無財務，僅動能代理補位|
|10|CLSK|STOCK|CleanSpark Inc|TECH / Software|157.11%|0.9961|UNKNOWN|326.25|無財務，僅動能代理補位|
|11|CYTK|STOCK|Cytokinetics Inc|HEALTH / Biotechnology|155.95%|0.9955|UNKNOWN|229.70|個股產業重複|
|12|SRRK|STOCK|Scholar Rock Holding Corp|HEALTH / Biotechnology|149.34%|0.9949|UNKNOWN|26.04|個股產業重複|
|13|COIN|STOCK|COINBASE GLOBAL INC|FINANCIAL / Investment Services|143.07%|0.9944|UNKNOWN|2170.96|無財務，僅動能代理補位|
|14|BBIO|STOCK|BridgeBio Pharma Inc|HEALTH / Biotechnology|134.71%|0.9938|UNKNOWN|75.62|個股產業重複|
|15|ARKF|ETF|ARK Fintech Innovation ETF|FINTECH / UNKNOWN|31.90%|0.9933|UNKNOWN|20.24|ETF優先／同主題去重|
|16|ANF|STOCK|Abercrombie & Fitch Co.|OTHER_UNKNOWN / Apparel Retailers|134.13%|0.9933|UNKNOWN|116.13|無財務，僅動能代理補位|
|17|STTK|STOCK|Shattuck Labs Inc|HEALTH / Biotechnology|128.53%|0.9927|UNKNOWN|26.05|名額已滿|
|18|TDS|STOCK|Telephone and Data Systems, Inc.|OTHER_UNKNOWN / Telecommunications Services|127.58%|0.9921|UNKNOWN|20.61|名額已滿|
|19|IMVT|STOCK|Immunovant Inc|HEALTH / Biotechnology|122.09%|0.9916|UNKNOWN|76.64|名額已滿|
|20|HPP|STOCK|Hudson Pacific Properties, Inc.|OTHER_UNKNOWN / Office REITs|120.62%|0.9910|UNKNOWN|30.37|名額已滿|

### 研究Top10及限制

|序|代號|類型|原合併排名|理由／待核|
|---:|---|---|---:|---|
|1|URNM|ETF|1|ETF優先／同主題去重；調整價量／身分權益及ETF穿透代理未認證；財務N/A|
|2|ARKF|ETF|15|ETF優先／同主題去重；調整價量／身分權益及ETF穿透代理未認證；財務N/A|
|3|AAOI|STOCK|2|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；財務UNKNOWN|
|4|ALT|STOCK|4|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；財務UNKNOWN|
|5|EJH|STOCK|5|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；財務UNKNOWN|
|6|GCT|STOCK|7|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；財務UNKNOWN|
|7|EYPT|STOCK|9|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；財務UNKNOWN|
|8|CLSK|STOCK|10|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；財務UNKNOWN|
|9|COIN|STOCK|13|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；財務UNKNOWN|
|10|ANF|STOCK|16|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；財務UNKNOWN|

本期列 10 檔，不足10依固定去重／資格原因留空；替代順序依Top20榜及已登記的財務／主題順序，並非使用者配置。

使用者當季重心：________　最終固定名單：________

## 2024Q2

截止 20240328；季初開盤 20240401；季末收盤 20240628；下一季開盤 20240701；主檔 20240328。合格ETF 298、股票 1878、財務可觀察股票 85；合計Top20中的ETF 3。TSM：QUALIFIED，個股榜第191名，ADR/ADS。

### 合計Top20（一列一檔）

|排名|代號|類型|名稱|主題／產業|126日漲幅|動能百分位|財務混合分|20日成交額代理 百萬USD|入／未入Top10原因|
|---:|---|---|---|---|---:|---:|---:|---:|---|
|1|ARKF|ETF|ARK Fintech Innovation ETF|FINTECH / UNKNOWN|61.24%|1.0000|UNKNOWN|13.31|ETF優先／同主題去重|
|2|VKTX|STOCK|Viking Therapeutics Inc|HEALTH / Biotechnology|650.92%|1.0000|UNKNOWN|604.72|無財務，僅動能代理補位|
|3|NKTX|STOCK|Nkarta Inc|HEALTH / Biotechnology|539.64%|0.9995|UNKNOWN|14.76|個股產業重複|
|4|ROOT|STOCK|Root Inc|FINANCIAL / Property and Casualty Insurance|538.24%|0.9989|UNKNOWN|43.82|無財務，僅動能代理補位|
|5|CRBP|STOCK|Corbus Pharmaceuticals Holdings Inc|HEALTH / Biotechnology|517.95%|0.9984|UNKNOWN|15.43|個股產業重複|
|6|CLSK|STOCK|CleanSpark Inc|TECH / Software|473.24%|0.9979|UNKNOWN|770.63|無財務，僅動能代理補位|
|7|MSTR|STOCK|MicroStrategy Inc|TECH / Software|440.05%|0.9973|UNKNOWN|5733.46|個股產業重複|
|8|MTC|STOCK|MMtec Inc|FINANCIAL / Investment Services|360.00%|0.9968|UNKNOWN|10.28|無財務，僅動能代理補位|
|9|SMH|ETF|半導體 ETF VanEck Semiconductor ETF|SEMICONDUCTOR / Open End and Miscellaneous Investment Vehicles|59.41%|0.9966|UNKNOWN|2265.15|ETF優先／同主題去重|
|10|CCCC|STOCK|C4 Therapeutics Inc|HEALTH / Biotechnology|351.38%|0.9963|UNKNOWN|25.72|個股產業重複|
|11|BMR|STOCK|Beamr Imaging Ltd|TECH / Software|332.89%|0.9957|UNKNOWN|18.65|個股產業重複|
|12|ALT|STOCK|Altimmune Inc|HEALTH / Biotechnology|303.97%|0.9952|UNKNOWN|47.27|個股產業重複|
|13|SMCI|STOCK|Super Micro Computer Inc|TECH / Computer Hardware|292.18%|0.9947|UNKNOWN|9732.10|無財務，僅動能代理補位|
|14|JANX|STOCK|Janux Therapeutics Inc|HEALTH / Biotechnology|278.01%|0.9941|UNKNOWN|24.61|個股產業重複|
|15|DJT|STOCK|Trump Media & Technology Group Corp|FINANCIAL / Open End and Miscellaneous Investment Vehicles|274.61%|0.9936|UNKNOWN|455.83|無財務，僅動能代理補位|
|16|XHB|ETF|SPDR S&P Homebuilders ETF|CONSUMER / Open End and Miscellaneous Investment Vehicles|47.09%|0.9933|UNKNOWN|252.22|ETF優先／同主題去重|
|17|COIN|STOCK|COINBASE GLOBAL INC|FINANCIAL / Investment Services|270.69%|0.9931|UNKNOWN|3741.48|個股產業重複|
|18|FATE|STOCK|Fate Therapeutics Inc|HEALTH / Biotechnology|249.52%|0.9925|UNKNOWN|20.61|個股產業重複|
|19|STOK|STOCK|Stoke Therapeutics Inc|HEALTH / Biotechnology|246.15%|0.9920|UNKNOWN|28.34|個股產業重複|
|20|IBRX|STOCK|ImmunityBio Inc|HEALTH / Biotechnology|236.68%|0.9915|UNKNOWN|22.83|個股產業重複|

### 研究Top10及限制

|序|代號|類型|原合併排名|理由／待核|
|---:|---|---|---:|---|
|1|ARKF|ETF|1|ETF優先／同主題去重；調整價量／身分權益及ETF穿透代理未認證；財務N/A|
|2|SMH|ETF|9|ETF優先／同主題去重；調整價量／身分權益及ETF穿透代理未認證；財務N/A|
|3|XHB|ETF|16|ETF優先／同主題去重；調整價量／身分權益及ETF穿透代理未認證；財務N/A|
|4|VKTX|STOCK|2|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|5|ROOT|STOCK|4|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|6|CLSK|STOCK|6|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|7|MTC|STOCK|8|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|8|SMCI|STOCK|13|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；財務UNKNOWN|
|9|DJT|STOCK|15|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；財務UNKNOWN|

本期列 9 檔，不足10依固定去重／資格原因留空；替代順序依Top20榜及已登記的財務／主題順序，並非使用者配置。

使用者當季重心：________　最終固定名單：________

## 2024Q3

截止 20240628；季初開盤 20240701；季末收盤 20240930；下一季開盤 20241001；主檔 20240328。合格ETF 302、股票 1873、財務可觀察股票 88；合計Top20中的ETF 3。TSM：QUALIFIED，個股榜第71名，ADR/ADS。

### 合計Top20（一列一檔）

|排名|代號|類型|名稱|主題／產業|126日漲幅|動能百分位|財務混合分|20日成交額代理 百萬USD|入／未入Top10原因|
|---:|---|---|---|---|---:|---:|---:|---:|---|
|1|SMH|ETF|半導體 ETF VanEck Semiconductor ETF|SEMICONDUCTOR / Open End and Miscellaneous Investment Vehicles|48.24%|1.0000|UNKNOWN|2117.37|ETF優先／同主題去重|
|2|WGS|STOCK|GeneDx Holdings Corp|HEALTH / Health Care Services|804.50%|1.0000|UNKNOWN|10.34|無財務，僅動能代理補位|
|3|CRBP|STOCK|Corbus Pharmaceuticals Holdings Inc|HEALTH / Biotechnology|682.20%|0.9995|UNKNOWN|17.20|無財務，僅動能代理補位|
|4|ALAR|STOCK|Alarum Technologies Ltd|TECH / Software|594.01%|0.9989|UNKNOWN|18.84|無財務，僅動能代理補位|
|5|ROOT|STOCK|Root Inc|FINANCIAL / Property and Casualty Insurance|381.44%|0.9984|UNKNOWN|17.51|無財務，僅動能代理補位|
|6|BMR|STOCK|Beamr Imaging Ltd|TECH / Software|335.04%|0.9979|UNKNOWN|17.16|個股產業重複|
|7|NXL|STOCK|Nexalin Technology Inc|HEALTH / Medical Equipment|333.33%|0.9973|UNKNOWN|15.24|無財務，僅動能代理補位|
|8|JANX|STOCK|Janux Therapeutics Inc|HEALTH / Biotechnology|285.37%|0.9968|UNKNOWN|42.86|個股產業重複|
|9|SPMO|ETF|Invesco S&P 500® Momentum ETF|US_BROAD / UNKNOWN|33.58%|0.9967|UNKNOWN|44.35|ETF優先／同主題去重|
|10|DAVE|STOCK|Dave Inc|FINANCIAL / Banks|256.47%|0.9963|UNKNOWN|11.87|無財務，僅動能代理補位|
|11|SMR|STOCK|NuScale Power Corporation|UTILITIES / Conventional Electricity|243.82%|0.9957|UNKNOWN|56.28|無財務，僅動能代理補位|
|12|ARQT|STOCK|Arcutis Biotherapeutics Inc|HEALTH / Biotechnology|207.95%|0.9952|UNKNOWN|26.06|個股產業重複|
|13|VITL|STOCK|Vital Farms Inc|OTHER_UNKNOWN / Farming, Fishing, Ranching and Plantations|202.13%|0.9947|UNKNOWN|36.50|無財務，僅動能代理補位|
|14|EBS|STOCK|Emergent BioSolutions Inc.|HEALTH / Pharmaceuticals|184.17%|0.9941|UNKNOWN|16.30|名額已滿|
|15|SMMT|STOCK|Summit Therapeutics Inc|HEALTH / Pharmaceuticals|182.61%|0.9936|UNKNOWN|50.08|名額已滿|
|16|SOXQ|ETF|Invesco PHLX Semiconductor ETF|SEMICONDUCTOR / UNKNOWN|30.09%|0.9934|UNKNOWN|16.55|ETF同主題重複|
|17|SMCI|STOCK|Super Micro Computer Inc|TECH / Computer Hardware|177.75%|0.9931|UNKNOWN|5973.95|名額已滿|
|18|VKTX|STOCK|Viking Therapeutics Inc|HEALTH / Biotechnology|169.91%|0.9925|UNKNOWN|240.79|名額已滿|
|19|SG|STOCK|Sweetgreen, Inc.|OTHER_UNKNOWN / Restaurants and Bars|164.62%|0.9920|UNKNOWN|80.63|名額已滿|
|20|DYN|STOCK|Dyne Therapeutics Inc|HEALTH / Biotechnology|158.72%|0.9915|UNKNOWN|40.37|名額已滿|

### 研究Top10及限制

|序|代號|類型|原合併排名|理由／待核|
|---:|---|---|---:|---|
|1|SMH|ETF|1|ETF優先／同主題去重；調整價量／身分權益及ETF穿透代理未認證；財務N/A|
|2|SPMO|ETF|9|ETF優先／同主題去重；調整價量／身分權益及ETF穿透代理未認證；財務N/A|
|3|WGS|STOCK|2|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|4|CRBP|STOCK|3|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|5|ALAR|STOCK|4|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|6|ROOT|STOCK|5|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|7|NXL|STOCK|7|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|8|DAVE|STOCK|10|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；財務UNKNOWN|
|9|SMR|STOCK|11|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；財務UNKNOWN|
|10|VITL|STOCK|13|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；財務UNKNOWN|

本期列 10 檔，不足10依固定去重／資格原因留空；替代順序依Top20榜及已登記的財務／主題順序，並非使用者配置。

使用者當季重心：________　最終固定名單：________

## 2024Q4

截止 20240930；季初開盤 20241001；季末收盤 20241231；下一季開盤 20250102；主檔 20240328。合格ETF 308、股票 1896、財務可觀察股票 87；合計Top20中的ETF 3。TSM：QUALIFIED，個股榜第437名，ADR/ADS。

### 合計Top20（一列一檔）

|排名|代號|類型|名稱|主題／產業|126日漲幅|動能百分位|財務混合分|20日成交額代理 百萬USD|入／未入Top10原因|
|---:|---|---|---|---|---:|---:|---:|---:|---|
|1|EZA|ETF|iShares MSCI South Africa ETF|UNKNOWN / Open End and Miscellaneous Investment Vehicles|31.18%|1.0000|UNKNOWN|10.69|主題未知，不能當分散|
|2|LASE|STOCK|Laser Photonics Corporation|TECH / Electronic Components|1065.00%|1.0000|UNKNOWN|29.04|無財務，僅動能代理補位|
|3|ASTS|STOCK|AST SpaceMobile Inc|OTHER_UNKNOWN / Telecommunications Equipment|894.30%|0.9995|UNKNOWN|498.52|無財務，僅動能代理補位|
|4|DUO|STOCK|Fangdd Network Group Ltd|TECH / Consumer Digital Services|590.58%|0.9989|UNKNOWN|50.39|無財務，僅動能代理補位|
|5|TIL|STOCK|Instil Bio Inc|HEALTH / Biotechnology|537.50%|0.9984|UNKNOWN|39.43|無財務，僅動能代理補位|
|6|SMMT|STOCK|Summit Therapeutics Inc|HEALTH / Pharmaceuticals|450.25%|0.9979|UNKNOWN|264.26|無財務，僅動能代理補位|
|7|LUMN|STOCK|Lumen Technologies, Inc.|OTHER_UNKNOWN / Telecommunications Services|386.30%|0.9974|UNKNOWN|131.09|無財務，僅動能代理補位|
|8|WGS|STOCK|GeneDx Holdings Corp|HEALTH / Health Care Services|369.99%|0.9968|UNKNOWN|15.69|無財務，僅動能代理補位|
|9|FXI|ETF|iShares China Large-Cap ETF|REGIONAL / Open End and Miscellaneous Investment Vehicles|30.66%|0.9967|UNKNOWN|1515.75|ETF優先／同主題去重|
|10|EBS|STOCK|Emergent BioSolutions Inc.|HEALTH / Pharmaceuticals|263.04%|0.9963|UNKNOWN|16.04|個股產業重複|
|11|HROW|STOCK|Harrow Inc|HEALTH / Pharmaceuticals|251.25%|0.9958|UNKNOWN|15.10|個股產業重複|
|12|CORZ|STOCK|Core Scientific Inc|TECH / Computer Services|235.98%|0.9953|UNKNOWN|128.43|無財務，僅動能代理補位|
|13|UXIN|STOCK|Uxin Limited|OTHER_UNKNOWN / Specialty Retailers|221.05%|0.9947|UNKNOWN|23.40|名額已滿|
|14|ADMA|STOCK|ADMA Biologics Inc|HEALTH / Biotechnology|205.66%|0.9942|UNKNOWN|140.04|名額已滿|
|15|CDNA|STOCK|CareDx Inc|HEALTH / Medical Services|202.57%|0.9937|UNKNOWN|21.20|名額已滿|
|16|SILJ|ETF|Amplify Junior Silver Miners ETF|SILVER_MINERS / UNKNOWN|27.37%|0.9935|UNKNOWN|29.32|ETF優先／同主題去重|
|17|GDS|STOCK|GDS Holdings Limited|TECH / Computer Services|191.85%|0.9931|UNKNOWN|36.22|名額已滿|
|18|ZETA|STOCK|Zeta Global Holdings Corp.|TECH / Software|175.95%|0.9926|UNKNOWN|104.27|名額已滿|
|19|INSM|STOCK|Insmed Inc|HEALTH / Biotechnology|173.20%|0.9921|UNKNOWN|137.43|名額已滿|
|20|NVAX|STOCK|Novavax Inc|HEALTH / Biotechnology|171.61%|0.9916|UNKNOWN|80.45|名額已滿|

### 研究Top10及限制

|序|代號|類型|原合併排名|理由／待核|
|---:|---|---|---:|---|
|1|FXI|ETF|9|ETF優先／同主題去重；調整價量／身分權益及ETF穿透代理未認證；財務N/A|
|2|SILJ|ETF|16|ETF優先／同主題去重；調整價量／身分權益及ETF穿透代理未認證；財務N/A|
|3|LASE|STOCK|2|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|4|ASTS|STOCK|3|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|5|DUO|STOCK|4|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|6|TIL|STOCK|5|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|7|SMMT|STOCK|6|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|8|LUMN|STOCK|7|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|9|WGS|STOCK|8|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|10|CORZ|STOCK|12|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；財務UNKNOWN|

本期列 10 檔，不足10依固定去重／資格原因留空；替代順序依Top20榜及已登記的財務／主題順序，並非使用者配置。

使用者當季重心：________　最終固定名單：________

## 2025Q1

截止 20241231；季初開盤 20250102；季末收盤 20250331；下一季開盤 20250401；主檔 20241203。合格ETF 332、股票 1973、財務可觀察股票 87；合計Top20中的ETF 3。TSM：QUALIFIED，個股榜第869名，ADR/ADS。

### 合計Top20（一列一檔）

|排名|代號|類型|名稱|主題／產業|126日漲幅|動能百分位|財務混合分|20日成交額代理 百萬USD|入／未入Top10原因|
|---:|---|---|---|---|---:|---:|---:|---:|---|
|1|ARGT|ETF|Global X MSCI Argentina ETF|REGIONAL / Open End and Miscellaneous Investment Vehicles|51.57%|1.0000|UNKNOWN|36.06|ETF優先／同主題去重|
|2|QUBT|STOCK|Quantum Computing Inc|TECH / Software|3467.58%|1.0000|UNKNOWN|996.93|與ETF已知主題重疊|
|3|RGTI|STOCK|Rigetti Computing Inc|TECH / Computer Services|1507.84%|0.9995|UNKNOWN|1770.55|與ETF已知主題重疊|
|4|RCAT|STOCK|Red Cat Holdings Inc|OTHER_UNKNOWN / Recreational Products|998.29%|0.9990|UNKNOWN|138.67|無財務，僅動能代理補位|
|5|LAES|STOCK|SEALSQ Corp|TECH / Software|763.52%|0.9985|UNKNOWN|338.98|與ETF已知主題重疊|
|6|PDYN|STOCK|Palladyne AI Corp|INDUSTRIAL / Machinery: Specialty|712.58%|0.9980|UNKNOWN|108.53|無財務，僅動能代理補位|
|7|QBTS|STOCK|D-Wave Quantum Inc.|TECH / Computer Services|656.76%|0.9975|UNKNOWN|651.39|與ETF已知主題重疊|
|8|JETS|ETF|U.S. Global Jets ETF|AIRLINES / Open End and Miscellaneous Investment Vehicles|30.27%|0.9970|UNKNOWN|37.96|ETF優先／同主題去重|
|9|SERV|STOCK|Serve Robotics Inc|OTHER_UNKNOWN / Consumer Services: Misc.|641.76%|0.9970|UNKNOWN|161.80|無財務，僅動能代理補位|
|10|QMCO|STOCK|Quantum Corp|TECH / Computer Hardware|591.28%|0.9965|UNKNOWN|187.88|與ETF已知主題重疊|
|11|IONQ|STOCK|IonQ, Inc.|TECH / Computer Services|485.01%|0.9959|UNKNOWN|1025.85|與ETF已知主題重疊|
|12|SRRK|STOCK|Scholar Rock Holding Corp|HEALTH / Biotechnology|466.45%|0.9954|UNKNOWN|41.81|無財務，僅動能代理補位|
|13|RKLB|STOCK|Rocket Lab USA Inc|INDUSTRIAL / Aerospace|452.49%|0.9949|UNKNOWN|445.95|無財務，僅動能代理補位|
|14|ARQQ|STOCK|Arqit Quantum Inc|TECH / Computer Services|414.44%|0.9944|UNKNOWN|41.63|與ETF已知主題重疊|
|15|ARKK|ETF|ARK Innovation ETF|TECH / Open End and Miscellaneous Investment Vehicles|26.66%|0.9940|UNKNOWN|564.31|ETF優先／同主題去重|
|16|SOUN|STOCK|SoundHound AI Inc|TECH / Software|403.55%|0.9939|UNKNOWN|1956.20|與ETF已知主題重疊|
|17|LUMN|STOCK|Lumen Technologies, Inc.|OTHER_UNKNOWN / Telecommunications Services|396.26%|0.9934|UNKNOWN|80.97|無財務，僅動能代理補位|
|18|AMPG|STOCK|AmpliTech Group Inc|INDUSTRIAL / Professional Business Support Services|389.52%|0.9929|UNKNOWN|56.91|無財務，僅動能代理補位|
|19|LUNR|STOCK|Intuitive Machines Inc|INDUSTRIAL / Aerospace|370.47%|0.9924|UNKNOWN|242.31|名額已滿|
|20|AAOI|STOCK|Applied Optoelectronics Inc|OTHER_UNKNOWN / Telecommunications Equipment|366.58%|0.9919|UNKNOWN|136.99|名額已滿|

### 研究Top10及限制

|序|代號|類型|原合併排名|理由／待核|
|---:|---|---|---:|---|
|1|ARGT|ETF|1|ETF優先／同主題去重；調整價量／身分權益及ETF穿透代理未認證；財務N/A|
|2|JETS|ETF|8|ETF優先／同主題去重；調整價量／身分權益及ETF穿透代理未認證；財務N/A|
|3|ARKK|ETF|15|ETF優先／同主題去重；調整價量／身分權益及ETF穿透代理未認證；財務N/A|
|4|RCAT|STOCK|4|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|5|PDYN|STOCK|6|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|6|SERV|STOCK|9|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|7|SRRK|STOCK|12|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|8|RKLB|STOCK|13|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|9|LUMN|STOCK|17|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|10|AMPG|STOCK|18|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|

本期列 10 檔，不足10依固定去重／資格原因留空；替代順序依Top20榜及已登記的財務／主題順序，並非使用者配置。

使用者當季重心：________　最終固定名單：________

## 2025Q2

截止 20250331；季初開盤 20250401；季末收盤 20250630；下一季開盤 20250701；主檔 20241203。合格ETF 364、股票 1982、財務可觀察股票 84；合計Top20中的ETF 3。TSM：QUALIFIED，個股榜第1239名，ADR/ADS。

### 合計Top20（一列一檔）

|排名|代號|類型|名稱|主題／產業|126日漲幅|動能百分位|財務混合分|20日成交額代理 百萬USD|入／未入Top10原因|
|---:|---|---|---|---|---:|---:|---:|---:|---|
|1|SHLD|ETF|Global X Defense Tech ETF|DEFENSE / UNKNOWN|26.07%|1.0000|UNKNOWN|31.87|ETF優先／同主題去重|
|2|QUBT|STOCK|Quantum Computing Inc|TECH / Software|1102.47%|1.0000|UNKNOWN|193.25|無財務，僅動能代理補位|
|3|RGTI|STOCK|Rigetti Computing Inc|TECH / Computer Services|917.86%|0.9995|UNKNOWN|550.31|無財務，僅動能代理補位|
|4|JYD|STOCK|Jayud Global Logistics Ltd|INDUSTRIAL / Transportation Services|843.56%|0.9990|UNKNOWN|15.55|無財務，僅動能代理補位|
|5|QBTS|STOCK|D-Wave Quantum Inc.|TECH / Computer Services|675.43%|0.9985|UNKNOWN|771.27|個股產業重複|
|6|KC|STOCK|Kingsoft Cloud Holdings Limited|TECH / Computer Services|414.70%|0.9980|UNKNOWN|66.50|個股產業重複|
|7|MLGO|STOCK|MicroAlgo Inc|TECH / Computer Services|407.32%|0.9975|UNKNOWN|448.97|個股產業重複|
|8|MLPX|ETF|Global X MLP & Energy Infrastructure ETF|ENERGY / Open End and Miscellaneous Investment Vehicles|21.34%|0.9972|UNKNOWN|31.25|ETF優先／同主題去重|
|9|LX|STOCK|LexinFintech Holdings Ltd|FINANCIAL / Consumer Lending|392.20%|0.9970|UNKNOWN|49.45|無財務，僅動能代理補位|
|10|PRCH|STOCK|Porch Group Inc|FINANCIAL / Property and Casualty Insurance|370.32%|0.9965|UNKNOWN|17.60|無財務，僅動能代理補位|
|11|QMCO|STOCK|Quantum Corp|TECH / Computer Hardware|341.10%|0.9960|UNKNOWN|35.40|無財務，僅動能代理補位|
|12|SRRK|STOCK|Scholar Rock Holding Corp|HEALTH / Biotechnology|271.68%|0.9955|UNKNOWN|38.58|無財務，僅動能代理補位|
|13|ROOT|STOCK|Root Inc|FINANCIAL / Property and Casualty Insurance|241.37%|0.9950|UNKNOWN|119.59|名額已滿|
|14|ARGT|ETF|Global X MSCI Argentina ETF|REGIONAL / Open End and Miscellaneous Investment Vehicles|20.27%|0.9945|UNKNOWN|29.79|ETF優先／同主題去重|
|15|PDYN|STOCK|Palladyne AI Corp|INDUSTRIAL / Machinery: Specialty|226.67%|0.9944|UNKNOWN|11.00|名額已滿|
|16|HSAI|STOCK|Hesai Group|INDUSTRIAL / Electronic Equipment: Gauges and Meters|216.92%|0.9939|UNKNOWN|123.27|名額已滿|
|17|CRNC|STOCK|Cerence Inc|TECH / Software|194.78%|0.9934|UNKNOWN|12.04|名額已滿|
|18|IONQ|STOCK|IonQ, Inc.|TECH / Computer Services|173.82%|0.9929|UNKNOWN|510.35|名額已滿|
|19|LTBR|STOCK|Lightbridge Corp|INDUSTRIAL / Engineering and Contracting Services|166.43%|0.9924|UNKNOWN|13.06|名額已滿|
|20|CORT|STOCK|Corcept Therapeutics Inc|HEALTH / Pharmaceuticals|163.91%|0.9919|UNKNOWN|138.44|名額已滿|

### 研究Top10及限制

|序|代號|類型|原合併排名|理由／待核|
|---:|---|---|---:|---|
|1|SHLD|ETF|1|ETF優先／同主題去重；調整價量／身分權益及ETF穿透代理未認證；財務N/A|
|2|MLPX|ETF|8|ETF優先／同主題去重；調整價量／身分權益及ETF穿透代理未認證；財務N/A|
|3|ARGT|ETF|14|ETF優先／同主題去重；調整價量／身分權益及ETF穿透代理未認證；財務N/A|
|4|QUBT|STOCK|2|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|5|RGTI|STOCK|3|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|6|JYD|STOCK|4|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|7|LX|STOCK|9|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|8|PRCH|STOCK|10|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|9|QMCO|STOCK|11|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|10|SRRK|STOCK|12|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；財務UNKNOWN|

本期列 10 檔，不足10依固定去重／資格原因留空；替代順序依Top20榜及已登記的財務／主題順序，並非使用者配置。

使用者當季重心：________　最終固定名單：________

## 2025Q3

截止 20250630；季初開盤 20250701；季末收盤 20250930；下一季開盤 20251001；主檔 20241203。合格ETF 315、股票 2061、財務可觀察股票 87；合計Top20中的ETF 3。TSM：QUALIFIED，個股榜第686名，ADR/ADS。

### 合計Top20（一列一檔）

|排名|代號|類型|名稱|主題／產業|126日漲幅|動能百分位|財務混合分|20日成交額代理 百萬USD|入／未入Top10原因|
|---:|---|---|---|---|---:|---:|---:|---:|---|
|1|SHLD|ETF|Global X Defense Tech ETF|DEFENSE / UNKNOWN|58.94%|1.0000|UNKNOWN|80.74|ETF優先／同主題去重|
|2|RGC|STOCK|Regencell Bioscience Holding Ltd|HEALTH / Biotechnology|12417.26%|1.0000|UNKNOWN|57.00|拆股調整待核|
|3|AEVA|STOCK|Aeva Technologies, Inc.|SEMICONDUCTOR / Semiconductors|741.65%|0.9995|UNKNOWN|67.85|無財務，僅動能代理補位|
|4|ASST|STOCK|Asset Entities Inc|TECH / Consumer Digital Services|741.37%|0.9990|UNKNOWN|17.82|無財務，僅動能代理補位|
|5|TMC|STOCK|TMC the metals company Inc|OTHER_UNKNOWN / General Mining|650.77%|0.9985|UNKNOWN|74.63|無財務，僅動能代理補位|
|6|TDUP|STOCK|ThredUp Inc|OTHER_UNKNOWN / Apparel Retailers|438.85%|0.9981|UNKNOWN|20.49|無財務，僅動能代理補位|
|7|SEZL|STOCK|Sezzle Inc|FINTECH / Payments and Consumer Credit|320.54%|0.9976|UNKNOWN|148.84|無財務，僅動能代理補位|
|8|NUTX|STOCK|Nutex Health Inc|HEALTH / Healthcare Providers|290.62%|0.9971|UNKNOWN|23.58|無財務，僅動能代理補位|
|9|GDXJ|ETF|VanEck Junior Gold Miners ETF|GOLD_MINERS / Open End and Miscellaneous Investment Vehicles|56.21%|0.9968|UNKNOWN|320.56|ETF優先／同主題去重|
|10|APPS|STOCK|Digital Turbine Inc|TECH / Software|231.46%|0.9966|UNKNOWN|69.37|無財務，僅動能代理補位|
|11|NEON|STOCK|Neonode Inc|TECH / Computer Hardware|207.23%|0.9961|UNKNOWN|12.10|無財務，僅動能代理補位|
|12|FUBO|STOCK|fuboTV Inc.|OTHER_UNKNOWN / Cable Television Services|183.82%|0.9956|UNKNOWN|37.69|名額已滿|
|13|DAVE|STOCK|Dave Inc|FINANCIAL / Banks|177.60%|0.9951|UNKNOWN|107.31|名額已滿|
|14|LFMD|STOCK|LifeMD Inc|HEALTH / Health Care Services|177.39%|0.9947|UNKNOWN|28.39|名額已滿|
|15|GRPN|STOCK|Groupon Inc|TECH / Consumer Digital Services|176.45%|0.9942|UNKNOWN|58.07|名額已滿|
|16|GRAL|STOCK|GRAIL Inc|HEALTH / Biotechnology|173.37%|0.9937|UNKNOWN|68.72|名額已滿|
|17|RING|ETF|iShares MSCI Global Gold Miners ETF|GOLD_MINERS / UNKNOWN|54.53%|0.9936|UNKNOWN|14.13|ETF同主題重複|
|18|TSSI|STOCK|TSS Inc|INDUSTRIAL / Professional Business Support Services|167.44%|0.9932|UNKNOWN|69.98|名額已滿|
|19|LTBR|STOCK|Lightbridge Corp|INDUSTRIAL / Engineering and Contracting Services|161.13%|0.9927|UNKNOWN|28.04|名額已滿|
|20|OKLO|STOCK|Oklo Inc.|UTILITIES / Conventional Electricity|137.15%|0.9922|UNKNOWN|1334.45|名額已滿|

### 研究Top10及限制

|序|代號|類型|原合併排名|理由／待核|
|---:|---|---|---:|---|
|1|SHLD|ETF|1|ETF優先／同主題去重；調整價量／身分權益及ETF穿透代理未認證；財務N/A|
|2|GDXJ|ETF|9|ETF優先／同主題去重；調整價量／身分權益及ETF穿透代理未認證；財務N/A|
|3|AEVA|STOCK|3|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|4|ASST|STOCK|4|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|5|TMC|STOCK|5|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|6|TDUP|STOCK|6|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|7|SEZL|STOCK|7|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|8|NUTX|STOCK|8|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；財務UNKNOWN|
|9|APPS|STOCK|10|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；財務UNKNOWN|
|10|NEON|STOCK|11|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；財務UNKNOWN|

本期列 10 檔，不足10依固定去重／資格原因留空；替代順序依Top20榜及已登記的財務／主題順序，並非使用者配置。

使用者當季重心：________　最終固定名單：________

## 2025Q4

截止 20250930；季初開盤 20251001；季末收盤 20251231；下一季開盤 UNKNOWN（2026封存）；主檔 20241203。合格ETF 329、股票 2130、財務可觀察股票 87；合計Top20中的ETF 3。TSM：QUALIFIED，個股榜第288名，ADR/ADS。

### 合計Top20（一列一檔）

|排名|代號|類型|名稱|主題／產業|126日漲幅|動能百分位|財務混合分|20日成交額代理 百萬USD|入／未入Top10原因|
|---:|---|---|---|---|---:|---:|---:|---:|---|
|1|URA|ETF|Global X Uranium ETF|URANIUM / Open End and Miscellaneous Investment Vehicles|107.98%|1.0000|UNKNOWN|213.32|ETF優先／同主題去重|
|2|ZEPP|STOCK|Zepp Health Corporation|OTHER_UNKNOWN / Consumer Electronics|1446.62%|1.0000|UNKNOWN|16.98|無財務，僅動能代理補位|
|3|ABVX|STOCK|ABIVAX Societe Anonyme|HEALTH / Biotechnology|1258.40%|0.9995|UNKNOWN|90.14|無財務，僅動能代理補位|
|4|SOGP|STOCK|Sound Group Inc|OTHER_UNKNOWN / Entertainment|756.82%|0.9991|UNKNOWN|29.95|無財務，僅動能代理補位|
|5|NEGG|STOCK|Newegg Commerce Inc|TECH / Consumer Digital Services|714.56%|0.9986|UNKNOWN|102.95|無財務，僅動能代理補位|
|6|OPEN|STOCK|Opendoor Technologies Inc|OTHER_UNKNOWN / Real Estate Holding and Development|681.37%|0.9981|UNKNOWN|3105.56|無財務，僅動能代理補位|
|7|IREN|STOCK|IREN Limited|TECH / Computer Services|670.61%|0.9977|UNKNOWN|1460.51|無財務，僅動能代理補位|
|8|ONDS|STOCK|Ondas Holdings Inc|OTHER_UNKNOWN / Consumer Electronics|621.50%|0.9972|UNKNOWN|321.43|個股產業重複|
|9|SILJ|ETF|Amplify Junior Silver Miners ETF|SILVER_MINERS / UNKNOWN|90.51%|0.9970|UNKNOWN|157.90|ETF優先／同主題去重|
|10|TNGX|STOCK|Tango Therapeutics Inc|HEALTH / Biotechnology|513.14%|0.9967|UNKNOWN|20.09|個股產業重複|
|11|KOD|STOCK|Kodiak Sciences Inc|HEALTH / Biotechnology|483.60%|0.9962|UNKNOWN|14.47|個股產業重複|
|12|NKTR|STOCK|Nektar Therapeutics|HEALTH / Biotechnology|457.84%|0.9958|UNKNOWN|76.50|個股產業重複|
|13|QURE|STOCK|UniQure NV|HEALTH / Biotechnology|450.66%|0.9953|UNKNOWN|297.99|個股產業重複|
|14|CIFR|STOCK|Cipher Mining Inc|TECH / Computer Services|447.39%|0.9948|UNKNOWN|577.77|個股產業重複|
|15|JMIA|STOCK|Jumia Technologies AG|TECH / Consumer Digital Services|440.00%|0.9944|UNKNOWN|39.38|個股產業重複|
|16|SLVP|ETF|iShares MSCI Global Silver and Metals Miners ETF|INTERNATIONAL / Open End and Miscellaneous Investment Vehicles|83.04%|0.9939|UNKNOWN|11.64|ETF優先／同主題去重|
|17|NBIS|STOCK|Nebius Group N V|TECH / Consumer Digital Services|431.83%|0.9939|UNKNOWN|2198.94|個股產業重複|
|18|OKLO|STOCK|Oklo Inc.|UTILITIES / Conventional Electricity|416.09%|0.9934|UNKNOWN|2567.89|無財務，僅動能代理補位|
|19|BETR|STOCK|Better Home & Finance Holding Co|FINANCIAL / Mortgage Finance|414.34%|0.9930|UNKNOWN|73.64|名額已滿|
|20|CELC|STOCK|Celcuity Inc|HEALTH / Biotechnology|388.63%|0.9925|UNKNOWN|46.59|名額已滿|

### 研究Top10及限制

|序|代號|類型|原合併排名|理由／待核|
|---:|---|---|---:|---|
|1|URA|ETF|1|ETF優先／同主題去重；調整價量／身分權益及ETF穿透代理未認證；財務N/A|
|2|SILJ|ETF|9|ETF優先／同主題去重；調整價量／身分權益及ETF穿透代理未認證；財務N/A|
|3|SLVP|ETF|16|ETF優先／同主題去重；調整價量／身分權益及ETF穿透代理未認證；財務N/A|
|4|ZEPP|STOCK|2|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|5|ABVX|STOCK|3|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|6|SOGP|STOCK|4|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|7|NEGG|STOCK|5|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|8|OPEN|STOCK|6|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|9|IREN|STOCK|7|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|
|10|OKLO|STOCK|18|無財務，僅動能代理補位；調整價量／身分權益及ETF穿透代理未認證；過去動能>=300%，異常待核；財務UNKNOWN|

本期列 10 檔，不足10依固定去重／資格原因留空；替代順序依Top20榜及已登記的財務／主題順序，並非使用者配置。

使用者當季重心：________　最終固定名單：________

## 檔案與限制

[TOP20](TOP20.csv)、[TOP10](TOP10.csv)同schema，含分數組成與申報時點；[各類前20附表](ASSET_TOP20.csv)、[全部比較方法名單](METHOD_SELECTIONS.csv)、[舊半年表對照](PREVIOUS_MENU_COMPARISON.csv)。舊表兩類各20、新表合計20；Q2/Q4截止不同，不將差異全稱方法效果。

2017–2023不擴充研究，2024–2025也是多次曝光歷史；事後回選名單不是歷史事前選股。原則、資料／代碼hash與排除計數見 [SOURCES](SOURCES.json)及 [PROTOCOL](PROTOCOL.md)。完整每日PIT、原價、退市生命週期、權益、ETF穿透和實收成本不足，所有數字只為研究代理。
