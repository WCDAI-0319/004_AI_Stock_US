# us-c2-dynamic-etf-stock-pool-idle-cash-20261112

task_id: us-c2-dynamic-etf-stock-pool-idle-cash-20261112
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
publication_status: PUBLISHED
native_codex_started: true
native_routing_status: ORIGINAL_THREAD_DIRECT_RECEIPT
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
predecessor_task_id: us-core-etf-relative-return-risk-validation-20261112
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
predecessor_state_blob_sha: d1d346f57de21fad5d39c07136ad3e541b2e91b0
predecessor_task_blob_sha: cc3e7e3816a3d20ac16a746fde53399fe558f040
predecessor_research_sha: e46ee9e79a80e9b20a9246f9b545bd3ff6a6442b
predecessor_completion_sha: d2e5f546a57f89cf4ac867e928fcf1ffc0e46c97
predecessor_ci_run_id: 43156969474
source_head_sha: d2e5f546a57f89cf4ac867e928fcf1ffc0e46c97
roadmap_reference_sha: 3d2733763658aec3bf641cde86d3e392731483f3
dispatch_contract_sha: 0f5a25e964af86e2f826a850b86c4fa331501a2f
reuse_decision: ORIGINAL_C11_ACCEPTED_SINGLE_WRITER
research_budget_twd: 0
research_window: 2017-2025
holdout: 2026_SEALED
roadmap_alignment_publisher_review: PASS_C2_FULL_ACCOUNT_ETF_CORE_CASH_ROTATION

status: DECISION_READY_NEGATIVE

- **預計交付**：動態候選池／ETF股共同配置 × 現金使用的同引擎完整帳戶、逐年與滾動風險報酬、來源限制、交易與閒置歸因及可重播驗收。
- **Roadmap 對應**：004 v3.4 C2 美股核心與ETF雙重驗收；前案主動策略未過報酬及穩健風險門檻，本單直接測可持有ETF、池成員更新及閒置資金對完整帳戶的增量，對事前SPY／QQQ／SMH交資格判定；負結果保留。

發布者審核 PASS：現行C2要求最強可信完整帳戶與ETF基準雙重驗收；前案e46ee9e未通過，ON使用固定九檔且平均現金與淨在途21.28%，舊idle診斷未執行。本單直接交完整帳戶與拆因，不把平均現金直接當成可回收損失。ETF此前僅作ON對照，雛形曾允許ETF競選，不重複其精確歷史設定。

使用者「004 要把eft納入池子 以及考量idle cash. 池子有輪動概念嗎 還是寫死就這些」。承接已核最新核心驗收與ON原帳，ETF與個股同屬可持有候選、持倉及候選池動態與閒置資金聯動，目標更穩健的美股核心，而非固定九股的重命名。避免將ETF僅作比較基準或僅把現金投入當作優化，風險與淨報酬共同驗收。

## 池、策略及因果時間

2016暖機、2017–2025研究，2026不讀。明確分開①可投資候選池的成員更新，②在當時候選池內輪動持倉，③季節／事件觸發的再平衡。使用合法可得、當時已上市且可交易的廣泛美股ETF、產業ETF與符合明確條件的個股，SPY／QQQ／SMH為事前基準同時可列候選，視證據增列各產業，避免槓桿／反向ETF混進現金多頭主臂；標示ETF內成分重疊、產業集中及與個股重複曝險。2017不回填今日贏家，新增／停牌／終止與缺失按當時可得，保留已退市或無法取得資料的範圍及存活偏誤；既有代理足以研究時先交受限結果，不將「9檔+幾檔ETF」包裝為全市場。候選池更新的資料和規則、形成時間、可能偏差與分母透明，候選與持股每日名單均可追溯。

同一帳戶交叉比較必要主效應：固定原池／歷史可得動態池 × 不納入ETF交易／ETF和個股共同配置，含可達資料範圍與對應分母；原先以ETF作基準不代表ETF在原ON候選。另比較低換手固定或長抱ETF核心＋機動個股／ETF，與共同競爭的配置，不預先硬設70/30、固定持股數或強制每日輪動。基於當時已知相對強弱、基本面可得性、波動、產業分散與市場狀態，明確定義入池、排名、持有、替換、退出及恢復；產業不相關假說以歷史可得資料驗證，非看名義類別即認定分散。須記ETF／個股各自貢獻、直接與穿透後曝險、共同下跌。SPY／QQQ／SMH事前固定同引擎基準全部列報，SOXX排除。

## 閒置資金與實際買力

先拆日終現金、可用已交割資金、未交割款／應收應付、掛單預留、防禦性保留、無合格機會及因整股／價格／成本／未成交無法配置；互斥時鐘與分母、金額×天數、資料UNKNOWN明列，不能把前案21.28%現金及淨在途全部稱閒錢。考量風險匹配下低曝險是有意防禦，不為提高使用率突破風險預算。以完整同帳戶比較足額保留、可用資金補入合格ETF／個股、風險適當的低風險停泊等有來源可交易方法；防禦與閒置使用 × 池／選股路徑交叉，季首標籤延續舊未執行案可作候選，絕非補跑舊工單的前置。收益、費用、滑價、買力占用及再進場延遲實算，不假設現金有收益或把待交割當可用。研究回撤對照，保留壓力階段退出與恢復，不只看平均滿倉。

## 完整帳戶與交付

