# 004 C2 原ON可用現金與ETF增量配對

task_id: us-c2-on-idle-cash-etf-matched-20261112
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
publication_status: PUBLISHED_NOT_ADMITTED
native_codex_started: false
native_routing_status: BLOCKED_NATIVE
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
predecessor_task_id: us-c2-dynamic-etf-stock-pool-idle-cash-20261112
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
predecessor_input_blob_sha: 6d95ab78e9520276c758783500dc32201a3f92b3
predecessor_state_blob_sha: a696884f2e641807dcad01c05970b870853af6b7
predecessor_task_blob_sha: 518de07a542a36aed5f920401a9d23b2a1fab443
predecessor_research_sha: 23f2875dcd5d32f88c56e08199ca9fa0f0f78604
predecessor_completion_sha: bf25e83d3fc0387e4430a88047e0429e9cea22e3
predecessor_ci_run_id: 43170244982
source_head_sha: bf25e83d3fc0387e4430a88047e0429e9cea22e3
roadmap_reference_sha: 3d2733763658aec3bf641cde86d3e392731483f3
spec_reference_sha: 16640284b089b68915489c6d18c820f0a9668113
dispatch_contract_sha: 0f5a25e964af86e2f826a850b86c4fa331501a2f
reuse_decision: ORIGINAL_C11_ONLY_PENDING_NATIVE_RECEIPT
research_window: 2017-2025
holdout: 2026_SEALED
research_budget_twd: 0
roadmap_alignment_publisher_review: PASS_C2_ON_CASH_MATERIALITY_AND_FULL_ACCOUNT_ETF_INCREMENT

- **預計交付**：原ON完整帳戶盤前／日終現金及可用買力重建、可回收資金的金額×天數與原因、固定原ON訊號的ETF／強勢持股補位完整配對帳戶、成本及再進場壓力、v3.4原始／同風險雙重資格與推薦或負結論。
- **Roadmap 對應**：v3.4 C2美股核心與ETF雙重驗收。前案REPORT明記原ON平均21.28%經濟現金含淨未交割、盤前細分UNKNOWN；前案新混合池同時變更月頻、排序及持股規則，不能用其負結果認定原ON的可用現金已無改善空間。本單直接對最強既有ON做完整帳戶及現金×ETF交互驗證。

## 目標與順序

承接使用者「都派工下去吧」及本輪「004？」對兩專案接續要求，前述ETF納池、輪動與idle cash方向保持。前案新方案已負結案；本單不重跑舊矩陣，不只做資料盤點。先把原ON真正可用的閒置資金拆清，再於同一工單完成能測的少量機制與完整帳戶。目標是提高核心淨報酬與風險穩健性，資金使用率不是獨立成功指標。

## A：原ON現金與時鐘重建

精確復用原ON 2017–2025 USD100000連續帳戶與原成本、權益、來源hash、規則及基準身份（基準限SPY／QQQ／SMH，無SOXX）。若原盤前分類未存，可在原來源上以不改決策的instrumentation重播：先逐日持股／訂單／成交／NAV及期末與原帳逐值核對，差異未解不得聲稱同一ON，也不能UNKNOWN填零。新增觀測可作必要重播，不改名重算已完成160組。

分盤前已交割可用現金、應收／應付及交割日、掛單預留、不可用在途、風險防禦保留、無合格標的、配置額度、整股取整、限價／容量未成交、其他／UNKNOWN。分類同時鐘同分母，優先序和交疊公開，不混日終經濟現金與盤前買力。各原因逐年金額×天數、NAV占比、持續天數、峰值／P95與代表日明細，以及原ON21.28%中真正可自由配置的範圍和重建限制。交叉市場狀態、池資格、風險預算、退出／再進場、交割時段和NAV規模。不得把風險防禦現金自動當可補位資金，不能把日終平均21.28%當可追回報酬。

## B：固定原ON，完整配對驗證現金用途與ETF納入

