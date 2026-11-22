# 2026 年 11 月公開事件診斷

僅查工單指定的 11/02–11/20 曝光時段及重建訊號所需的暖機。首次診斷前，歷史規則、參數及結果已推送在 [3da7633](https://github.com/WCDAI-0319/004_AI_Stock_US/commit/3da76336ede3a4209efedb61b9f2edfe9b672a21)。本頁結果沒有參與研究取捨或調參。

**先跌未被避開。** 10/30 收盤的四條路徑對 11/02 開盤均指向全額。SPY 以 10/30 收盤為準，到可見段低點 11/05 下跌 -3.01%。11/06 反彈 0.31%；至 11/09 開盤前的最後可驗訊號仍未減碼。11/05、11/06 單看 VIX 已達門檻，信用與產業廣度均未共同確認。

**後半段保留 UNKNOWN。** 第一個完整預警、是否有第二波下跌、是否完成半回補／全回補，以及截至 11/20 的未結事件市值，均因缺同口徑價格或帳值未能驗證。只有前五個收盤的完整訊號與 15 天 VIX 有證據。表中的開盤時間是最早下單時點。『有』表示 SPY 開盤行情已取得；無券商成交紀錄，缺口亦未以價格推定成交。

| 訊號日收盤（美東） | VIX 門檻 | 信用五日 | 產業跌破 100 日線 | SPY 低於 50 日線 | 完整預警 | 最早開盤 09:30（美東） | SPY 開盤價證據 | 次開盤原／早／分／合目標 |
| --- | --- | ---: | ---: | --- | --- | --- | --- | --- |
| 2026-11-02 | 未達 | -0.64% | 2/9 | 是 | 無 | 2026-11-03 | 有 | 100.00%／100.00%／100.00%／100.00% |
| 2026-11-03 | 未達 | -0.69% | 2/9 | 是 | 無 | 2026-11-04 | 有 | 100.00%／100.00%／100.00%／100.00% |
| 2026-11-04 | 未達 | -0.80% | 2/9 | 否 | 無 | 2026-11-05 | 有 | 100.00%／100.00%／100.00%／100.00% |
| 2026-11-05 | 達門檻 | -0.99% | 2/9 | 是 | 無 | 2026-11-06 | 有 | 100.00%／100.00%／100.00%／100.00% |
| 2026-11-06 | 達門檻 | -0.19% | 2/9 | 是 | 無 | 2026-11-09 | UNKNOWN | 100.00%／100.00%／100.00%／100.00% |
| 2026-11-09 | 未達 | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | 2026-11-10 | UNKNOWN | UNKNOWN／UNKNOWN／UNKNOWN／UNKNOWN |
| 2026-11-10 | 未達 | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | 2026-11-11 | UNKNOWN | UNKNOWN／UNKNOWN／UNKNOWN／UNKNOWN |
| 2026-11-11 | 未達 | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | 2026-11-12 | UNKNOWN | UNKNOWN／UNKNOWN／UNKNOWN／UNKNOWN |
| 2026-11-12 | 未達 | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | 2026-11-13 | UNKNOWN | UNKNOWN／UNKNOWN／UNKNOWN／UNKNOWN |
| 2026-11-13 | 未達 | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | 2026-11-16 | UNKNOWN | UNKNOWN／UNKNOWN／UNKNOWN／UNKNOWN |
| 2026-11-16 | 未達 | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | 2026-11-17 | UNKNOWN | UNKNOWN／UNKNOWN／UNKNOWN／UNKNOWN |
| 2026-11-17 | 達門檻 | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | 2026-11-18 | UNKNOWN | UNKNOWN／UNKNOWN／UNKNOWN／UNKNOWN |
| 2026-11-18 | 達門檻 | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | 2026-11-19 | UNKNOWN | UNKNOWN／UNKNOWN／UNKNOWN／UNKNOWN |
| 2026-11-19 | 達門檻 | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | 2026-11-20 | UNKNOWN | UNKNOWN／UNKNOWN／UNKNOWN／UNKNOWN |
| 2026-11-20 | 達門檻 | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | 2026-11-23 | UNKNOWN | UNKNOWN／UNKNOWN／UNKNOWN／UNKNOWN |

## 取得及限制

- Stooq 既有合法私人研究快照，12 組必要行情均到 11/06。新直接下載回傳瀏覽器驗證頁，官方近期日線下載顯示圖形驗證碼。電腦操作技能要求驗證碼當下另行確認，本單按發布規則保留缺值。 [官方近期下載](https://stooq.com/db/) · [已驗歷史檔](../us-stooq-browser-acquisition-20261107/REPORT.md)
- Nasdaq SPY 歷史介面回有樣本，條款限制擷取資料供分析軟體使用；該樣本未入帳或參與此診斷，探測時建立的本機樣本已移除。Market History 免費日線混入盤前盤後，無法證明與原規格的正規開收盤同口徑。 [Nasdaq 條款](https://www.nasdaq.com/legal) · [Market History 日線定義](https://getmarkethistory.com/docs/guides/historical-stock-market-data/)
- VIX 使用 Cboe 公開日收盤，全部時間以美東，股票開盤沿用 NYSE 通常日程。11/20 收盤訊號下一交易日為 11/23 開盤，該日行情在診斷窗之外。 [Cboe 指數史](https://www.cboe.com/tradable-products/vix/vix-historical-data/) · [NYSE 交易歷](https://www.nyse.com/trade/hours-calendars)

精確日訊號與原始行情留本機。以下是兩份輸入及結果指紋。

- 價格檔 SHA-256 `cebc2bab22fdda0149cbaa83b019eb1e0c4adb4bdf46694b92f8372ce14930b8`。
- Cboe 有限時段快照 SHA-256 `115db1d3733aeb3658318a00ed5285c9d7475adf029c2274b0de74a39a86e5d5`。
- 本機診斷 JSON SHA-256 `1c212932fa61b8308b2d5f8d284718da2087521dd0cef69ed274ec29edf345c5`。
