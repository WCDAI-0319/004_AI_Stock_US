# 2024–2025 四期 ETF 與個股歷史排名

這是四個歷史截面的**模型候選清單與事後模擬帳戶**，不是使用者當時已選的名單，也不是現在的買入建議。2017–2025 已曝光，2026 未讀入計算。ETF 與個股採不同既有模型，不應將分數跨模型直接比較。

三組原模型排名：ETF_L_Q 為17檔股票ETF池中通過資格、200日趨勢及126個交易日正報酬的季度排名，選前2；ETF分數從凍結代理價重建，並逐期核對原帳既存排名及已選分數。STOCK_ABSOLUTE63 為歷史半導體／工業／公用事業105股池，資格通過後以前63個交易日正報酬排序，最多選1股；STOCK_QUALITY63 另要求決策日前150日內可比、營收非負成長及正自由現金流率。兩個股票分數直接取已保存帳本。它們都是季度策略，這裡只擷取半年第一個交易日。

每格依序為 ticker、來源中的歷史名稱、類別、模型分數；前10列的序號加粗。**選**＝該模型的目標選入；**買／賣**＝當日有模擬成交；**持**＝當日交易後仍持有。選不等於成交，也不保證全部成交。持有與成交是事後觀察，並非決策時可知。原ETF策略可能選到未成交標的；模型最多各選2檔ETF或1檔衛星，並非選10檔。持倉單位為調整價模型股數，不是使用者券商股數。完整含持股數、未成及拒單見 [逐筆明細](ACTUAL_POSITIONS_ORDERS.csv)。

QQQ 是既有代理，與使用者偏好的 QQQM 不是同一證券。這些原模型的研究結果均未達正式升階資格。這裡的排序是歷史動能，不是未來報酬預測或對現有持倉的建議。

## 2024-H1｜截止 2023-12-29，決策 2024-01-02

ETF 池17檔、原模型可排名 15 檔；105股池中未篩選模型可排名 82 檔、財務篩選模型 41 檔。若不到20，全部列出；其餘不補成虛構排名。