2017–2025已交割USD100000連續現金帳戶，盤前一次、當日買賣合計最多15票含未成／拆票、銀行買力與當期交割時鐘不預支未成交或未交割款。富邦公開佣金／個人費率證據、歷史實際性、分項規費、價差／滑價、ETF分配與扣稅／匯兌依來源分開標示及敏感度，未核不得說真實實收。以同時間窗、同費率及引擎比較前案ON、ETF長抱及新方案，提供逐年、全期與12／36月滾動CAGR／終值、回撤／恢復、曝險／現金、換手／費用、個股及穿透產業集中度及貢獻。按v3.4同時判定絕對淨報酬勝SPY／QQQ／SMH或同風險優勢；任何比較須先鎖定方法、風險預算與歷史擬合切段，現有歷史已反覆查看不得冒稱全新OOS。ETF若上市晚於起始日不能假裝有當時歷史，無法比較列UNKNOWN。資料缺口只限制相關結論，完整可比帳本先做；負結果與全部測試方向保留。

原C_AIStock_11為唯一預定Writer，先核原生thread與前案狀態、固定INPUT及身份，直接接手；前案已結案且writer_stopped，原取消idle單不重啟，以需求作新機制。例行決策／測試失敗自主排查、回測／核帳／必要測試／CI／推送及遠端讀回一次完成。若可得成本無法證實，列出影響與受限結果，不停於問使用者；不自動Champion、正式配置、LIVE、付費或修改003。

## 復用與工作包

| 步驟 | 執行 | 輸入／邊界 | 成果 |
|---|---|---|---|
| 受理與成本來源 | 原C11，L3 | 原thread與前案固定帳戶，核當前可用合法資料 | 接受固定INPUT blob及真實回執 |
| 池與買力、配對帳戶 | 同一共享計算者 | 004歷史ETF／個股及銀行日，不跨入003 | 池、現金歸因、完整同引擎帳戶及ETF對照 |
| 核帳／驗收 | 同一Writer | 自主修正，依v3.4判定 | 逐年／滾動表、原始／風險匹配、來源hash、測試CI和push |

沿用原thread，尚無原生啟動回執；不另開Writer。自動routing尚未驗證，requested不是observed。
## Native admission

RUNNING at 2026-11-12T06:07:44.277Z. Original Writer C_AIStock_11, thread `01a1ac22-3621-7291-ac3e-3f6bf34c5f8a`, turn `01a1ce5e-8872-7d32-9fc2-afc04ae5aa1e`, user receipt `msg_01a1ce5e-88ba-7351-9558-0c31616b49db`. Accepted INPUT blob `6d95ab78e9520276c758783500dc32201a3f92b3`, admission HEAD `f457c4355cdb9766555e7f5aaa39ebafdeea2a94`. Predecessor stopped verified. writer_stopped false. Original thread remains the sole Writer/calculator; no delegated account writing. Requested configuration retained, observed model/effort UNKNOWN. Planning/data/research/validation procedures apply. See PLAN.md for preregistration before calculation.

## Read-only review reuse decision

Native collaboration inventory at review dispatch returned only `/root` running. Original C11 is the sole Writer/calculator and is not a fresh reviewer. No compatible idle reviewer exists. The executing-plans/requesting-code-review skill explicitly requires one final independent reviewer; spawn_reason is fresh read-only whole-change review, no source downloads, account calculation or writes. Requested L3 / SOL_HIGH / gpt-6.1-sol / high, no Astra/L6. Scope is new tool/tests/PLAN and saved summary/audit results within this task. Native receipt and findings will be recorded on return; observed model/effort UNKNOWN until supported by host evidence.

## Review material fix

Native reviewer `/root/review_dynamic_pool_cash` confirmed that core volatility-reduced satellite capital was classified as opportunity cash and swept by broad/BIL fill. RED regression with three fully occupied 60%-volatility slots failed at total weight1.0 vs effective cap0.7. Corrected core intended cap to fixed core0.5 plus past-volatility satellite budget, propagated to cash classification and both fill mechanisms. Test GREEN. Pre-fix160 account outputs retained under ignored `review-pre-vol-defense-fix`; these are rejected research artifacts, not adopted results. Final matrix and parking will be regenerated and re-audited. No data/parameter selection change.

## Computation and acceptance checkpoint

Final160 accounts /361920 account-days saved and audited, max9 tickets. Main candidate/weight tape reconstructed113100 days and new cash clocks226200 days;40082 causal risk decisions. Parking20 accounts45240days audited. All120 unrelated noncore account fingerprints preserved across the review fix. Public metric, source and export identities verified; parking45240 CSV rows and all20 account fees reconcile exactly. Main USD CSV316680 rows. Actual matched-entry delays use fills, missing fills remain null. Local full suite176 PASS and governance PASS. All12 designs fail qualification. DECISION_READY_NEGATIVE research conclusion, original Writer continues only commit/push/exact CI/readback/closure. See REPORT, ATTRIBUTION, DETAIL_TABLES, REVIEW and AUDIT.

## Final acceptance and stop

writer_stopped: true
research_executed: true
completion_sha: 23f2875dcd5d32f88c56e08199ca9fa0f0f78604
ci: SUCCESS
ci_head_sha: 23f2875dcd5d32f88c56e08199ca9fa0f0f78604
ci_run_id: 43170244982
completed_at_utc: 2026-11-12T06:45:12Z
decision_gate: C2_NO_NEW_ROBUST_ACTIVE_ADVANTAGE

Original C11 completed the authorized research, all160 accounts and exact acceptance in this task. No readiness gate passed. Main commit23f2875 was pushed and fetched; all three public main/parking/entry result hashes match the remote commit. GitHub Actions43170244982 completed SUCCESS for this exact commit; both unittest and governance job steps SUCCESS. Local full suite176 PASS. Source, survivorship, lookthrough, distribution/withholding and broker execution limitations remain; no formal strategy certification, C3 promotion or LIVE. Original ON remains the strongest previously tested active reference. Writer stopped this task, no next research task launched,2026 SEALED.
