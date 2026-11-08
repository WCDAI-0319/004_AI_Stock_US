# 004 C1｜三種獨立長期複利機制與交互：事前登錄

task_id: us-c1-quality-semiconductor-riskbudget-batch-20261109
status: PREREGISTERED_BEFORE_NEW_OUTCOME_CALCULATION
research_phase: C1
research_window: 2017-2025
warmup: 2016
holdout: 2026_SEALED
cash_account: USD100000_SINGLE_CONTINUOUS
budget: 70pct_QQQ_CORE_30pct_SATELLITE
model_purpose: EXPLORATORY_RESEARCH_ONLY
no_auto_adoption: true

## 既有失敗候選清算（本單只讀不重算舊矩陣）
- M完整111檔 PIT: `a996ced` 已判 `C1_M_UNIDENTIFIABLE_CLOSE_FOR_CURRENT_FREE_DATA`。僅保留舊窄池的條件式結果，不再逐股補財報/缺價、不得冒稱品質股alpha。
- G袖套減碼：`2215759` 全期B較C/D好但後段、回撤不支持；不重跑減碼排序/原G閾值。
- I出口事件固定20日：`00aeea3` A無I19.29%，減XLK5/10pp為19.17/19.06%，不追調窗長/事件時點。
- G防禦BIL/SHY：`d90717c` 同一風險路徑G0 17.54%、BIL17.40%、SHY17.41%，新增成交/交割成本抵銷收益；不再掃新債券期限或佣金。
- ETF B短線動能輪動、舊G全退與高頻改參亦為負例。本單不可將任何上述規則改名變成本次新候選。共同可信代理基準：QQQ長抱~20.76% CAGR；70%QQQ+10%XLK/XLI/XLU無G季調19.29%，相關來源/雜湊須在新回放前核實。

## 三個獨立、機制不同且不靠擇時的假說
H1【M：基本面品質指數治理】已在2016年前存在的 `QUAL` (iShares MSCI USA Quality Factor ETF, inception 2013-07-16)使用發行人/指數方的獲利能力、負債及盈餘穩定性規則形成可持續的企業品質代理，可能在相同30%衛星資本內對SPY或標準產業 ETF 產生高於成本的風險調整增益。與先前企圖重建111檔個股PIT不同，這是**實際可買的歷史ETF指數機制**，不能宣稱基金持股與因子方法在2016每天已知，除非核當年公開prospectus/規則。若基金方法在研究期有重大變更須列時點；只有現代2026 factsheet不能證明2016品質評分。H0: 品質與大型成長ETF共振、既有費用/風格不同而未產生增量。
官方基金身份: https://www.ishares.com/us/products/256101/ishares-msci-usa-q 。當期方法與基金持股仍須由C11查證。

H2【M：半導體製程供應鏈/資本支出複利】`SOXX` (iShares Semiconductor ETF, inception 2001-07-10) 是早已存在、涵蓋半導體設計／製造/設備價值鏈的基金。長期製程難度及加速運算資本開支帶來的產業定價/規模經濟，可能在30%衛星提高複利，但亦可能是QQQ科技beta疊加、估值及高集中風險。以**2016當期可得投資論點與基金產品身分**作歷史可投資性邊界；本次在已曝光2017–2025視角做的事後SOXX選擇只能標 `RETROSPECTIVE_CONDITIONAL`，不能稱當年預見AI贏家。H0: 扣掉高beta與科技集中度，不存在可認證alpha，回撤/容量不可接受。
官方基金身份: https://www.ishares.com/us/products/239705/ishares-semiconductor-etf-soxx 。必核過去股別/拆股及指數變更，調整日線不能被當做實際已入帳股息。

H3【G：結構性跨產業風險預算】不以價格觸發退場/買回，不改總股票100%與70/30；G 僅依**2016已完成交易日**的XLK、XLI、XLU每日收盤報酬已實現波動率作單次固定風險上限，2017–2025整個研究期使用 `w_i=0.30*(1/sigma_i)/sum(1/sigma_j)` 對3個衛星分配。需要當時完整2016日線、正波動率、沒有使用2017後收益更新任何參數。這是風險資本分散/避免風險集中，而不是此前失敗的G市場Red減碼。H0: 單一年份波動率結構不穩，預算雖減MDD但拖累複利；若只改善beta需明說。

三假說無論如何不得更動先前已封存規則或再掃窗口、商品、權重以令結果變正。M只負責基金品質/產業基本面原理，G只負責預先固定風險資本約束；Allocation只計算已決定權重，Trading只處理季度下單/交割，I本輪關閉。