|排名|ETF 原 L_Q 模型|個股原 63 日模型|個股原 63 日＋財務模型|
|---:|---|---|---|
|**1**|SMH · VanEck Semiconductor ETF · 半導體 · +15.55% 選|AMD · Advanced Micro Devices, Inc. · 半導體 · +43.37% 選/買/持|BA · Boeing Co. · 工業 · +35.99% 選/買/持|
|**2**|XLF · Financial Select Sector SPDR · 金融 · +12.59% 選/買/持|INTC · Intel Corp. · 半導體 · +41.81%|EFX · Equifax, Inc. · 工業 · +35.25%|
|**3**|XLC · Communication Services Select Sector SPDR · 通訊服務 · +12.20% 賣|BA · Boeing Co. · 工業 · +35.99%|HII · Huntington Ingalls Industries, Inc. · 工業 · +27.61%|
|**4**|QQQ · Invesco QQQ Trust · Nasdaq-100／成長 · +11.30% 賣|NRG · NRG Energy, Inc. · 公用事業 · +35.43%|XYL · Xylem, Inc. · 工業 · +26.04%|
|**5**|XLK · Technology Select Sector SPDR · 科技 · +11.19%|EFX · Equifax, Inc. · 工業 · +35.25%|CTAS · Cintas Corp.. (a) · 工業 · +25.60%|
|**6**|XLRE · Real Estate Select Sector SPDR · 不動產 · +8.27%|URI · United Rentals, Inc. (b) · 工業 · +29.42%|AOS · AO Smith Corp. · 工業 · +25.25%|
|**7**|IWM · iShares Russell 2000 ETF · 美國小型股 · +8.08%|AES · AES Corp. · 公用事業 · +28.07%|TDG · TransDigm Group, Inc. (b) · 工業 · +24.39%|
|**8**|SPY · SPDR S&P 500 ETF · 美國大型股 · +8.04%|HII · Huntington Ingalls Industries, Inc. · 工業 · +27.61%|ALLE · Allegion PLC · 工業 · +22.05%|
|**9**|XLI · Industrial Select Sector SPDR · 工業 · +7.23%|XYL · Xylem, Inc. · 工業 · +26.04%|LHX · L3Harris Technologies, Inc. · 工業 · +21.70%|
|**10**|XLY · Consumer Discretionary Select Sector SPDR · 非必需消費 · +5.68%|MAS · Masco Corp. · 工業 · +25.95%|GWW · W.W. Grainger, Inc. · 工業 · +20.07%|
|11|EFA · iShares MSCI EAFE ETF · 已開發市場 · +5.23%|MU · Micron Technology, Inc. (a) · 半導體 · +25.82%|WAB · Wabtec Corp. · 工業 · +19.59%|
|12|XLE · Energy Select Sector SPDR · 能源 · +5.05%|CTAS · Cintas Corp.. (a) · 工業 · +25.60%|FAST · Fastenal Co. · 工業 · +19.26%|
|13|XLB · Materials Select Sector SPDR · 原物料 · +4.44%|AOS · AO Smith Corp. · 工業 · +25.25%|PCAR · PACCAR, Inc. · 工業 · +19.10%|
|14|XLV · Health Care Select Sector SPDR · 醫療保健 · +3.63%|TDG · TransDigm Group, Inc. (b) · 工業 · +24.39%|PH · Parker-Hannifin Corp. · 工業 · +18.70%|
|15|EEM · iShares MSCI Emerging Markets ETF · 新興市場 · +3.57%|ALLE · Allegion PLC · 工業 · +22.05%|GD · General Dynamics Corp. · 工業 · +18.23%|
|16|—|LHX · L3Harris Technologies, Inc. · 工業 · +21.70%|WM · Waste Management, Inc. · 工業 · +17.97%|
|17|—|UNP · Union Pacific Corp. · 工業 · +21.30%|ROL · Rollins, Inc. · 工業 · +17.45%|
|18|—|NSC · Norfolk Southern Corp. · 工業 · +20.89%|AMAT · Applied Materials, Inc. · 半導體 · +17.31%|
|19|—|RHI · Robert Half International, Inc. · 工業 · +20.69%|MCHP · Microchip Technology, Inc. · 半導體 · +16.14%|
|20|—|AYI · Acuity Brands, Inc. · 工業 · +20.35%|RSG · Republic Services, Inc. · 工業 · +16.10%|



該日三個模型的目標、交易後實際持有與成交（含不在前20的舊部位）：



|模型|標的|目標選入|前收持有／交易後持有|當日買／賣股數|委託結果／未成／限制|
|---|---|---|---:|---:|---|
|ETF L_Q|QQQ Invesco QQQ Trust|否|268／0|0／268|FILLED／0／無已記錄限制|
|ETF L_Q|SMH VanEck Semiconductor ETF|是|0／0|0／0|無委託／0／NO_BUYING_POWER|
|ETF L_Q|XLC Communication Services Select Sector SPDR|否|1512／0|0／1512|FILLED／0／無已記錄限制|
|ETF L_Q|XLF Financial Select Sector SPDR|是|0／9|9／0|FILLED／0／BUYING_POWER_CLIPPED|
|個股 63日|AMD Advanced Micro Devices, Inc.|是|0／24|24／0|FILLED／0／BUYING_POWER_CLIPPED|
|個股 63日|QQQ Invesco QQQ Trust|是|691／690|0／1|FILLED／0／無已記錄限制|
|個股 63日|R Ryder System, Inc.|否|605／452|0／153|PARTIAL／452／無已記錄限制|
|個股 63日＋財務|BA Boeing Co.|是|0／4|4／0|FILLED／0／BUYING_POWER_CLIPPED|
|個股 63日＋財務|QQQ Invesco QQQ Trust|是|674／662|0／12|FILLED／0／無已記錄限制|
|個股 63日＋財務|TXT Textron, Inc.|否|762／192|0／570|PARTIAL／192／無已記錄限制|



## 2024-H2｜截止 2024-06-28，決策 2024-07-01

ETF 池17檔、原模型可排名 15 檔；105股池中未篩選模型可排名 51 檔、財務篩選模型 17 檔。若不到20，全部列出；其餘不補成虛構排名。

