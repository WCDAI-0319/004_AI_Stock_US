# 計算前登錄

固定 INPUT blob `6d95ab78e9520276c758783500dc32201a3f92b3`。所有結果均為合法已保存的調整價代理研究。2016 暖機，2017–2025，2026 封存。當前與前案歷史均已曝光，不稱新 OOS。

1. 保留原 ON 與 SPY／QQQ／SMH 五種費用帳戶，核來源完整及單帳 hash。原 ON 不重算或重命名。
2. 新矩陣使用同一新排序及持有規則，固定九股／歷史身分池（2016 與 2020 來源，完整代理可達105股）× 個股／個股加ETF × 保留空缺／ETF補位，8組。不得將新小池控制稱原ON。
3. ETF事前固定來源可達、2016前存在的SPY、QQQ、SMH、九個1998產業SPDR，12檔。來源集合有限，不稱完整ETF市場。每日按歷史價格、流動性、趨勢決定資格，股票名單依歷史啟用日更新。SOXX、槓桿、反向排除。可用歷史成分權重不足，精確穿透UNKNOWN。
4. 月首選擇，日線200MA退出及市場G風險上限1或0.5。入池US$5、20日平均成交金額10m、126日正動能及200MA上。126日動能除63日歷史波動排序，少量過去可得FCF品質作同分優先，無財務不冒稱品質通過。先選最多3個，單一直接產業最多2個，每個風險槽cap/3。無合格不強制買。ETF補位僅把空缺槽分給合格廣泛SPY/QQQ，且不突破G上限，按日恢復已交割買力；共同競爭組本來可持ETF，兩項作用分開記錄。
5. 另交低換手ETF核心兩組，SPY及QQQ各半長期持有，機動衛星權重依過去63日波動12%預算決定且最多半帳；保留空缺／合格ETF補位。核心以初始份額長抱，年度重設目標權重，G減碼／恢復仍適用衛星，核心不因日常排名換掉。此半帳上限是集中風險設計選擇，非使用者硬限制。
6. 以上10組均交5種既有成本完整帳戶及12%目標波動可交易影子帳戶，基準及原ON12v直接復用前案。風險方法沿用63日歷史波動、月首／影子持倉改變後次日執行、無槓桿、買力及費用實算。可接受研究MDD25%，不因結果倒改。16%前緣僅保留前案背景，不另選最佳預算。
7. 閒置歸因使用三個獨立時鐘。盤前已交割買力拆防禦、機會空缺、目標需求與其餘整股/價格/再平衡殘餘。掛單時買力拆實際預留及未預留，各自互斥。日終經濟現金拆銀行現金、未交割負債、未交割應收。另記未成／部分成交的預留釋放與無法成交原因，不把兩個時鐘加總。按金額×交易日及各自分母報告。與低風險停泊所需歷史ETF分配/扣稅不明，不假設短券有收益；以合法股ETF補位配對先回答。
8. 年度、17–18設計／19–21研究／22–25已曝光後段、12/36月滾動、逐ETF/股損益、直接產業曝險、共跌、僅過去63日相關、下單優先與資金重入延遲全部保存。新池分母與排除者保留。原始及12v各與三ETF比較。原始CAGR勝全部且MDD<=25%為原始資格；12v勝全部、MDD<=25%、19–21及22–25均勝全部並於25c10s及50c10s通過，才稱核心資格。未過交負結果，不自動升階。

執行步驟為受理及來源核對 → 關鍵因果/現金測試RED → 同引擎工具GREEN → 全矩陣與帳本核驗 → 報告與完整測試 → 提交推送、精確CI、遠端讀回、同TASK停止。不啟動下張研究工單。

成本沿用已保存公開富邦25bps與日期Section31，0/10/25bps滑價、50bps佣金及低容量5情境。非個人歷史實收。調整價內嵌分配且無獨立扣稅/原始成交量公司行動核算，正式績效及LIVE不成立。ETF/股同源調整價避免多來源拼價。

Implementation clarification before results: reject a candidate if its prior 63-session correlation with an already selected name exceeds 0.85. Unknown correlation is not proof of diversification. Core shares are fixed between yearly resets via an allocation hook; extra broad ETF fill uses separate incremental shares. Volatility-scaled cash is defense, not missing opportunities. Yearly dates are constructed from the existing sessions because fixed_calendar has no year key. These clarify the preregistered mechanics without changing data, goals or budgets.

Pre-calculation ruling: stock-only fill redistributes vacant slots only among selected still-eligible stocks, while mixed fill uses eligible SPY/QQQ. This preserves the no-ETF factorial; introducing ETFs in stock-only fill would confound it. No performance had been produced when this was corrected. First preflight stopped while reading legacy allocation fields, before writing any account. Legacy source allocation lacks new cash clocks, so only its independently recoverable end cash partition is computed; no invented preopen partition. Repeated run overwrites only this uncompleted task's zero-row preflight files, not any prior task.

Supplement after the first ten designs: none improved on ON. Archive inspection found all 2,514 2016-2025 BIL sessions; issuer metadata confirms May 25 2007 inception. Add exactly two parking arms, dynamic mixed reserve and protected broad ETF core reserve, each with vacant opportunity slots invested in BIL inside the original cap. Preserve all completed matrix accounts. BIL is not an equity-ranking candidate, G defensive cash is not swept. Require prior price >=5 and 20-day average notional >=10m, use the same opening limit/fee/capacity/settlement engine. Compare raw and 12v accounts over the same five costs against reserve/fill and all fixed ETFs. No tuning after these two arms. Adjusted-distribution proxy and unknown withholding remain explicit. Source used only for inception/product identity, no 2026 performance is an input.

Audit finding: reconstruction from alphabetically serialized weights can change Decimal summation in the 22nd decimal place. Cash clock comparisons use 1e-16 USD tolerance with exact category keys; missing 1e-6 USD fails a regression test. Recorded cents and account hashes remain exact.
