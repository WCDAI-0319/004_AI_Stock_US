# 主線與順序

## 2026-11-19 使用者核准名單與部位管理

目前核准名單為 **QQQ、SMH、SPCX、LLY、ETN、VRT、BNTX、AMGN**。策略在核准範圍內決定各檔目標權重與股數，以及進場、加碼、減碼、退出和回補的時機；目標可為零，按既有交易與交割限制保留現金。名單及各次新增的生效日期由使用者確認。跨檔持股重疊、成交成本、買力及回撤一併評估。

AI、半導體、資料中心電力、太空、減重藥、抗癌藥及相關領域可提出新候選，交證據、關注原因、風險及與名單重疊程度。**使用者明確確認後才加入策略名單**；候選建議本身不生成部位或委託。此節接替歷史 Top20→Top10、五檔年度命中與財測事件選股提案的優先順序。

研究先用同名單對照等權與依風險調整股數，配對持有與進出場，沿用 SPY／QQQ／SMH 及相同成本。先看費後增量、回撤、年度一致性與換手，再決定下一版。現今核准名單的歷史回播按已知名單研究處理，交易日期、上市資格與各次核准身份分列。首輪已完成 [2022–2025 七檔交叉回測](../RESULTS/us-fixed-approved-position-sizing-20261119/REPORT.md)；2026 仍按既定封存流程。

## 2026-11-18 年度選股目標｜ETF 與產業主線

使用者指定 004 在 2026 年要能選出 QQQ、SMH、SPCX、LLY、ETN，也要能找到 AI、半導體、電力、減重藥、抗癌藥的其他機會。年度目標按「每檔至少一次由規則選入研究 Top10」計數，分別列 Top20／Top10 命中、首次合格季與遺漏原因。每自然季交 ETF＋個股合計 Top20、研究 Top10 和入選理由，使用者保留最終選擇。

| 選股路徑 | 下一個交付 |
| --- | --- |
| 股票型 ETF（QQQ、SMH） | 接回可競選的 ETF 母體，以同類基金的曝險、可交易性、相對強弱等證據排序；在合併榜揭露跨類別排序口徑，另保留同成本的 SPY／QQQ／SMH 基準比較。 |
| 新上市個股（SPCX） | 核對真實上市與首次可投資日期。以舊年度同類新股驗證事前固定的較短歷史窗口與流動性、公開文件及營運門檻，僅在合格季參與當季競選。 |
| 個股與業務主線（LLY、ETN 及同業） | 納入可追溯的業務分部／產品證據，分辨營收、獲利、訂單及未商業化藥物里程碑等不同口徑。補足 AI、半導體、電力、減重藥、抗癌藥等主題的當時合格母體，逐季公布各主題同業、資料覆蓋與排名，保留稀疏及未知的證據。 |

[11/18 研究報告](../RESULTS/us-routing-fundamental-leadership-screen-20261118/REPORT.md)已顯示兩檔 ETF 本輪只作基準、SPCX 需處理上市與暖機、LLY／ETN 的業務資訊抽核尚未進入排序。下一批先在 2017–2025 用可用歷史資料試驗「原個股排序／加入可競選 ETF」及必要的新股／產品證據增量，固定持有時鐘與成本，交入池、財務證據、排名和費後比較。使用者指定標的作診斷樣本，入選仍由同類通用規則決定。各主題同樣沿歷史當時資料取樣。

依 [2026 封存與解封政策](../DATA/2026_SEAL_POLICY.md)，先完成歷史驗證並固定規則、參數、資料與評價方法，再做一次具名、已部分曝光的 2026 驗收。年度交付須列五檔命中數及每檔落在未上市、暖機、資料、資格、Top20 或 Top10 哪一關，以及各主題同業候選與費後基準差距。單季是否合格以該季資料截止日判斷，並註明可驗的交易期間。獨立的股票型 ETF、個股和新股候選路徑接受共同歷史比較；命中數與費後績效各自驗收。