|排名|ETF 原 L_Q 模型|個股原 63 日模型|個股原 63 日＋財務模型|
|---:|---|---|---|
|**1**|SMH · VanEck Semiconductor ETF · 半導體 · +48.24% 選/賣/持|NVDA · NVIDIA Corp. (b) · 半導體 · +36.73% 選/賣/持|NVDA · NVIDIA Corp. (b) · 半導體 · +36.73% 選/賣/持|
|**2**|XLC · Communication Services Select Sector SPDR · 通訊服務 · +18.13% 選/買/持|FSLR · First Solar, Inc. (a) (b) · 半導體 · +33.57%|VRSK · Verisk Analytics, Inc. (b) · 工業 · +14.52%|
|**3**|XLK · Technology Select Sector SPDR · 科技 · +17.72% 賣|CHRW · C.H. Robinson Worldwide, Inc. · 工業 · +16.54%|GE · General Electric Co. · 工業 · +13.68%|
|**4**|QQQ · Invesco QQQ Trust · Nasdaq-100／成長 · +16.77%|ADI · Analog Devices, Inc. · 半導體 · +15.86%|WAB · Wabtec Corp. · 工業 · +8.62%|
|**5**|SPY · SPDR S&P 500 ETF · 美國大型股 · +14.93%|NRG · NRG Energy, Inc. · 公用事業 · +15.66%|ROL · Rollins, Inc. · 工業 · +5.79%|
|**6**|XLF · Financial Select Sector SPDR · 金融 · +10.15%|AMAT · Applied Materials, Inc. · 半導體 · +14.64%|FLS · Flowserve Corp. · 工業 · +5.76%|
|**7**|XLU · Utilities Select Sector SPDR · 公用事業 · +10.00%|VRSK · Verisk Analytics, Inc. (b) · 工業 · +14.52%|XYL · Xylem, Inc. · 工業 · +5.22%|
|**8**|XLE · Energy Select Sector SPDR · 能源 · +8.55%|GE · General Electric Co. · 工業 · +13.68%|HON · Honeywell International, Inc. · 工業 · +4.59%|
|**9**|XLP · Consumer Staples Select Sector SPDR · 必需消費 · +8.18%|TXN · Texas Instruments, Inc. · 半導體 · +12.47%|TDG · TransDigm Group, Inc. (b) · 工業 · +3.74%|
|**10**|XLV · Health Care Select Sector SPDR · 醫療保健 · +8.07%|MU · Micron Technology, Inc. (a) · 半導體 · +11.57%|LMT · Lockheed Martin Corp. · 工業 · +3.38%|
|11|XLI · Industrial Select Sector SPDR · 工業 · +7.51%|NEE · NextEra Energy, Inc. · 公用事業 · +11.51%|DOV · Dover Corp. · 工業 · +2.13%|
|12|EEM · iShares MSCI Emerging Markets ETF · 新興市場 · +7.42%|PEG · Public Service Enterprise Group, Inc. · 公用事業 · +11.26%|CTAS · Cintas Corp.. (a) · 工業 · +2.13%|
|13|EFA · iShares MSCI EAFE ETF · 已開發市場 · +5.60%|CNP · CenterPoint Energy, Inc. · 公用事業 · +9.48%|RSG · Republic Services, Inc. · 工業 · +1.80%|
|14|XLB · Materials Select Sector SPDR · 原物料 · +3.29%|SO · Southern Co. · 公用事業 · +9.12%|UAL · United Continental Holdings, Inc. (b) · 工業 · +1.63%|
|15|XLY · Consumer Discretionary Select Sector SPDR · 非必需消費 · +1.29%|WAB · Wabtec Corp. · 工業 · +8.62%|QRVO · Qorvo, Inc. (a) · 半導體 · +1.05%|
|16|—|SRE · Sempra Energy · 公用事業 · +6.76%|ETN · Eaton Corp. PLC · 工業 · +0.58%|
|17|—|AWK · American Water Works Co., Inc. · 公用事業 · +6.29%|WM · Waste Management, Inc. · 工業 · +0.46%|
|18|—|LHX · L3Harris Technologies, Inc. · 工業 · +5.93%|—|
|19|—|ROL · Rollins, Inc. · 工業 · +5.79%|—|
|20|—|FLS · Flowserve Corp. · 工業 · +5.76%|—|



