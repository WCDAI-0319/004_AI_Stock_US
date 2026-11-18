# 八季 ETF 與個股混合選股驗收

原 C11 通過本單 6.2 Sol high 原生入口驗收，完成 2024–2025 八季 160 筆 Top20 及 80 筆研究 Top10。主要方法在次季首開盤的七個可比季度中，對 SPY／QQQ／SMH 各勝 3／3／3 季，對原個股排序勝 5／7 季。主表有 0 個 ETF 席次。類別內百分位對照有 8 個 ETF 席次，對三基準各勝 2／2／2 季。歷史結果尚無定版依據。

## 原生路由與研究身分

固定 INPUT `88625142a91d52326e97e774515cab4aa026f189`，發布映射 `001d2ed27df21d8e2ca403ed06fce54818d01dd8`。原 C11 Desktop 回合 `01a1ef74-b3b4-76b2-b20b-b958b1cf1f38` 的 `task_started` 和 `turn_context` 回報請求與實際設定相符，都是 gpt-6.2-sol／high。同入口 resolver 提交 `b63dba4`，短測以 728 筆既有費後標籤重現八季三基準各勝 3 季，跨 2026 退出維持 UNKNOWN。研究入口開算與結束均重新讀回同回合設定。實際研究 Writer 只有 C_AIStock_11，無研究子 Agent。L4 xhigh、L5 max 只驗到映射；原生生效未知。L6 封印，全域自動派工尚未部署。 [正式路由與短測回執](ROUTING_RECEIPT.json) · [研究前後回執](AUDIT.json)

## 逐季候選、名單與費後效果

原股資格及持有口徑沿 11/18 八季研究。ETF 走同歷史主檔、127 個有效日、調整價 USD 5、20 日平均調整成交額 USD 1,000 萬，以及股票型範圍。各研選比較原股／混合與原排序／證據排序。新排序以 60% 動能百分位加 40% 各類可比證據。公司信號用同業、同報告期、同利潤欄位；可比分部以發行人已核同比銷售與利潤改善比例計入。ETF 使用同類風險代理與相對強弱，歷史成分個股及權重未知。同類分數屬相對排名映射，兩類分數經濟意義不同。

|季|價量股票|原合格股|合格 ETF|合格股可比分部|主表 ETF|類內尺度 ETF|
|---|---|---|---|---|---|---|
|2024Q1|1783|237|300|0|0|1|
|2024Q2|1878|270|299|0|0|0|
|2024Q3|1873|202|303|0|0|0|
|2024Q4|1896|284|309|0|0|0|
|2025Q1|1973|320|333|0|0|1|
|2025Q2|1982|268|365|30|0|4|
|2025Q3|2061|328|316|27|0|2|
|2025Q4|2130|312|330|0|0|0|

每名等額 USD 10,000 的固定調整價比較，模擬當季首開盤至當季末或下季首開盤。手續費情境為每邊 25／50bps，加每邊 10bps 滑價及 Section 31。以下表列 25bps 季末取樣，次季開盤成對差額另列。2025Q4 的次季首開盤跨 2026，因此該項無效益數值。關係與風險為同分類的名義檔數及季內收盤代理回撤。ETF 實際持股重疊未核。

|季|主研究 Top10|主費後|類內尺度|SPY|QQQ|SMH|主季內 MDD|主換手|
|---|---|---|---|---|---|---|---|---|
|2024Q1|EYPT、ASPN、ALT、LPG、BKKT、S、TRUP、AFRM、BBIO、TWST|-17.10%|-17.67%|+10.35%|+8.78%|+29.63%|-21.14%|UNKNOWN|
|2024Q2|CLSK、SOUN、MARA、SPIR、CIFR、NVDA、ASPN、ROOT、FDMT、HIMS|-4.42%|+0.75%|+3.50%|+7.09%|+14.80%|-21.28%|+90.00%|
|2024Q3|ALAR、EBS、NXL、TPC、ROOT、NVDA、ARQT、NTRA、CVNA、SG|-5.16%|-0.56%|+4.74%|+1.10%|-6.62%|-26.08%|+80.00%|
|2024Q4|ADMA、SEZL、ALHC、RKLB、COMP、TVTX、CVNA、RSI、WGS、ASPN|+27.83%|+30.32%|+1.84%|+4.26%|-1.66%|-17.04%|+90.00%|
|2025Q1|IONQ、RKLB、BYRN、LUNR、RUM、TVTX、AGX、SEZL、TARS、NN|-28.09%|-25.36%|-5.47%|-9.33%|-14.12%|-37.31%|+70.00%|
|2025Q2|ALHC、RKLB、ROOT、INOD、IONQ、OUST、PDYN、NN、BBIO、TARS|+43.10%|+24.76%|+10.39%|+17.36%|+31.27%|-12.73%|+60.00%|
|2025Q3|BKSY、NUTX、SEZL、QBTS、SMR、OUST、AEVA、PGY、SYM、SSRM|+9.62%|-0.63%|+7.63%|+8.58%|+17.08%|-17.69%|+90.00%|
|2025Q4|ONDS、ASST、AMPX、EOSE、RKLB、CRDO、SYM、FIX、OUST、IREN|-4.25%|-8.68%|+2.41%|+2.28%|+10.62%|-27.83%|+80.00%|