## 2026-11-17 連續研究工作包：品質先入池的季度Top20→Top10
使用者要求「不要一直停，直接跑長期研究」。新[INPUT](../RESULTS/us-quarterly-quality-first-longrun-20261117/INPUT.md)／[TASK](../RESULTS/us-quarterly-quality-first-longrun-20261117/TASK.md)／[STATE](../RESULTS/us-quarterly-quality-first-longrun-20261117/STATE.md)由原C_AIStock_11沿原thread接手；受理後在同一包連續做兩輪有限研究及必要修錯、交互／時間與成本穩健性，最多12個不同策略假說，負結果轉預定分支，無需每個小checkpoint另等GO。到整包實算與採納／拒絕結論才結案，真正外部權限／合法來源阻塞只停受影響分支；不以無限掃參取代研究。
先財務／品質資格，再形成每季ETF＋個股合計Top20與研究Top10；擴充只補材料性當時來源，缺品質資料股票留副表、不冒稱績優。交2024–2025八季、最長可證時窗、母體×排序×去重與三ETF對照，AI／半導體缺席原因明列；使用者最終名單留白，暫不做配置掃參。
前案TASK／STATE已交付且writer_stopped:true；原端再核宿主在途。新單PUBLISHED_NOT_ADMITTED，原生受理／開算UNKNOWN；本環境無原C2／C11 thread喚起工具，不把發布當已開跑。2026封存、正式帳本／排程／FREEZE／Champion／LIVE不切換。此節是當前工作入口，下方舊待受理／停止為歷史；真實進度以新TASK／STATE為準。


## 2026-11-16 最新澄清與接續：每自然季Top20→Top10
使用者已明示目前討論「每一季Top20到10」，本輪授權派工。後續先交2024–2025八季ETF＋個股合計Top20、研究建議Top10、逐檔理由與同母體固定季持有選股效果，供使用者定當期重心／最終名單；期內候選固定，權重／股數不是本輪範圍。舊半年度表保留歷史；Top3／63交易日設計只作內部診斷，不能代替季度主表。不得把單純漲幅叫已驗績優，先專注選股，暫不做配置／輪動／風控掃參。
[原C11完整接續需求](../RESULTS/us-halfyear-expanded-candidate-menu-20261114/QUARTERLY_TOP20_TOP10_REQUEST_20261116.md)已登記。原TASK／STATE仍writer_stopped:false，故新實驗未正式發布／受理／開算；原C11安全決策點保存收尾與真正停止後，既有發布者沿契約正式另單，再由原C11受理。保留原固定INPUT／回執，不雙跑。此需求已獲使用者授權，普通接續無需另等GO；本環境無原thread喚起工具。復用既有擴充來源，只補材料性缺口，2026封存、正式帳本／排程／Champion不切換。本節優先於下方半年及舊待受理敘述。


## 2026-11-16 最新優先順序：先專注選股

使用者明示「美股現階段先專注選股」。沿004個股／股票型ETF及每半年由使用者定重心的範圍，優先研究候選母體、可用資料與排序對未來持有報酬／交易品質的增量；半年漲幅榜僅作基線，不稱績優認證。先復用已測方法、固定同母體／持有／成本比較，再設少量有新增資訊的方法，必要資料按材料性補；暫不擴大配置／輪動／風控掃參，也不把003的Plan A/B數字目標移植到004。2026封存及原SPY／QQQ／SMH比較、正式採納邊界保留。

[原C11接續需求](../RESULTS/us-halfyear-expanded-candidate-menu-20261114/SELECTION_FOCUS_20261116.md)已登記，尚無本批受理／開算證據。原TASK／STATE仍active，沿原Writer在安全決策點收尾接續；不改固定INPUT／受理快照，不重置原單、不開第二Writer，超出原INPUT的新方法須真停止後按原程序另單發布。此為使用者新優先序，舊研究成果保留。本節優先於下方舊待受理敘述；實際生命週期以各TASK／STATE為準。


## 2026-11-14 已授權新工單：半年擴充候選菜單

