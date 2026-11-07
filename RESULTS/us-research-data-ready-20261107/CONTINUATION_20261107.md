# 004 原工單續辦｜優先驗證 QuantConnect 免費雲端歷史全市場資料

continuation_of: us-research-data-ready-20261107
user_instruction: Go next
dispatch_status: PUBLISHED_AWAITING_NATIVE_CONTINUATION
executor: C_AIStock_11
writer: C_AIStock_11
native_thread_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
scope: SAME_TASK_CONTINUATION
original_input_blob_sha: 9eb7cd9846fd3cecf81fa413ea06eb5f34da5967
previous_status: BLOCKED
previous_writer_stopped: true
success_gate: DATA_READY_TO_START_US_RESEARCH
budget: USD 0

## 使用者最新指令與重要架構修正

使用者要求「Go next」，並已明確要求**永遠零付費、資料建好能開始研究才算成功、避免A缺一點就找B拼補**。本回合不建新task_id、不重寫已受理INPUT、不改前次BLOCKED回執。請原C_AIStock_11在既有原生Codex thread續接同一任務，主Writer真實接受後才記RUNNING／原生驗證，不把GitHub發布當啟動。

**新關鍵發現：先試 QuantConnect 免費雲端原生資料研究，不把「免費下載整包到本機」當成使用者原話要求。** 004使用者真正目標是「免費且能實際在每天歷史股票池上研究動能、量能與均線」；若免費雲端已提供防存活者偏差的原生資料和同一回測引擎，不需要為個人本機建置完整SIP archive而付費或盲目拼補。使用者並未授權付款。研究程式／決策規則繼續以004 GitHub為原始碼權威；資料商受限原始行情留在其合法雲端、不倒灌GitHub。

本輪官方來源（2026-11-07查核）：
- QuantConnect free tier：1 free backtest node + 1 free research node; US equities cloud data/backtests free. https://www.quantconnect.com/docs/v2/cloud-platform/organizations/tier-features ; https://www.quantconnect.com/pricing
- QuantConnect/AlgoSeek US Equities：1998起每日SIP，聲稱survivorship-bias-free，結合US Equity Security Master處理拆股、配息、代號變更；雲端使用free，本機完整資料下載需付費。 https://www.quantconnect.com/data/algoseek-us-equities ; https://www.quantconnect.com/docs/v2/writing-algorithms/datasets/algoseek/us-equities
- QuantConnect US Equity Coarse Universe：1998起每日當時股票池及當日price/volume，約8,000檔/日、總歷史約30,000檔。 https://www.quantconnect.com/docs/v2/writing-algorithms/datasets/quantconnect/us-equity-coarse-universe
- QuantConnect daily dynamic liquidity-universe篩選/重播： https://www.quantconnect.com/docs/v2/writing-algorithms/universes/equity/liquidity-universes
- 注意：Morningstar fundamental universe依官方說明不含ETF、ADR與OTC；不能拿它冒稱股票＋ADR＋ETF覆蓋。 https://www.quantconnect.com/docs/v2/writing-algorithms/universes/equity/fundamental-universes

## 這輪自行做到的具體工作（不得逐項重新問GO）

1. **先查免費方案能否實際執行所需研究，而非只查宣傳頁**：正常官方瀏覽器/合法免費帳號登入（無既有使用者憑證不得冒充或自行填姓名、稅務居住地、信用卡/KYC）。確認Free組織可建雲端項目、使用AlgoSeek日線、US Equity Security Master、daily universe、研究/回測節點，且不須訂閱或付費。新帳戶必要本人確認/身分條件，精確回報，不越權；可離線準備驗證程式並排除其他無關來源。
2. **用一個主資料來源**：QuantConnect Cloud作行情+主檔+選股候選首選，不再 Stooq→DoltHub→Kibot補洞。僅原已存市場和事件樣本作獨立驗證，不將多資料商調價價量混成單一正式主檔。
3. **可重播最小真實實驗**：在2017、2020、2023、2025幾個歷史日期，證明歷史前一交易日可知的當日股票池、普通股+ADR+ETF分類、上市/退市/改碼/IPO與成交量都遵守實際日期；提供同期間最小4日的成功ticker/退市例/NYSE與Nasdaq/NYSE Arca ETF對照。用初始USD5、20d平均成交額USD10m等候選條件；計算動能/volume/20、60、120、252d均線與真實Top-N排序，試USD5m/10m/20m的敏感度；不得用事後完整年度排序。
4. **原研究範圍不可偷縮**：Nasdaq/NYSE普通股、合格ADR、主要ETF交易所（含NYSE Arca）、2016暖機、2017–2025、2026封存；QC Fundamental不含ETF/ADR，必須以資料供應商的原生證券類別或另一個同一平台正式資料族群提供實際ETF/ADR歷史證據。如果不能，明列該類別尚未驗，而不能宣告整體READY。已退市或曾被其他公司重用的代號使用穩定Symbol SID，不同公司不得串接。
5. **資源/授權可行性**：Free plan 1 node/研究node、回測/研究結果擷取、免費WEB IDE、不能透過需付費的CLI/API偷渡。核實GitHub與雲端程式的可重現同步方式（若需人工UI部署，預備確切檔案與UI步驟），雲端受限原始價量不可下載後散布。若單次全市場篩選超Free RAM/回測限制，嘗試逐年/有界分段但保持同一資料身分與共同全期檢查，不因免費額度限制宣稱計算完成。
6. **實際結果交件**：成功才標 DATA_READY_TO_START_US_RESEARCH；給出原生免費方案及資料identity、可重播Python/Lean研究入口、歷史四日期真實股票池/信號排序產物、成本0、風險/授權/ETF/ADR驗收、source commit/CI回執。若來源在免費方案使用上**客觀失敗**，保留實際授權/節點/資料FAIL並一次比較至多一個備用「免費雲端全期SIP+歷史PIT」來源；不可回到多商逐檔拼補。只有在證據表明無合格免費主來源時，回報具體不可解缺口與最接近0元可研究路徑；不虛構可開始研究。

## 權限和完成真實性

- 不付費、不開試用自動扣款、不給信用卡、不入金、不實盤、不登入未授權帳戶、不繞反機器人、不散布受限原始數據。
- 保留前次報告的BLOCKED、STATE和接受輸入SHA，不事後竄改。原Codex只更新本TASK的延續章節和REPORT的本輪真實結果；任何GitHub變更需原同Repo單Writer及測試。沒有原生工具/帳號就如實標記，而非假定已在QuantConnect跑過真歷史資料。
- 本檔只為使用者GO後的**同task續辦指示**，不是已原生執行或已驗收證據。
