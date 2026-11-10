# us-c1-portfolio-prototype-20261110

task_id: us-c1-portfolio-prototype-20261110
repo: WCDAI-0319/004_AI_Stock_US
branch: main
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
publication_status: NATIVE_ACCEPTED
native_codex_started: true
native_routing_status: NATIVE_ACCEPTED
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_HIGH
requested_main_model: gpt-6.1-sol
requested_main_effort: high
observed_main_model: UNKNOWN
observed_main_effort: UNKNOWN
task_type: bounded_c1_portfolio_prototype
task_path: RESULTS/us-c1-portfolio-prototype-20261110/TASK.md
report_path: RESULTS/us-c1-portfolio-prototype-20261110/REPORT.md
predecessor_task_id: us-c1-autonomous-portfolio-discovery-20261110
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
predecessor_state_blob_sha: c453c445e603677a4f2c1e66e9b65a2d01ec2e3c
predecessor_task_blob_sha: b53abf5f56efa69c9cd1a015efb81925a12b4f34
predecessor_research_sha: a41badcdd30d75b0da5f7c8ed1e1a0e398e08826
predecessor_completion_sha: cfc7895b63c150895f7e077ccd8b32ad1f741aef
predecessor_ci_run_id: 42752150147
continuation_authorization: USER_REQUESTED_C1_PROTOTYPE_PREOPEN15_REAL_COST_AND_ROADMAP_UPDATE
research_budget_twd: 0
research_window: 2017-2025
holdout: 2026_SEALED
roadmap_alignment_publisher_review: PASS_C1_PORTFOLIO_PROTOTYPE_MATCHED_LEDGER
roadmap_alignment_predecessor_reference_sha: ebc4a846d31378696540ce952e593edf8e2a3899
roadmap_alignment_reference_sha: dd30ccb69c1900afd3bb86f5c800035a14d5a2de
roadmap_alignment_contract_sha: 59a5668cf6ab9230fb651d2b219b4e01e6047a3c
reuse_decision: ORIGINAL_C11_NATIVE_ACCEPTED

writer: C_AIStock_11

accepted_input_blob_sha: bd373af251fdb6bb4ad7491891be2f29f493e47d

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a

native_turn_id: 01a1c3b2-5372-7ad3-940c-760992d964ec

native_receipt_item_id: msg_01a1c3b2-53ae-7242-9353-43f80d68d81d

native_started_utc: 2026-11-10T04:23:26.350Z

writer_stopped: true

status: DECISION_READY_NEGATIVE

prototype_acceptance: PASS_EXPLORATORY_REPLAY_SCOPE
decision_gate: C1_PORTFOLIO_PROTOTYPE_TARGET_NOT_MET
evidence_scope: EXPLORATORY_PROXY
research_executed: true
ci: SUCCESS
completion_sha: e45448ab73cd94a4aac75595518ff61a27a71074
ci_head_sha: e45448ab73cd94a4aac75595518ff61a27a71074
ci_run_id: 42756339827
full_accounts: 49
account_days: 110838
local_tests: 151_PASS
hash_seed_replay: PASS
report_blob_sha: 5f21e12974f23458e2b80c9e788daca18db5e3ae
metrics_blob_sha: acdf98835bf2332883259baf41129bd4e7eea743
sources_blob_sha: dfe90fd057b626e8afdfad2557782861534e301e
audit_blob_sha: a4bb5ca32ac4e674165c15cb4ab5c2f2f6384003
rules_blob_sha: 0886c3f839e26d408e09298b262b602e823c2f53
metrics_sha256: 5b4de9b85ff3a72d5d48eacf2c50c18f6ec4f5d20de467b6736c742bba019338
local_ledgers_sha256: d49ca35fcb379fda0b9ce1230bba69f10a461b8fafa47e32f5c93c6ce3c06004

- **預計交付**：一套可重播的個股＋ETF 策略雛形、2017–2025 連續帳戶與同口徑基準，含逐日委託／成交／未成／持倉／買力／交割／NAV、逐筆費用證據及敏感度、績效差距和一項有帳本證據的下一輪優化重點。
- **Roadmap 對應**：Roadmap v3.2 C1 策略雛形與同帳戶實證。直接交付完整策略、共用交易引擎與扣費基準比較，承接 v3.1 C1 已有完整帳戶驗收。

發布者判定 PASS。前版 v3.1 的 C1 已要求可重播的完整帳戶與淨績效比較。本單直接完成該項交付，依使用者明示更新的 v3.2 先收斂一套可交易雛形。前案的 148 帳戶以 ETF 策略探索為主，證據從 [前案報告](../us-c1-autonomous-portfolio-discovery-20261110/REPORT.md) 精確復用。盤前、票數與摩擦為使用者固定要求，選股、持有退出及配置由 C11 自定。L3 對應已確定範圍的資料、研究及執行整合。

## 目標與範圍

