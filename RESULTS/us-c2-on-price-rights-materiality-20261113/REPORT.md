# ON 價格及公司權益材料性：結果與限制

**結論：原 ON 的 23.74%／−25.99% 是已發現材料性權益問題的代理結果，不能作已認證績效；現有免費資料不足以判定修正後排序或資格是否翻轉。** 2023 GE HealthCare 分拆時，ON 事件前 GE 代理曝險 16.87%；比對 CTA 與 GE 官方開盤示例，代理報酬幾乎等於「只有母股」報酬，與母股加 1/3 GEHC 的開盤估值差約前日 NAV **3.583 個百分點、USD 9,750**。這是一次開盤估值的有根據情境，不是經交割、稅費、後續交易及複利重算的最終績效，也不是保證涵蓋真值的上下界。

另一方面，2024 GEV 事件代理價反而接近母股加子股的連續回報；不能對所有分拆一律加回子股。NVDA 歷史調整價的 USD 5 門檻亦已找到具體失真。ON 必須保留為**有重大資料限制的歷史對照**，不升C3／Champion。無法推定修正後一定更高、勝出或未勝出；單一事件敏感度不等於完整帳戶修正。

## 1. 原帳來源與持倉

[事件前三日窗與實際委託](EVENT_WINDOWS.csv) 由原 ON／OFF 主成本帳本、原 Stooq 封存逐欄讀取；帳本／來源 hash 見 [manifest](SOURCE_MANIFEST.json)。事件日行的「前持股」為已調整價代理股數，非券商法定股數；曝險為前日代理市值除前 NAV。下表為發生日開盤前：

|事件|ON前日曝險|OFF前日曝險|ON事件日母股操作|
|---|---:|---:|---|
|NVDA 2021 4:1|34.57%|34.36%|無成交|
|EXC→CEG 2022|49.60%|33.48%|有 EXC 買入；原有部位在途權利須依當期 due bill 處理|
|GE→GEHC 2023|16.87%|16.87%|無成交；前日建立部位|
|SMH 2023 2:1|0%|0%|ON／OFF 非 SMH 帳；基準另有持倉|
|GE→GEV 2024|25.75%|0%|ON 前一日買入；OFF 於除權日才買入，不能憑除權日買入假定有分派權|
|NVDA 2024 10:1|36.90%|36.96%|無成交|