主對照固定原ON的原九股排序、季頻、入場／退出、G與再配置規則，以隔離現金用途。不把前案新月頻／風險調整排序的差異歸因ETF。事前在同TASK登錄至多3個新增機制及必要配對：依A可用額度測「原強勢個股補入的增量」、「合格ETF作機會資金補位」與必要低風險停泊／額度延續之一，選有證據且未精確做過者；已有ON賣款補強勢股不改名重測。資金不足或無合格機會時保留現金。方案前公開觸發、來源、風險額度、同股重疊、退出／還款與再進場規則；ETF與股、cash sleeve共享一個現金及交割帳，不製造額外資本。若A證實無足量可用現金，也須交原ON完整帳戶對照、可改善上界及有證據的負結論，不以「下單再研究」結案。

ETF可用前案已有合法封存的12檔或資料支持的明示子池，SPY／QQQ／SMH與產業ETF按當時資格與相關性可參選；不宣稱全市場／完整PIT。不得先固定SMH為永遠最優，也不強制固定70/30、強制滿倉或每日換股。ETF補位與原核心目標重疊按直接曝險／可驗穿透來源或UNKNOWN分開，名義不同不等於分散。所有新規則先登錄再跑，歷史已曝光須如實說明。

新機制先用同口徑完整連續帳戶比較原ON與SPY／QQQ／SMH，再做前案相同成本／成交壓力及必要原始／12%目標波動風險配對。查明補位是否擠走原強股買單、額外來回成本、賣出交割占用、風險減碼誤補回、重入等待；不能把未成交賣款或未交割BIL當銀行現金。上市前不得持有ETF，不以調整價代理宣稱已核真實股息扣稅。資料只支持代理時照做可比研究、標明限制，材料性不足不無限補歷史。

## C：驗收與自主續行

同引擎、同資料／期間／費用／權益的逐年、全期、12／36月滾動淨報酬、MDD／恢復、尾部、集中／產業、換手／費用、現金與買力、交易品質、直接ETF替代及原ON全部並列。按現行v3.4兩資格分開判定；絕對報酬與同風險核心優勢不可互換，沿前案25%研究MDD預算與既有風險方法作對照，新增預算若需要須先登錄並揭露。採用同風險不拿事後全期波動倒推槓桿，成本壓力及2019–2021／2022–2025沿前案方法，不能把弱後段忽略。原ON仍未達穩健資格，不因相對新差方案較好而升C3。

每個機制失敗在同單記負結果，沿已登錄的其餘路徑完成，不等一般Go；有支持才做至多一組必要兩因素交互。交最強可信完整帳戶、對三基準差距、原ON改善或無改善，以及直接ETF替代的原始與同風險表。不停止於UNKNOWN盤點／測試數／CI；但不虛構缺失證據，不無限搜尋直到成功。

## 操作與範圍

2016暖機、2017–2025研究、2026封存，已交割USD100000不中斷複利，盤前一次一批、每日15實際票、適用T+3/T+2/T+1與已確認買力，富邦分項費稅及滑價壓力沿004自身來源。003取消15票是台股專案研究，本單不自動移植；前案實際最多9票，先核原ON是否綁住，若未觸及則取消票數不構成本輪有價值因子。可附同股每日去重操作統計但不藉去重漏費或改15實際票規則。

前案已DECISION_READY_NEGATIVE且writer_stopped=true，來源CI43170244982精確SHA成功。沿原C11 thread唯一Writer／共享帳戶計算者。宿主thread查詢／啟動工具本環境不可用，狀態UNKNOWN，不盲開新Writer；原C11接手先核是否有在途工作並按原INPUT blob記真受理。完成已授權核帳、必要測試、來源CI、推送與遠端讀回一次交付。2026、003／002、私人帳戶、Library、排程、實單、付費與正式Champion／FREEZE／LIVE不在本單寫入範圍。

| 工作包／依賴 | 接球／範圍 | 交付 |
|---|---|---|
| A原ON現金重建 | 原C11 L3 SOL_HIGH，004自身原ON／來源 | 精確回放一致、互斥時鐘與材料性 |
| B有限現金×ETF機制，依賴A | 同C11／新工作副本和DATA/local | 最多3新機制及必要1組交互完整帳戶 |
| C雙資格及驗收，依賴B | 同C11 | 全部基準／原ON、風險成本壓力、推薦或負結論、source CI與遠端讀回 |

單線理由：A→B→C共享同一帳務及先後依賴，原C11已有上下文，新增平行計算會重讀及衝突。預估tokens／牆鐘UNKNOWN。普通checkpoint在同TASK，不擅自追加付費、改護欄或新Writer。