[主表 Top20](TOP20.csv) · [研究 Top10](TOP10.csv) · [類別尺度 Top20／Top10](CLASS_NORMALIZED_TOP20.csv) · [財報修補 Top20／Top10](COST_REPAIR_TOP20.csv) · [使用者選擇留白](USER_CHOICES.csv) · [選股方法](PROTOCOL.md) · [費後效果](EFFECTS.csv) · [回撤、換手、曝險重疊](RISK.csv)。

|方法|對照|主口徑勝／可比季|同值季|次季開盤中位差|
|---|---|---|---|---|
|MIXED_ORIGINAL|STOCK_ORIGINAL|0/7|7|+0.00 pp|
|STOCK_EVIDENCE|STOCK_ORIGINAL|5/7|0|+5.85 pp|
|MIXED_EVIDENCE|STOCK_ORIGINAL|5/7|0|+3.94 pp|
|MIXED_EVIDENCE|STOCK_EVIDENCE|3/7|1|+0.00 pp|
|MIXED_EVIDENCE|MIXED_COMPANY_ONLY|0/7|6|+0.00 pp|
|MIXED_EVIDENCE|MIXED_CAP3|2/7|2|+0.00 pp|
|MIXED_CLASS_NORMALIZED|MIXED_EVIDENCE|4/7|0|+2.44 pp|
|MIXED_COST_REPAIR|MIXED_EVIDENCE|0/7|7|+0.00 pp|
|MIXED_EVIDENCE|SPY|3/7|0|-7.36 pp|
|MIXED_EVIDENCE|QQQ|3/7|0|-6.54 pp|
|MIXED_EVIDENCE|SMH|3/7|0|-5.56 pp|
|MIXED_CLASS_NORMALIZED|SPY|2/7|0|-5.67 pp|
|MIXED_CLASS_NORMALIZED|QQQ|2/7|0|-5.59 pp|
|MIXED_CLASS_NORMALIZED|SMH|2/7|0|-10.73 pp|
|MIXED_COST_REPAIR|SPY|3/7|0|-7.36 pp|
|MIXED_COST_REPAIR|QQQ|3/7|0|-6.54 pp|
|MIXED_COST_REPAIR|SMH|3/7|0|-5.56 pp|

原排序加入 ETF 後在次季開盤的七個比較中有 7 季費後結果相同。主方法仍無 ETF，與只用個股新排序的差異可能來自共同動能百分位的參考池，而非實際 ETF 持有。類內尺度臂在發現此情況後先登記、再計算，只更換期間動能尺度，沒有保留名額。實際選出的 ETF 席次為 2024Q1 CIBR、2025Q1 MLPX、2025Q2 EUFN、2025Q2 FXU、2025Q2 MLPX、2025Q2 LVHI、2025Q3 SHLD、2025Q3 IDV。分部證據主要集中在 2025Q2、Q3，須把主方法與公司資料臂的配對視為有限覆蓋下的增量。 [全部配對及費用](CONTRASTS.csv)

## 路徑修補與五個目標的歷史診斷

系統性財報修補用同一 accession／期間／幣別的營收減銷貨成本取得毛利，沿原財報及市場門檻。從 1,877 筆缺欄列中重建 334 筆可比值，69 筆新通過雙門檻。額外修補臂對主方法在次季開盤有 7／7 季費後結果相同。方法按全體缺值條件處理，沒有給指定公司額外分數。 [財報修補逐列](MARGIN_REPAIR.csv)