2016 暖機；2017–2025 單一連續帳戶，以已交割 USD 100,000 起跑，全額複利、無外部入金／提款、現金多頭。研究目標為扣除交易摩擦後 CAGR 嚴格高於 50%。雛形驗收看規則、帳務及比較能否重現，並據實揭露目標差距。2026 維持封存。

先依 002 的方法定義一套 004 原生架構：按歷史時點建立個股與 ETF 候選池，定義選入／進場、續抱與獲利保留、減碼／退出與再入，接上 G 的市場曝險與恢復，讓個股和 ETF 在同一帳戶按風險、流動性及買力競爭資金。依 004 現行 G／I／M 決策分工說明每個訊號的職責，Allocation／Trading／Settlement 負責轉為權重、委託與帳務。記錄各訊號何時可得、狀態如何跨日、缺資料或同分時如何處置。C11 自定合格池、訊號、持有／退出、優先順序及配置；70/30、固定小池、固定持有天數只作可選對照。002／003 為方法參考，研究輸入、參數、費率與帳本使用 004 自身證據。

原 C11 是唯一 Writer 與共用帳本計算者。讀取 004 歷史研究與公開合法來源，寫入限 004 的計算、必要測試、同 TASK／STATE、研究索引與本單成果。原始來源及逐日大帳留本機依來源授權處理，Git 保存非敏感來源清冊、結果、核帳回執及重播入口。研究零新增費用，正式採納與實盤另行授權。

## 首版交易與摩擦

每日美股盤前以當時可得資訊生成一次固定委託批次。盤前鎖定標的、方向、數量、價格條件及有效期，盤中依原條件模擬成交，當日無第二批、追單、補票或重新 sizing。買賣合計每天最多 15 張實際送出委託，含 ETF、未成與拆票；部分成交仍按原票識別，無成交不退票位。若退出需求超過票位，事前固定優先順序，保留未退出部位與次日風險。盤前只用依券商及適用交易／交割日曆可證實的買力，逐筆預留價金與費用，不預支當日尚未成交賣款。

逐筆計算富邦複委託佣金、適用低消／取整、按方向及日期適用並有轉嫁證據的規費與商品費。價差、滑價、衝擊以可得證據及委託時段校準，已反映於成交價的項目只計一次；未成／部分成交直接改變後續持倉和買力。股息扣繳另列；僅有實際換匯時列換匯成本，美元帳戶不逐票虛加換匯。分開呈現歷史可核費用、現行公開牌告套歷史的情境，以及歷史滑價／個人費率等未知；未知不填零，明列可重算的成本敏感度及損益兩平門檻。若代理會改變結論，僅交對應受限結果和明確缺口。

依 [成本規格](../../DATA/US_TRADING_COSTS.md) 核對收費基礎、有效日與歷史交割時鐘。各對照共用費用函式。保存來源、費率、適用時點與算例，對委託量、實際成交量及現金變化逐筆核帳。

## 預先固定策略並完成同帳戶驗收

用同一帳務、時鐘、成交、票數與成本規則，比較同池事前定義的續抱／被動規則、SPY、QQQ、SMH 及原 70/30。保留可沿用的前案證據，口徑不同的結果分列。先交一套能重播的完整雛形，再依帳本判斷選股、續抱、退出／再進場、曝險、未成交和換手哪一項最值得改。具備完整可比帳戶後，後續才以 003 方法做少量配對，證據支持時才做交叉實驗。

1. 回測前保存規則、來源身分、比較基準、成交代理、費用口徑與重播指令。未完成的合法資料標記 UNKNOWN；可先用證據充足的受限池，明列個股／ETF 覆蓋與不可推廣範圍。
2. 交每一交易日的決策與批次、送出票數及超額排除理由、全部成交或未成、持股、費用、買力與交割、NAV。至少核對 15 票邊界、票位溢出與退出殘倉、盤中不改單、未成買賣和含費買力、歷史交割與已知費用分項。檢查日初、逐日與跨年度接續及費用加總。
3. 報告逐年與全期淨績效、50% 差距、最大回撤及恢復、集中、換手、現金、成交及成本。交一項有帳本證據的優化重點。若仍不能建可比帳戶，保留同口徑支持窗、真實來源阻塞與結果會受影響的路徑。
4. 原 C11 以 INPUT blob、原執行緒、真實受理回執登記接手，做完回測、驗收、推送、讀回及結案。實際研究／測試／CI／Writer 停止分開記錄；2026 封存。

## 結案

49 組同口徑帳戶完成，盤前批次與帳本驗收通過。雛形年化 14.30%、回撤 −19.15%、終值 USD 333,066.58，未達 50% 目標。84 次清倉中 22 次在 20 個交易日內買回同一標的，保留退出緩衝為後續配對項目。原 C11 停止本單寫入，2026 封存。 [報告](REPORT.md) · [帳本驗收](AUDIT.json) · [CI 42756339827](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42756339827)