該日三個模型的目標、交易後實際持有與成交（含不在前20的舊部位）：



|模型|標的|目標選入|前收持有／交易後持有|當日買／賣股數|委託結果／未成／限制|
|---|---|---|---:|---:|---|
|ETF L_Q|SMH VanEck Semiconductor ETF|是|588／571|0／17|FILLED／0／無已記錄限制|
|ETF L_Q|XLC Communication Services Select Sector SPDR|是|0／9|9／0|FILLED／0／BUYING_POWER_CLIPPED|
|ETF L_Q|XLK Technology Select Sector SPDR|否|1280／0|0／1280|FILLED／0／無已記錄限制|
|個股 63日|NVDA NVIDIA Corp. (b)|是|865／721|0／144|FILLED／0／無已記錄限制|
|個股 63日|QQQ Invesco QQQ Trust|是|711／713|2／0|FILLED／0／BUYING_POWER_CLIPPED|
|個股 63日＋財務|NVDA NVIDIA Corp. (b)|是|775／647|0／128|FILLED／0／無已記錄限制|
|個股 63日＋財務|QQQ Invesco QQQ Trust|是|637／640|3／0|FILLED／0／BUYING_POWER_CLIPPED|



## 2025-H1｜截止 2024-12-31，決策 2025-01-02

ETF 池17檔、原模型可排名 11 檔；105股池中未篩選模型可排名 42 檔、財務篩選模型 17 檔。若不到20，全部列出；其餘不補成虛構排名。

|排名|ETF 原 L_Q 模型|個股原 63 日模型|個股原 63 日＋財務模型|
|---:|---|---|---|
|**1**|XLY · Consumer Discretionary Select Sector SPDR · 非必需消費 · +20.72% 選|UAL · United Continental Holdings, Inc. (b) · 工業 · +72.99% 選/買/持|UAL · United Continental Holdings, Inc. (b) · 工業 · +72.99% 選/買/持|
|**2**|XLF · Financial Select Sector SPDR · 金融 · +16.87% 選|AAL · American Airlines Group, Inc. · 工業 · +59.91%|AAL · American Airlines Group, Inc. · 工業 · +59.91%|
|**3**|XLC · Communication Services Select Sector SPDR · 通訊服務 · +13.13%|ALK · Alaska Air Group, Inc. · 工業 · +43.54%|DAL · Delta Air Lines, Inc. · 工業 · +21.45%|
|**4**|XLU · Utilities Select Sector SPDR · 公用事業 · +12.96% 賣|DAL · Delta Air Lines, Inc. · 工業 · +21.45%|NVDA · NVIDIA Corp. (b) · 半導體 · +14.79%|
|**5**|IWM · iShares Russell 2000 ETF · 美國小型股 · +10.15%|SNA · Snap-on, Inc. · 工業 · +18.59%|EMR · Emerson Electric Co. · 工業 · +13.89%|
|**6**|XLI · Industrial Select Sector SPDR · 工業 · +9.60%|ETR · Entergy Corp. · 公用事業 · +14.98%|FLS · Flowserve Corp. · 工業 · +11.29%|
|**7**|XLRE · Real Estate Select Sector SPDR · 不動產 · +8.36% 賣/持|NVDA · NVIDIA Corp. (b) · 半導體 · +14.79%|HON · Honeywell International, Inc. · 工業 · +10.16%|
|**8**|SPY · SPDR S&P 500 ETF · 美國大型股 · +7.44%|BA · Boeing Co. · 工業 · +14.77%|PWR · Quanta Services, Inc. · 工業 · +6.76%|
|**9**|QQQ · Invesco QQQ Trust · Nasdaq-100／成長 · +5.30%|EMR · Emerson Electric Co. · 工業 · +13.89%|AME · AMETEK, Inc. · 工業 · +6.75%|
|**10**|XLP · Consumer Staples Select Sector SPDR · 必需消費 · +3.99%|LUV · Southwest Airlines Co. · 工業 · +13.11%|WAB · Wabtec Corp. · 工業 · +4.59%|
|11|XLK · Technology Select Sector SPDR · 科技 · +1.85%|FLS · Flowserve Corp. · 工業 · +11.29%|JCI · Johnson Controls International PLC · 工業 · +3.23%|
|12|—|HON · Honeywell International, Inc. · 工業 · +10.16%|VRSK · Verisk Analytics, Inc. (b) · 工業 · +2.68%|
|13|—|PCAR · PACCAR, Inc. · 工業 · +9.42%|FAST · Fastenal Co. · 工業 · +1.68%|
|14|—|CPRT · Copart, Inc. · 工業 · +9.36%|ETN · Eaton Corp. PLC · 工業 · +1.59%|
|15|—|R · Ryder System, Inc. · 工業 · +9.30%|GWW · W.W. Grainger, Inc. · 工業 · +1.53%|
|16|—|ROK · Rockwell Automation, Inc. · 工業 · +8.23%|PH · Parker-Hannifin Corp. · 工業 · +1.17%|
|17|—|CMI · Cummins, Inc. · 工業 · +7.37%|RSG · Republic Services, Inc. · 工業 · +0.24%|
|18|—|CNP · CenterPoint Energy, Inc. · 公用事業 · +6.87%|—|
|19|—|PWR · Quanta Services, Inc. · 工業 · +6.76%|—|
|20|—|AME · AMETEK, Inc. · 工業 · +6.75%|—|