|目標|主方法歷史關卡／季|主最好排名|類內最好排名|毛利修補後新通過季|修補最好排名|
|---|---|---|---|---|---|
|QQQ|RANKED_BELOW_TOP20 8|213|45|0|226|
|SMH|RANKED_BELOW_TOP20 8|114|64|0|119|
|SPCX|SPCX_NOT_LISTED_IN_HISTORICAL_WINDOW 8|UNKNOWN|UNKNOWN|0|UNKNOWN|
|LLY|FINANCIAL_EVIDENCE_UNAVAILABLE 8|UNKNOWN|UNKNOWN|4|38|
|ETN|FINANCIAL_EVIDENCE_UNAVAILABLE 8|UNKNOWN|UNKNOWN|4|58|

QQQ 和 SMH 的 ETF 格式允許進池，仍依排名競爭。SPCX 屬歷史範圍外上市個案，只作未來驗收身分核對。LLY 的 Zepbound／Verzenio 與 ETN 的 Electrical Americas 可見當時公開資料，和 NVO、MRK、AMGN、VRT 等已核案例分列。司級利潤證據沒有自動推為產品獲利，積壓訂單沒有直接變成營收，AMGN 的 MariTide 臨床案例另記未商業化。主題覆蓋採歷史曝險分類及已核第一手案例，五個主題的全市場真實分母仍 UNKNOWN。 [逐季目標漏斗](FOCUS_DIAGNOSTICS.csv) · [五主題個案與候選](THEME_CANDIDATES.csv) · [逐季覆蓋](THEME_COVERAGE.csv) · [發行人與監管來源](ISSUER_EVIDENCE.csv)

新股獨立查 11 個 2017–2025 發行人案例，11 個取得與公告一致的首交易日行情。相同價量、營運與相對市場門檻，63 日報酬須有 64 個有效收盤；原 127 日路徑與短路徑分列。樣本沒有新增可入主八季的公司季，兩臂的 63 日同口徑配對因此沒有改變名單或收益，無法據此估計新增上市股票的可交易收益。這是有來源可追的樣本，較早年度及母體廣度有限。 [新股身份](IPO_IDENTITIES.csv) · [暖機與資料關卡](IPO_FUNNEL.csv) · [同口徑 IPO 配對](IPO_CONTRAST.csv)

## 連續帳與 2026 年度驗收

主表和基準共 63 代號，其中 63 檔取得未調整日線測試樣本。加兩個敏感度名單合計 76 檔，新增 27 檔合法免費樣本，已核 264 筆公司季原價類別、覆蓋日與交割時鐘。Kibot guest 日線屬評估，完整企業權益、原價執行口徑、買力到帳與股數尚缺。原 USD 100,000 連續整股帳因前置缺口保留 CAGR UNKNOWN。公開發行人股息和事件只填已核抽樣，缺事件狀態維持 UNKNOWN。 [原價與權益逐欄稽核](ACCOUNT_PREREQUISITES.csv) · [行情取樣回執](RIGHTS_AUDIT.json) · [Kibot 評估權限](https://www.kibot.com/api/api-access.html)

原程式最大讀價日期 `20251231`。本輪寫的是未來五檔與五主題的事前年度測試，實體封存清冊和策略 FREEZE 完成後才可做一次具名驗收，預先列每檔當季漏選關卡。當前不具以歷史證據採納任何本輪排名的結論。 [2026 年度驗收前置與可達性](HOLDOUT_ACCEPTANCE.md)

費後結果共獨立重核 330 筆可算主比較，保留 22 筆 UNKNOWN，原個股對照與三基準有 128 筆與前案完全一致。新股配對另有 [64 筆標籤](IPO_EFFECTS.csv)。本地完整漏斗位於 `DATA/local/us-native-routing62-quarterly-mixed-selection-20261119/FULL_FUNNEL.csv`，資料雜湊及原點時文件見來源清冊。 [來源](SOURCES.json) · [驗收](AUDIT.json)

重播需同一正式工單受理回合先通過 `tools.native_research_routing`，再由 `tools.quarterly_mixed_research` 使用可信的當前 turn ID。完成態不重送舊工單。可獨立用 `python -m tools.quarterly_mixed_report` 驗算已存報告的覆蓋與矩陣。