復用既有免費資料並只補必要缺口，擴充股票型ETF與跨產業個股四期Top20，另列研究端建議Top10，供使用者決定半年固定候選重心。 [TASK](../RESULTS/us-halfyear-expanded-candidate-menu-20261114/TASK.md)／[INPUT](../RESULTS/us-halfyear-expanded-candidate-menu-20261114/INPUT.md)／[STATE](../RESULTS/us-halfyear-expanded-candidate-menu-20261114/STATE.md)。前案us-four-halfyear-ranking-extract-20261113已核TASK／STATE完成並停止；新單PUBLISHED_NOT_ADMITTED，原C_AIStock_11唯一Writer，原生受理／執行UNKNOWN，本環境無原thread呼叫工具。2026封存；正式帳本／排程／Champion不切換。此為既有階段的具體交付，非升階；下方舊發布敘述以各單最新STATE／TASK為準。


## 2026-11-13 新工單：近四期ETF／個股排名

提取2024上／下半年及2025上／下半年四期既有ETF／個股候選排名及策略實際選入，交可直接供使用者選擇的表。 [TASK](../RESULTS/us-four-halfyear-ranking-extract-20261113/TASK.md)／[INPUT](../RESULTS/us-four-halfyear-ranking-extract-20261113/INPUT.md)／[STATE](../RESULTS/us-four-halfyear-ranking-extract-20261113/STATE.md)。原C_AIStock_11唯一Writer，新單已發布待原生受理，2017–2025，2026封存。


## 2026-11-13 最新工單：ETF主體與個股機會續研

復用合法既有資料與帳本，交ETF主體及個股機會的具體改進／完整連續帳戶、三ETF比較與可核負結論，並只補材料性資料缺口。 [TASK](../RESULTS/us-c2-etf-stock-opportunity-continue-20261113/TASK.md)／[INPUT](../RESULTS/us-c2-etf-stock-opportunity-continue-20261113/INPUT.md)／[STATE](../RESULTS/us-c2-etf-stock-opportunity-continue-20261113/STATE.md)。原C_AIStock_11唯一Writer；前案停止，新單已發布待原生受理，宿主即時狀態UNKNOWN。2017–2025研究，2026封存；不改正式帳本／排程、不LIVE。


## 2026-11-13 接續工單已發布：ON價格與權益材料性

ON關鍵價格／權益材料性。先核MU／NVDA／GE／EXC實際資格及持股事件，復用官方證據，將必要修正接回ON／OFF及ETF完整績效；來源不足交有依據的影響範圍。原C11唯一Writer，ETF主力／v3.4維持。 [TASK](../RESULTS/us-c2-on-price-rights-materiality-20261113/TASK.md)／[固定INPUT](../RESULTS/us-c2-on-price-rights-materiality-20261113/INPUT.md)／[STATE](../RESULTS/us-c2-on-price-rights-materiality-20261113/STATE.md)。前案已交付並停止；本單PUBLISHED_NOT_ADMITTED，尚無原生受理／計算證據，本環境無原thread喚起工具。2017–2025／2026封存，不改正式帳本／排程、FREEZE／Champion，不付費、不LIVE。下方為各輪歷史敘述，當前生命週期以各TASK／STATE為準。


## 2026-11-12 最新發布：九股池與既有研究歸因

004／C2新單：九股來源與既有績效歸因審查。優先復用小池／擴池、月／季頻、再配置、ETF與防禦已完成帳本；拆九股來源、贏家／輸家、換手摩擦與現金、持有路徑，交完整財務橋及可識別／不可識別結論。ON23.74%／-25.99%保留歷史主動對照，不恢復九股主力、不重跑已測矩陣。 [固定INPUT](../RESULTS/us-c2-nine-stock-universe-attribution-review-20261112/INPUT.md)／[STATE](../RESULTS/us-c2-nine-stock-universe-attribution-review-20261112/STATE.md)／[TASK](../RESULTS/us-c2-nine-stock-universe-attribution-review-20261112/TASK.md)。原C11唯一Writer，Git已發布不等於原生受理；目前PUBLISHED_NOT_ADMITTED，宿主即時狀態UNKNOWN。2017–2025、2026封存，無付費／LIVE。普通修正及驗收由原Writer沿同單做完推送。ETF主力及v3.4雙資格保持；本單直接完成C2收益來源識別，不改階段或升階門檻。