該日三個模型的目標、交易後實際持有與成交（含不在前20的舊部位）：



|模型|標的|目標選入|前收持有／交易後持有|當日買／賣股數|委託結果／未成／限制|
|---|---|---|---:|---:|---|
|ETF L_Q|XLF Financial Select Sector SPDR|是|0／0|0／0|無委託／0／NO_BUYING_POWER|
|ETF L_Q|XLRE Real Estate Select Sector SPDR|否|3500／752|0／2748|PARTIAL／752／無已記錄限制|
|ETF L_Q|XLU Utilities Select Sector SPDR|否|3859／0|0／3859|FILLED／0／無已記錄限制|
|ETF L_Q|XLY Consumer Discretionary Select Sector SPDR|是|0／0|0／0|無委託／0／NO_BUYING_POWER|
|個股 63日|QQQ Invesco QQQ Trust|是|893／715|0／178|FILLED／0／無已記錄限制|
|個股 63日|UAL United Continental Holdings, Inc. (b)|是|0／4|4／0|FILLED／0／BUYING_POWER_CLIPPED|
|個股 63日＋財務|PNR Pentair PLC|否|847／291|0／556|PARTIAL／291／無已記錄限制|
|個股 63日＋財務|QQQ Invesco QQQ Trust|是|668／668|0／0|無委託／0／無已記錄限制|
|個股 63日＋財務|UAL United Continental Holdings, Inc. (b)|是|0／20|20／0|FILLED／0／BUYING_POWER_CLIPPED|



## 2025-H2｜截止 2025-06-30，決策 2025-07-01

ETF 池17檔、原模型可排名 11 檔；105股池中未篩選模型可排名 53 檔、財務篩選模型 23 檔。若不到20，全部列出；其餘不補成虛構排名。

