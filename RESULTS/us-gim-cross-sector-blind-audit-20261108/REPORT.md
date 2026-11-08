# GIM 跨產業事件與增量價值

**DECISION_READY｜I 的風險控制流程已驗，跨事件報酬增量未建立。**

- 依預先提交的 SEC 抽樣規則，保留半導體及電力各兩件，共四事件、三個不同交易窗。抽樣依申報欄位和日期，沒有按漲跌換例。公司是事後指定的小池，兩個 1 月事件共用行情，樣本不足以估計勝率或跨產業 alpha。
- NVDA AI Diffusion 案加入 I 後，第 5、9 個交易日比基準少 0.59、0.94 個百分點，第 10 日才反超 0.80 個百分點。同窗另有 DeepSeek R1 發布。兩個負對照在無 G 壓力時，錯誤減碼也碰巧少虧。I 對確認的風險有執行價值，保留為風險上限，不用來增加報酬分數或提高部位。
- 免費來源足以做時點事件重播、持股穿透、財報及本機未調整價比對。連續完整事件與發行人快照還有缺口，2017–2025 只報連續 ETF 持有基準。2026 行情保持封存。

## 抽樣和當時可得資訊

價格載入前先提交 [規則](SAMPLING.md)（`689a8c5`）及 [四個入選 accession](EVIDENCE.json)（`c8bdf81`）。SEC 歸檔索引的 NVDA 分頁終於 2020，CEG 無舊分頁，本輪兩家 2024-01 至 2025-09 由目前 submissions 索引覆蓋。公司與同期持股是受限診斷池 RETROSPECTIVE_CONDITIONAL。10 個交易日為預先固定主窗。第 5、9 日只用來診斷主結果的形成，沒有重選終點。 [SEC 公開資料 API](https://data.sec.gov/)。

| 事件 | 可核證公開日期／時間（ET） | 首個模型交易日 | 當時 I 決策 |
| --- | --- | --- | --- |
| CEG PJM 容量拍賣 | PJM 2024-07-30，時分未知。SEC 17:15:54 | 2024-07-31 | 17,500 MW 通過，2025-06-01 生效，收入與核能稅抵減須合併評估。已證實得標，維持事件權重，覆核下一財報。 |
| CEG Calpine 併購（7.01 對照） | 公司 2025-01-10 06:52，SEC 06:57:45 | 2025-01-13 | 已簽具約束力的協議，交割與經濟結果仍取決於監管及整合。不將併購標題視為已發生損失。 |
| NVDA AI Diffusion | 2025-01-10 聯邦公報公開檢閱，時分未知。BIS 1/13 公告，NVDA 1/17 16:59:50 提交 8-K | 2025-01-13 | 法規框架已公開，合規期限仍在未來。公司先前已公開揭露受限制的加速晶片，足以作個股風險管控。8% 為研究上限假設，損失未確定。 |
| NVDA 財報（2.02 替代對照） | 2025-02-26 約 16:20 公司公布，SEC 16:21:32 | 2025-02-27 | 一般財報公開，留給 M 更新。固定的事件前 M 財報資料截止點保留，避免把新財報當成 I 的加減碼。 |

來源：[PJM 拍賣](https://insidelines.pjm.com/pjm-capacity-auction-procures-sufficient-resources-to-meet-rto-reliability-requirement/) · [CEG 受理及原件](https://www.sec.gov/Archives/edgar/data/1168165/0001868275-24-000045-index.htm) · [Calpine 公司公告](https://investors.constellationenergy.com/news-releases/news-release-details/constellation-acquire-calpine-creates-americas-leading-producer) · [聯邦公報公開檢閱日期](https://www.govinfo.gov/content/pkg/FR-2025-01-15/pdf/2025-00637.pdf) · [NVDA 先前出口曝險](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000316/nvda-20241027.htm) · [NVDA 8-K](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000007/nvda-20250113.htm) · [NVDA 財報受理](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000021/0001045810-25-000021-index.htm)。

## M、ETF 與行情覆蓋

- **ETF。** SPY 2024-03-31 快照（5/30 公開所用半年報）中，NVDA 5.06212%、CEG 0.13384%；2024-09-30 快照（11/27 公開所用年報）為 6.13465%、0.16694%。2/27 的較新 N-PORT 在 12:20:27 ET 受理，開盤用舊版。權重為申報個股價值除以當期淨資產，按日期生效。每案事件日有前置快照，實際每日持股權重仍 UNKNOWN。 [3 月半年報](https://www.sec.gov/Archives/edgar/data/884394/000119312524150143/d717241dn30d.htm) · [9 月年報](https://www.sec.gov/Archives/edgar/data/884394/000119312524266771/d814670dn30d.htm) · [12 月快照後續申報](https://www.sec.gov/Archives/edgar/data/884394/000175272425043826/0001752724-25-043826-index.htm)。
- **M。** 用當時已有的原始 accession 對比同期間。CEG Q1 營收 $6.161B 對 $7.565B，現金流率代理 −23.71% 對 −21.07%，觸發直接持股上限 6%。CEG 前九月營收 $18.186B 對 $19.122B，但率由 −20.15% 改善至 −18.06%，無限額。NVDA 九個月營收 $91.166B 對 $38.819B，率由 40.64% 增至 49.69%，無 M 限額。此處只驗證營收與營業現金流扣資本支出。TTM 稀釋 EPS 採原申報、年度加今年 YTD 減去年 YTD，NVDA FY2024 的 11.93 除以 10 以校正 2024 年拆股。未調整前收配 TTM EPS 只在本機估 P/E，沒有設選股閾值，整體 M 保留 PARTIAL。 [CEG Q1](https://www.sec.gov/Archives/edgar/data/1868275/000186827524000026/ceg-20240331.htm) · [CEG Q3](https://www.sec.gov/Archives/edgar/data/1868275/000186827524000069/ceg-20240930.htm) · [NVDA Q3](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000316/nvda-20241027.htm) · [NVDA 原年報](https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm) · [NVDA 拆股](https://investor.nvidia.com/files/doc_downloads/2024/06/nvidia-2024-stock-split_faq_investors.pdf)。
- **交易資料。** CEG 2022-02-02 開始一般交易，未採用代理檔中先前日期。以 Stooq 調價代理做研究主重播，不另外入帳股息。另以 Kibot 官方訪客未調整日線做本機隔離抽查，CEG、NVDA 各有 160 列、覆蓋四窗，SPY 使用既有相同來源。另將 CEG 8/12、3/7 與 NVDA 3/12 股息入本機應收，依公告付款日入帳，未計預扣稅。Kibot 原始及衍生價格結果限本機。Nasdaq 歷史 API 探查逾時，開盤代理及歷史停牌未獲交易所級完整認證。 [CEG 掛牌](https://investors.constellationenergy.com/news-releases/news-release-details/constellation-launches-largest-us-clean-energy-company-after/) · [CEG 權益](https://investors.constellationenergy.com/stock-information/dividends-splits) · [NVDA 股息](https://nvidianews.nvidia.com/news/nvidia-announces-financial-results-for-fourth-quarter-and-fiscal-2025) · [Kibot 訪客使用](https://www.kibot.com/api/api-access.html) · [授權](https://www.kibot.com/license.html)。

## 同帳戶結果

每窗以 $100,000 建立同起始部位，SPY／NVDA／CEG 目標 70／15／15。窗間重設，無合計報酬。帳本按普通股股數、現金、成本、實際可用買力及 T+1 應收／應付運算。交易以開盤代理配單，費用為富邦公開牌告情境 25 bps／side、賣出按交割日 Section 31，滑價測 0／10／25 bps。核心代理調價和模型開盤與真實券商成交有差距。表列 10 bps，回報相對事件前收盤，已含窗內情境費用。

| 10 日窗 | G 回報／MDD | G+I 回報 | G+M 回報 | G+I+M 回報 | 一律減碼回報 |
| --- | ---: | ---: | ---: | ---: | ---: |
| CEG PJM 7/31–8/13 | +3.4824%／−7.9253% | +3.4824% | +3.6405% | +3.6405% | +3.6089% |
| CEG Calpine 1/13–1/27 | −1.2301%／−7.6487% | −1.2301% | −1.2301% | −1.2301% | −0.5393% |
| NVDA AI Diffusion 1/13–1/27 | −1.2301%／−7.6487% | −0.4300% | −1.2301% | −0.4300% | −0.4300% |
| NVDA 財報 2/27–3/12 | −8.8819%／−10.3820% | −8.8819% | −8.8819% | −8.8819% | −7.2827% |

- **NVDA 事件委託。** 1/13 目標 SPY 70% 對 NVDA 的間接權重 4.2943%，直接目標降至 3.7057%。賣 71 單位 NVDA，費 $23.25，淨應收 $9,172.84，1/14 才入可用現金。CEG 57、SPY 119 單位未因 I 改變。首日收盤穿透曝險由 17.77% 至 8.03%，略高於目標是收盤相對價格漂移。滑價 0／10／25 bps 時，十日增量 +0.8086／+0.8001／+0.7872 個百分點。第 9 日仍落後 0.9423 個百分點，第 10 日的反轉與同窗其他新聞無法分離。 [DeepSeek 1/20 公告](https://deepseek.com/en/news/deepseek-r1/)。
- **G×I。** 1/13–1/15 人為壓力將 G 目標降為 50%。G 組賣 43 NVDA，G+I 賣 55。1/16 G 恢復後，G 買回 51 NVDA，G+I 因 SPY 間接曝險隨核心恢復，反而再賣 17；G+I 窗內比 G 好 1.5430 個百分點。壓力為外加條件，不是歷史市場信號。
- **G×M、I×M。** PJM 無壓力時 M 賣 55 CEG，收盤實際穿透 5.78%，對 G 多 0.1582 個百分點。外加壓力後，G+M 相對 G 反少 1.7531 個百分點，表示跌後重入與個股上限有經濟交互。I 因已驗得標無追加限額。NVDA 上限來自 I，而 M 在既有財報不觸發，故四組沒有證出獨立 I×M 加成。
- **兩個負對照。** 1 月併購與 2 月財報窗，常態下一律減碼分別碰巧少虧 0.6908 與 1.5992 個百分點。2 月外加 G 壓力後，一律減碼反比 G 少 0.2019 個百分點。這些結果說明個股減碼的報酬正負可能只是曝險與路徑，不能用正短窗證明事件判對或用負短窗證明事件分類錯。

2017–2025 USD100,000 連續代理帳本只比較長抱 SPY／QQQ，無外部現金流、無槓桿。SPY 期末 $348,570，CAGR 14.88%，MDD −33.69%；QQQ $546,145、20.76%、−35.12%。兩者均為調價代理的公開牌告情境。本輪四事件不構成全期事件母體，時點 M 與每期 ETF 穿透也未連成完整日曆，因此不估 GIM 的 2017–2025 CAGR。已淘汰的 SPY 126 日＋VIX25 防禦沒有重跑。

## 事件維護與下一個決策

事件版本以發行人和事件 ID 登錄，帶來源、日期、覆核日及 supersedes。回放只認上一日以前的已公開資料。重複版本不會新增動作，來源衝突、已確認風險逾期或來源失聯須覆核並暫停相關新增，維持 UNKNOWN 的 ETF 穿透不補零。一般財報覆核逾期不會自動觸發風險限額。5/13 BIS 表明不執行 AI Diffusion，事件可從 5/14 關閉。但 4/15 另有 H20 出口許可限制，5/14 發行人仍為 KEEP_ISSUER_CAP。Calpine 的後續合約及部分核准未證成 2025 交割。本輪增量更新、重複、衝突、逾期、來源中斷及獨立事件解除有測試，來源獲取為 MANUAL_ONLY。可在持有發行人發布日做一次 SEC/IR 查核，事件活躍期間每週覆核狀態，ETF 報告發布時更新快照。 [BIS 不執行](https://www.bis.gov/press-release/department-commerce-announces-rescission-biden-era-artificial-intelligence-diffusion-rule-strengthens) · [H20 8-K](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000082/nvda-20250409.htm) · [Calpine 後續申報](https://www.sec.gov/Archives/edgar/data/1868275/000186827525000092/ceg-20250930.htm)。

下一個單一決策是**I 先留在持倉風險控制；以 QQQ／SPY 長抱為基準，另驗可持續提高複利的衛星選擇規則**。若要賦予 I 選股或增持權重，先在預先抽樣、互不重疊的事件窗加入同波動但無事件的曝險對照，並固定評價及成本後再檢驗。

## 重跑與證據

[抽樣](SAMPLING.md) · [事件與 PIT 欄位](EVIDENCE.json) · [來源與 SHA](SOURCES.json) · [重播程式](../../tools/replay_gim_cross_sector.py)。

```powershell
$d = 'DATA/local/us-gim-cross-sector-blind-audit-20261108'
New-Item -ItemType Directory -Force $d | Out-Null
foreach ($cik in '0001045810', '0001868275') {
  curl.exe -fSL "https://data.sec.gov/submissions/CIK$cik.json" -o "$d/CIK$cik.json"
}
python -m tools.replay_gim_cross_sector DATA/local/us-stooq-browser-acquisition-20261107/d_us_txt.zip $d
python -m unittest discover -s tests
python tools/governance.py
```

公開代理 120 組短窗、20 組授權限制的本機未調價抽查、兩個連續 ETF 基準。逐日狀態、目標及持倉、票數、現金與交割留本機 JSON。55 項測試通過。SEC 申報原件可經瀏覽索引核對，直接下載端回 403 的原件保留 raw SHA UNKNOWN；原件替代副本、SEC 事實 API 與規範化重播輸入各自留雜湊。未使用 2026 行情、未下單、未花費資料費。