## 2026-11-12 接續：ETF基底、個股機會與持倉惡化防禦

使用者授權[us-c2-etf-core-stock-opportunity-defense-20261112](../RESULTS/us-c2-etf-core-stock-opportunity-defense-20261112/TASK.md)由原C11唯一Writer執行：股票型ETF為基底，個股只有在當時資料支持相對ETF成本後優勢時才增加；持倉／市場變化快速惡化則減個股風險、轉合格相對穩定股票型ETF或現金。ETF不等於保本，現金保留；非股票資產、BIL／IEF／TLT／GLD、SOXX及槓桿反向排除，2026封存。每候選用自身當時持倉完整重算警報、交易、交割及恢復，交ETF-only與個股／防禦增量矩陣、三基準原始／同風險驗收，不回到九股主力。前案17.10%仍未達雙資格，保留負結論。發布未受理，原thread啟動未發生，不另開Writer。


2026-11-12｜**us-c2-equity-etf-rotation-research-20261112 已發布待原C11受理。** ETF主體、個股與股票型ETF範圍，對股票母體完整比較篩選×持有×市場防禦，交真實成本情境、三基準與年度表；非股票工具排除、2026封存。[TASK](../RESULTS/us-c2-equity-etf-rotation-research-20261112/TASK.md) · [STATE](CODEX_JOB_STATE.md)。發布不是原生啟動。

2026-11-12｜**使用者收斂後續範圍為個股＋股票型ETF，ETF為主力。** 排除債券／國庫券ETF BIL／IEF／TLT、黃金GLD及其他非股票資產；現金可作交割及防禦餘額。上一輪21檔結果保留歷史母體，不能當新股票限定池績效；後續須做同股票子池公平配對。2026封存；本次僅修訂範圍，沒有新工單或原生啟動。詳見[SPEC](SPEC.md)。


2026-11-12｜**ETF主力篩選×續抱／輪動已正式發布，待原C11受理。** 舊ON現金獨立工單撤回；原INPUT保留，若已在途由原C11先保存停止再接新單。先交ETF主體完整帳戶／淨輪動增益，九股ON只作對照，2026封存。[TASK](../RESULTS/us-c2-etf-core-selection-rotation-20261112/TASK.md) · [STATE](CODEX_JOB_STATE.md)。未收到原生受理回執。


2026-11-12｜**C2原ON可用現金與ETF增量配對已發布，待原C11受理。** 先重建原ON盤前可用資金，再固定原訊號比較少量補位／停泊機制，完整帳戶驗收v3.4雙資格；不是重跑前案新月頻動態池。2026封存，原C11唯一Writer，原生未啟動。[TASK](../RESULTS/us-c2-on-idle-cash-etf-matched-20261112/TASK.md) · [STATE](CODEX_JOB_STATE.md)。


[研究 Roadmap v3.4](../RESEARCH_ROADMAP.md)為現行階段及驗收入口。C2探索美股核心：同引擎SPY、QQQ、SMH事前固定基準，分絕對報酬優勢與同風險核心配置優勢，原始／風險匹配表一併交；不把低回撤自動當勝出。0050與193跨市場統整由協調端完成，004不用台股原始資料。2026封存，費用／交割／盤前15票與LIVE界線沿SPEC。

[接續工單](../RESULTS/us-core-etf-relative-return-risk-validation-20261112/TASK.md) · [獨立STATE](../RESULTS/us-core-etf-relative-return-risk-validation-20261112/STATE.md)。原已發布閒置資金工單保留固定身份，由原C11核真狀態後保存並銜接；本頁不代表原生啟動或改寫舊受理配置。