[GE HealthCare Form 10](https://www.ge.com/sites/default/files/gehc-form-10-as-filed-12.2.2022.pdf) 說明分配日（含當日）GE regular-way 帶分派權，與 ex-distribution 市場不同；本單代理訂單使用 GE regular-way 訊號，但實際券商權益入帳仍待核。

2023 GEHC 代理當日 GE 損益 ON 為 −7,986.75、OFF 為 −6,945.00 美元；這是舊代理標記，不是單獨的分拆損失。2024 GEV 後母股及子股分離交易，其後的 GEV 報酬未必能由單一連續 GE 代理完整表示。

## 2. GEHC：開盤權益敏感度

[GE 發行人 Form 8937 示例](https://www.ge.com/sites/default/files/general-electric-form-8937-attachment.pdf) 列 2023-01-04 GE／GEHC 開盤 USD 68.41／54.13，每 3 股 GE 配 1 股 GEHC；[CTA 公開檔](https://www.ctaplan.com/files) 的 2023-01-03 GE 最後一版 consolidated last 為 84.98。該欄為市場訊息中的 last，非本單已核官方收盤拍賣價；CTA consolidated open 為空。2023-01-04 原母股收盤 70.20，原資料來源和版本留 manifest。

| 2023-01-03 前收至 01-04 開盤 | 報酬 |
|---|---:|
|舊 Stooq GE 母股代理|−19.4991%|
|CTA 前日 last → GE 發行人示例母股開盤|−19.4987%|
|同一分母、GE 開盤加 1/3 GEHC 開盤|+1.7337%|

前收至次日收盤的代理母股報酬 −17.39223%，CTA 母股 last 比例 −17.39233%，亦很接近，支持**該事件附近代理接近母股單獨價格**；不是對 Stooq 所有日期、股息與權益的正式認證。以事件前同一代理曝險及等值映射計：ON 開盤 NAV 差 +3.58295%／約 +9,750.43 美元；OFF +3.58171%／約 +8,478.63 美元。[完整公式與帳本輸入](GEHC_OPEN_MATERIALITY.json)。

此差額假設可按已持有 GE 的經濟價值等比例取得並即時以 GEHC 開盤價標記，不等於真實實際股數、券商入帳、可賣、所得稅、零股或終值增量。母股／子股開盤與 CTA last 未作同拍賣條件認證。由於原策略用價量訊號及資金狀態驅動後續持倉，不能把此差額直接加到 2025 終值，或宣稱在此數額內必不翻盤。不能在已全額反映權益的調整價再加子股。

## 3. GEV：避免加回兩次

[GE Vernova Form 8937](https://www.geaerospace.com/sites/default/files/ge-form-8937-attachment.pdf) 的 2024-04-02 開盤示例為 GE 140.53、GEV 142.85，四股 GE 配一股 GEV；前日 CTA GE 最後一版 last 為 175.36。原代理前收至開盤 +0.4119%，母股單獨 −19.8620%，母股加四分之一 GEV +0.5033%。母股加子股的變動與代理在這個時間點較接近；ON 差約前 NAV 0.0235%／USD 97，可能含不同開盤時鐘與調整方式，並非可認定的修正額。[明細](GEV_OPEN_MATERIALITY.json)。這一對照不證明往後持有子股期間權益完全正確，也不許在代理上再直接加完整 GEV。

CTA 的 GE 與 GEV participant open 欄與 GE 發行人示例開盤有差別，表明時段／成交定義仍待核；本表明確使用發行人示例，CTA 僅作 last。OFF 前一日無 GE，事件日才買進，不假定享有此次分派。

## 4. 價格資格與其他事件

[價格門檻診斷](PRICE_GATE_DIAGNOSTIC.csv) 使用 AlgoSeek 授權教材 S&P 500 樣本（2017–2021）作隔離診斷，來源與署名見 [教材授權](https://github.com/stefan-jansen/machine-learning-for-trading/blob/91c903e71c1d0f1b9015f18551fadbb60bcad132/data/README.md#attribution)。NVDA 有 **474 個日收盤**調整代理價低於 USD 5、教材原價不低於 USD 5，2017／2018／2019／2020 分別 230／36／207／1 日。這些日期作次日 `asof` 時，原 ON 排名欄共有 23 次非空快照，NVDA 在其中均未出現；是否會在移除價格錯誤後符合其他條件並被選入，不能由缺席直接推定。MU／GE／EXC 在此四檔、五年樣本中該方向差異為 0，不推論其餘年份、開盤價、股息或權益已正確。樣本缺 2016 暖機與 2022–2025，身份、時段／完整調整因子仍須驗證，**不是可替換的完整帳戶行情**。

既有 A_no5 把門檻整個拿掉，A 年化 19.29%→22.04%，NVDA 淨貢獻增加約 77,703 美元；這僅是不同規則的事後敏感度，不是原價修復，也不是 ON 的結果。

[Nasdaq 事件通知](https://nasdaqtrader.com/TraderNews.aspx?id=eca2022-5) 證實 EXC 2022-02-02 除權、每 3 股配 1 股 CEG，並有 due bill／when-issued 時鐘。ON 當時約半數 NAV 為 EXC，但沒有同口徑原價、CEG 成交與入帳證據，權益差額與對排序的影響 UNKNOWN。[NVDA 2021](https://investor.nvidia.com/files/doc_downloads/doc_faq/06/21/NVIDIA-2021-Stock-Split-FAQ.pdf)、[2024](https://investor.nvidia.com/files/doc_downloads/2024/06/nvidia-2024-stock-split_faq_investors.pdf) 及 [SMH 2023](https://www.vaneck.com/us/en/press-releases/smh-vaneck-semiconductor-etf-share-split-press-release.pdf) 拆股均有官方證據；拆股改股數與價格，不憑空增加財富，調整股數不能直接當真實股數。股息稅、零股及富邦實收仍 UNKNOWN。

## 5. 原績效、判定與未完成的比較

主成本原代理：ON 23.74%／−25.99%／USD 679,905.91；OFF 20.93%／−25.14%／552,993.87；ETF-only 16.18%／−22.77%／385,715.35；SPY 14.88%／−33.69%、QQQ 20.76%／−35.12%、SMH 30.18%／−45.30%。同 12% 目標波動 ON 13.90%／−18.95%，SPY／QQQ／SMH 為 10.00%／−28.12%、11.98%／−22.42%、13.16%／−17.23%。原 ON 期末比 OFF 多 126,912 美元，比 SMH 少 393,660 美元；這些是**舊代理差**。

[原始／12v 與成本完整表](../us-c2-nine-stock-universe-attribution-review-20261112/PERFORMANCE.csv) · [逐年表](../us-c2-nine-stock-universe-attribution-review-20261112/ANNUAL_PERFORMANCE.csv) · [ON／OFF 原財務橋](../us-c2-strong-holdings-capital-reallocation-20261110/METRICS.json)。舊橋逐日對數差 +0.2066075，持有 +0.193488、盤中 +0.040891、佣金／規費／滑價合計 −0.027772；不與新事件敏感度相加。佣金及滑價已計入原淨值，不重扣。完整年度、成本、曝險、回撤、集中與滾動均為**原代理**，本單未得到修正後完整帳戶、同風險表或新橋。

可確定事件材料性存在；無法確定修正後 CAGR、MDD、MU＋NVDA 利潤占比、ON／OFF／ETF 排序或 v3.4 資格是否翻轉。取得解答至少需要四檔及受影響基準整個 2016–2025 同一可授權來源的未調整 OHLCV／交易時段與連續訊號因子、事件子股可交易價格、股息及分派／零股／扣繳、券商時鐘；據此在同策略下從起點連續重算。CTA 摘要只提供選定四日且 consolidated 無 open；教材樣本止於 2021，原 Stooq 公司行動調整不一致。四檔補齊也不能證明九股無存活偏誤。2026 保持封存；不付費、不下單。