## 預登錄帳戶與交互，固定不擇時
A：70%QQQ+10% XLK+10% XLI+10% XLU，季度再平衡，**直接驗與前案的完整帳本parity**。
A2：70%QQQ+30%SPY，無品質/半導體偏好，衛星廣泛市場對照。
B（H1）：70%QQQ+30%QUAL，季度再平衡，不按近期信號選基金。
C（H2）：70%QQQ+30%SOXX，季度再平衡；不得偷改成SMH、XSD或挑事後表現最佳。
D（H3）：70%QQQ+30%以固定2016逆波動率分派於XLK/XLI/XLU，2017起僅季調回目標，不每季/每年優化權重。
E【H1×H2交互】70%QQQ+15%QUAL+15%SOXX，**等權固定**以檢驗品質與半導體產業資本投入能否抵銷彼此回撤，與B/C同比投資預算比較。
F【H2×H3交互】70%QQQ+30%依固定2016逆波動率於SOXX/XLI/XLU分配，使用與D同一G決策公式及事件時鐘（完全不擇時），檢驗半導體單產業風險集中與G預算的交互。不能用C/D的績效事後挑F是否跑。
QQQ/SPY完整長抱仍為同引擎參考。只要B/C/SOXX/QUAL真正歷史價格缺一，就如實標該臂 `SOURCE_LIMITED`，只執行已足夠合法的A/A2/D/參考組和可行候選；**不得事後替換代號、刪除失敗臂或把缺項隱藏為零**。若兩個M候選都不能合法回放，本單記 `C1_NEW_CANDIDATES_SOURCE_LIMITED` 並以D的全年實算+對應已確認資料缺口的組合材料性結論結案，而非只補基金新聞/檔案。

## 公平計算及材料性
2016只用於暖機及G波動率估計，2017-01開始至2025-12-31不斷帳USD100000，全額複利，無外部入/提款/借款/放空。富邦美股複委託公開單邊25bps佣金+適用Section31，滑價10bps主情境、0/25bps敏感度，使用既有市場成交/銀行入帳T+3/T+2/T+1及下一市場開盤代理，整股/買力同口徑。所有ETF季調同一日與同規則，除G預先固定2016權重差及METF身份，絕無額外短線交易/獨立Trading訊號。
價格來源為既有本地合法研究ZIP `DATA/local/us-stooq-browser-acquisition-20261107/d_us_txt.zip` (已保存原 SHA `cebc2bab22fdda0149cbaa83b019eb1e0c4adb4bdf46694b92f8372ce14930b8`)；此前沒有確立QUAL/SOXX在2016–2025完整源可用，C11必須在跑正式新結果前核成交日、基金成立與拆股/成分/調價和來源可公開權，不可以借2026現價倒推2017。若新ETF資料取得被來源條款拒絕，停止該來源，不盲重試、更不購買。
每年2017–2025的同成本NAV/年回報、CAGR、MDD、谷底恢復、換手/票數/總成本/平均現金/已實現曝險/最大單基金曝險、ETF間相關/QQQ與SOXX重疊、2018/2020/2022下跌與2023/2025恢復、beta和科技因子承擔/相同風險預算下增益，以及每個機制在2017–2021 vs 2022–2025既曝光分段的符號；不得以既有期末SOXX大漲便宣稱個股alpha或2017可預見。必要時同風險匹配但不可借款/槓桿或不恰當事後重估曝險；不能比較不同Beta後硬說純alpha。
一次交包含A/B/C/D/E/F+QQQ/SPY（可合法者）逐年表、因果/交互比較矩陣（H1 vs A2、H2 vs A、H3 vs A、E vs B/C、F vs C/D）、前後段/成本敏感度及Pareto。不能把2017–2025已曝光樣本分割冒稱獨立新OOS，也不能調到達成>50%才停。

## 固定保留／淘汰標準
`KEEP_C1_ETF_MECHANISM_CONDITIONAL` 針對**每個機制分別**：新帳本實算可重現，主滑價與25bps方向穩健；相對同30%衛星資本、同2016可投資池公平參考有正向淨終值且無不可接受MDD/集中度風險，前後期沒有完全由單一暴露或價格/因子幸存者造成的顛倒；能分清產業beta與真策略增量。只保留待C2驗證的 `EXPLORATORY_PROXY` 或 `RETROSPECTIVE_CONDITIONAL`，不自動升正式Champion。
`REJECT_C1_ETF_MECHANISM`：扣費後劣於同資本對照、成本/風險/集中過大、前後段/風險歸因不支持持續性，或績效顯然是未被證成的2026角度事後挑產業。若都失敗，QQQ及原70/30長抱仍為可信代理基準。
`C1_NEW_CANDIDATES_SOURCE_LIMITED`：必需的基金合法日線/2016身份/方法、稅費/公司權益失真有已證材料性、且不能合法識別，交可算臂的新多年度結果及明確受影響預算/期間/若變更方向可能翻轉結果；不得只交source coverage或繼續逐股補洞。
任何負結果結案後同單Writer停止，004仍 `ACTIVE_C1_COORDINATOR_CONTROLLED`；只有總管能fresh讀回後派新task。2026封存、不得付費/實盤/改002/003/總表/停止的風控。