|排名|ETF 原 L_Q 模型|個股原 63 日模型|個股原 63 日＋財務模型|
|---:|---|---|---|
|**1**|EFA · iShares MSCI EAFE ETF · 已開發市場 · +19.88% 選|NRG · NRG Energy, Inc. · 公用事業 · +69.36% 選/買/持|NRG · NRG Energy, Inc. · 公用事業 · +69.36% 選/買/持|
|**2**|EEM · iShares MSCI Emerging Markets ETF · 新興市場 · +14.23% 選|PWR · Quanta Services, Inc. · 工業 · +48.74%|PWR · Quanta Services, Inc. · 工業 · +48.74%|
|**3**|SMH · VanEck Semiconductor ETF · 半導體 · +10.94%|MCHP · Microchip Technology, Inc. · 半導體 · +45.62%|NVDA · NVIDIA Corp. (b) · 半導體 · +44.07%|
|**4**|XLI · Industrial Select Sector SPDR · 工業 · +10.63%|NVDA · NVIDIA Corp. (b) · 半導體 · +44.07%|MU · Micron Technology, Inc. (a) · 半導體 · +39.54%|
|**5**|XLC · Communication Services Select Sector SPDR · 通訊服務 · +10.03%|FLR · Fluor Corp. · 工業 · +41.67%|AMD · Advanced Micro Devices, Inc. · 半導體 · +37.47%|
|**6**|XLU · Utilities Select Sector SPDR · 公用事業 · +8.28%|MU · Micron Technology, Inc. (a) · 半導體 · +39.54%|JCI · Johnson Controls International PLC · 工業 · +33.02%|
|**7**|XLF · Financial Select Sector SPDR · 金融 · +7.66% 賣|AMD · Advanced Micro Devices, Inc. · 半導體 · +37.47%|ETN · Eaton Corp. PLC · 工業 · +30.66%|
|**8**|XLK · Technology Select Sector SPDR · 科技 · +5.64%|JCI · Johnson Controls International PLC · 工業 · +33.02%|GE · General Electric Co. · 工業 · +28.77%|
|**9**|QQQ · Invesco QQQ Trust · Nasdaq-100／成長 · +4.36%|ETN · Eaton Corp. PLC · 工業 · +30.66%|AMAT · Applied Materials, Inc. · 半導體 · +26.56%|
|**10**|SPY · SPDR S&P 500 ETF · 美國大型股 · +3.37%|ROK · Rockwell Automation, Inc. · 工業 · +28.98%|EMR · Emerson Electric Co. · 工業 · +23.27%|
|11|XLP · Consumer Staples Select Sector SPDR · 必需消費 · +3.17%|GE · General Electric Co. · 工業 · +28.77%|WAB · Wabtec Corp. · 工業 · +15.30%|
|12|—|AMAT · Applied Materials, Inc. · 半導體 · +26.56%|ALLE · Allegion PLC · 工業 · +12.76%|
|13|—|EMR · Emerson Electric Co. · 工業 · +23.27%|HON · Honeywell International, Inc. · 工業 · +11.28%|
|14|—|LHX · L3Harris Technologies, Inc. · 工業 · +21.34%|FAST · Fastenal Co. · 工業 · +10.87%|
|15|—|BA · Boeing Co. · 工業 · +20.90%|TDG · TransDigm Group, Inc. (b) · 工業 · +10.42%|
|16|—|URI · United Rentals, Inc. (b) · 工業 · +20.33%|CTAS · Cintas Corp.. (a) · 工業 · +9.87%|
|17|—|QRVO · Qorvo, Inc. (a) · 半導體 · +18.76%|ROL · Rollins, Inc. · 工業 · +6.64%|
|18|—|TXN · Texas Instruments, Inc. · 半導體 · +18.75%|VRSK · Verisk Analytics, Inc. (b) · 工業 · +5.90%|
|19|—|ADI · Analog Devices, Inc. · 半導體 · +18.63%|ES · Eversource Energy · 公用事業 · +5.38%|
|20|—|PNR · Pentair PLC · 工業 · +18.58%|PEG · Public Service Enterprise Group, Inc. · 公用事業 · +3.94%|



該日三個模型的目標、交易後實際持有與成交（含不在前20的舊部位）：



|模型|標的|目標選入|前收持有／交易後持有|當日買／賣股數|委託結果／未成／限制|
|---|---|---|---:|---:|---|
|ETF L_Q|EEM iShares MSCI Emerging Markets ETF|是|0／0|0／0|無委託／0／NO_BUYING_POWER|
|ETF L_Q|EFA iShares MSCI EAFE ETF|是|0／0|0／0|無委託／0／NO_BUYING_POWER|
|ETF L_Q|XLE Energy Select Sector SPDR|否|3057／0|0／3057|FILLED／0／無已記錄限制|
|ETF L_Q|XLF Financial Select Sector SPDR|否|2465／0|0／2465|FILLED／0／無已記錄限制|
|個股 63日|NRG NRG Energy, Inc.|是|0／7|7／0|FILLED／0／BUYING_POWER_CLIPPED|
|個股 63日|QQQ Invesco QQQ Trust|是|812／651|0／161|FILLED／0／無已記錄限制|
|個股 63日＋財務|NRG NRG Energy, Inc.|是|0／16|16／0|FILLED／0／BUYING_POWER_CLIPPED|
|個股 63日＋財務|QQQ Invesco QQQ Trust|是|637／623|0／14|FILLED／0／無已記錄限制|
|個股 63日＋財務|RSG Republic Services, Inc.|否|312／0|0／312|FILLED／0／無已記錄限制|



## 另算：17 檔 ETF 的前六個月報酬

以下為原17檔股票型ETF在各期截止日前126個交易日報酬的**新計算對照**：不要求原模型的200日趨勢或報酬為正，因此不是原模型排名或策略選入。所有四期可比較均為17檔，沒有滿20檔，不擴成事後成功ETF名單。具名與主題見 [CSV](RANKINGS.csv) 的 ETF_6M_SUPPLEMENT。

|排名|2024 H1|2024 H2|2025 H1|2025 H2|
|---:|---|---|---|---|
|1|SMH +15.55%|SMH +48.24%|XLY +20.72%|EFA +19.88%|
|2|XLF +12.59%|XLC +18.13%|XLF +16.87%|EEM +14.23%|
|3|XLC +12.20%|XLK +17.72%|XLC +13.13%|SMH +10.94%|
|4|QQQ +11.30%|QQQ +16.77%|XLU +12.96%|XLI +10.63%|
|5|XLK +11.19%|SPY +14.93%|IWM +10.15%|XLC +10.03%|
|6|XLRE +8.27%|XLF +10.15%|XLI +9.60%|XLU +8.28%|
|7|IWM +8.08%|XLU +10.00%|XLRE +8.36%|XLF +7.66%|
|8|SPY +8.04%|XLE +8.55%|SPY +7.44%|XLK +5.64%|
|9|XLI +7.23%|XLP +8.18%|QQQ +5.30%|QQQ +4.36%|
|10|XLY +5.68%|XLV +8.07%|XLP +3.99%|XLB +3.68%|
|11|EFA +5.23%|XLI +7.51%|XLK +1.85%|SPY +3.37%|
|12|XLE +5.05%|EEM +7.42%|EEM -0.69%|XLP +3.17%|
|13|XLB +4.44%|EFA +5.60%|XLB -2.47%|XLRE +3.07%|
|14|XLV +3.63%|XLB +3.29%|EFA -2.57%|XLE +1.80%|
|15|EEM +3.57%|XLY +1.29%|XLV -3.94%|XLV -2.41%|
|16|XLP -1.49%|IWM -0.41%|XLE -4.43%|IWM -2.92%|
|17|XLU -1.52%|XLRE -2.95%|SMH -7.73%|XLY -6.86%|



SOXX 曾出現在較早歷史研究，但現行股票ETF候選池明確排除；以下僅提供同口徑的歷史126日報酬，不納入上述排序或當作本輪實際選入。



|歷史截面|截止日|SOXX 前126交易日報酬|
|---|---|---:|
|2024-H1|2023-12-29|+14.20%|
|2024-H2|2024-06-28|+27.54%|
|2025-H1|2024-12-31|-13.49%|
|2025-H2|2025-06-30|+7.12%|



## 資料範圍

本單只提取既有凍結資料與模型，未執行新回測。ETF 原池17檔，個股原池約105檔，僅半導體、工業、公用事業；並非全美股、全部醫藥或全ETF。個股池存在歷史退市／身分／連續資料排除，可能有存活偏差。來源為回溯調整價代理，日期均不晚於截止日，但事後下載的調整版本及原模型設計本身不證明當年已事前凍結；拆股、GEHC／GEV／CEG分派、股息與價格門檻存在已知材料性限制。名稱採2016／2020歷史來源，可能與當時或現名不同。

完整可篩選清單：[所有排名與分數](RANKINGS.csv)；[實際選入、持有與委託](ACTUAL_POSITIONS_ORDERS.csv)；[來源、分母與帳本 SHA](SOURCES.json)。本單不代使用者挑選10檔，不改模型、不開始新策略回測。
