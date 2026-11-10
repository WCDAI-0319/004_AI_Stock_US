# us-c2-strong-holdings-capital-reallocation-20261110

task_id: us-c2-strong-holdings-capital-reallocation-20261110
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
task_type: c2_matched_strong_holdings_capital_reallocation
task_path: RESULTS/us-c2-strong-holdings-capital-reallocation-20261110/TASK.md
report_path: RESULTS/us-c2-strong-holdings-capital-reallocation-20261110/REPORT.md
predecessor_task_id: us-c2-pit-stock-universe-return-discovery-20261110
predecessor_status: DECISION_READY_NEGATIVE
predecessor_writer_stopped: true
predecessor_state_blob_sha: 1267c8ea92e6f75764842008a74964a9ef990a5d
predecessor_task_blob_sha: fccb74386fd40f90f6d060b7cea02dc4aa27250b
predecessor_research_sha: dc0422cc5e6dfd5d31b43325f9f3b8c3539b1ccc
predecessor_completion_sha: 07e23ac8c58176f531e9555f4da2e0b792526a58
predecessor_ci_run_id: 42789072463
continuation_authorization: USER_DIRECTED_MATCHED_STRONG_HOLDINGS_CAPITAL_REALLOCATION_2026_SEALED
research_budget_twd: 0
research_window: 2017-2025
holdout: 2026_SEALED
roadmap_alignment_publisher_review: PASS_C2_MATCHED_REALLOCATION_AND_SMH_RETURN_GATE
roadmap_alignment_predecessor_reference_sha: 3b7525ba9cea112a0aefc2e3df02dbbe0ad5e8d5
roadmap_alignment_reference_sha: 3b7525ba9cea112a0aefc2e3df02dbbe0ad5e8d5
roadmap_alignment_contract_sha: 59a5668cf6ab9230fb651d2b219b4e01e6047a3c
reuse_decision: ORIGINAL_C11_NATIVE_ACCEPTED

writer: C_AIStock_11

accepted_input_blob_sha: 592a204c9558cc2ad00bd65e2d393cc2f5a2a503

native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a

native_turn_id: 01a1c54e-1e1b-7d33-bec2-0480a98e9c5b

native_receipt_item_id: msg_01a1c54e-1fad-7713-bce5-3eeba038d9de

native_started_utc: 2026-11-10T11:53:13.538Z

writer_stopped: true

status: DECISION_READY_NEGATIVE

decision_gate: C2_RETAIN_REALLOCATION_CANDIDATE_SMH_GATE_NOT_MET
evidence_scope: RETROSPECTIVE_CONDITIONAL_EXPLORATORY_PROXY
research_executed: true
ci: SUCCESS
completion_sha: b7abe8318bbb8e19882a50fa47ef7391c0a6b6c7
ci_head_sha: b7abe8318bbb8e19882a50fa47ef7391c0a6b6c7
ci_run_id: 42811965899
matched_accounts: 15
matched_account_days: 33930
funded_trades_main: 63
local_tests: 160_PASS
hash_seed_replay: PASS
report_blob_sha: f4ebc6431ab510ce7636eae66775b1e8fe16c89d
metrics_blob_sha: 2f1dd98e326142364d26730f37ec870a185da9b5
sources_blob_sha: 42457a1b4a501b0d07307a9f736a299bdd6b681f
audit_blob_sha: 5d534af8b255c9c70517d2e5b307d90bc7331522
metrics_sha256: 60b07c17ccacd7ae6a05d17cd672e5ea49c3dafdd7d7b22f6962da0b91674e43
local_ledgers_sha256: ed686c418590e15281e4e05f3c47b128190210f76f1e3f7dfa57bfffca099c11

- **預計交付**：原 A_q 與強勢股再配置的一對完整連續帳戶、同口徑 SMH 長抱、逐年及全期淨績效、資金流與風險歸因、成本壓力、逐筆核帳及升階判定。
- **Roadmap 對應**：v3.3 C2 報酬探索。固定前案選股與退出，配對驗證釋出資金再配置的增量，交同引擎 SMH 長抱門檻的完整帳戶證據。

發布者判定 PASS。現行 Roadmap v3.3 在四臂完成後允許以資金再配置拆解報酬與風險。前案最佳同資格候選 A_q 年化 20.93%，比同引擎 SMH 30.18% 少 9.25 個百分點。前案後續已比較季度更新與調價門檻，資金再配置仍未配對驗證。本單固定其他決策，交兩條完整帳戶及相對 SMH 的結論，可直接完成該 C2 驗收。[前案](../us-c2-pit-stock-universe-return-discovery-20261110/REPORT.md) · [前案後續規則](../us-c2-pit-stock-universe-return-discovery-20261110/FOLLOWUP_RULES.md) · [Roadmap](../../RESEARCH_ROADMAP.md#c2-報酬探索與升階門檻)

## 配對帳戶

1. **OFF｜原 A_q。** 精確復用小池純動能季度更新、三槽與產業資格、既有個股趨勢退出、G/I、季調時鐘、成交與費用；先核前案帳本指紋及主情境績效。沿原規則處理退出後的現金及後續原定配置。
2. **ON｜強勢持股資金再配置。** 沿用同一 A_q 選股、退出、G/I 與季調規則。只有個股退出釋出的可用資金，且盤前既有 G 允許全曝險時，才補給帳戶中仍持有、依原動能與趨勢資料仍合格且未被 I 限制加倉的股票。保留原有退出優先序與季度換股，不因再配置另選新股。G 主動減曝險釋出的資金保留其防禦用途。無合格持股、未成交或賣款未達已確認銀行買力時，依原規則維持現金或未交割狀態。以 003 的「市場允許時把釋出預算補給仍強持股」作研究假說，交易與資料一律沿 004。
3. C11 在看新結果前登錄明確的觸發、可動用資金、分配權重、集中限制、候選排序、有效期限及季調如何重置；規則與未用餘額都可重播。只動用退出後實際已確認可交易的資金，不預支尚未成交或未符合交割買力的賣款。再配置委託納入同一盤前批次，沿原 G/I、流動性、持股槽數、產業槽數和成交容量限制。原三槽各 1/3 是基礎目標權重，ON 可在事前登錄的加倉上限內超過個別槽位目標，逐筆標示來源與去向。倉位集中仍須報告實際峰值與行業曝險。主比較只切換再配置；若無可動用事件或可用資金很少，直接量化機制暴露與負結果。

## 驗收與結案

- 2016 暖機，2017–2025，USD 100,000 已交割現金起跑，同一連續現金多頭引擎，無出入金。盤前一批，每日最多 15 張實際委託，未成及部分成交照原票計。維持 BANK_ONLY、適用交割、限價及成交容量。主情境沿前案單邊 25 bps 佣金／10 bps 滑價及已證分項費，重跑前案成本與容量壓力。沿用前案代理、權益及個人實收的已知限制。2026 全程封存。
- 交 OFF、ON 和同引擎 SMH 長抱的逐年與全期淨報酬、CAGR、終值、最大回撤、恢復、現金／總曝險、最高單股和產業集中、換手與總摩擦。沿前案時間切片及共同 36 月窗。逐筆對帳退出、未交割、可用買力、補倉、未成及費用。分解新增持股曝險、增加集中與額外摩擦的影響，列出收益主要來自哪些持股及年份。若無法區分選股能力與曝險變動，明列該歸因限制。
- 報 ON−OFF 的同口徑增量、ON 相對 SMH 和 50% 研究目標差距。嚴格超過 SMH 且證據足以支持比較才具 C3 準備資格。未跨門檻留在 C2，保留最強可信帳戶、負結果及原因。資料或材料性缺口先量化，正式採納依原權限。
- 原 C11 唯一受理及計算，先讀回固定 INPUT／STATE／同 TASK 並記原生回執。零新增費用。只在 004 寫必要研究實作與測試、同單成果、研究索引及接手／結案狀態；原始資料及大帳留本機。交可重播入口、來源與帳本指紋、核帳、相關測試、CI、推送與遠端讀回。例行決策在同單直接續行。

## 結案

15 組配對帳戶及退出賣款來源核帳通過。主情境 ON 年化 23.74%、回撤 −25.99%，OFF 20.93%／−25.14%，SMH 30.18%／−45.30%。ON 五種情境勝 OFF，均未勝 SMH，保留作 C2 候選。原 C11 停止本單寫入，2026 封存。 [報告](REPORT.md) · [核帳](AUDIT.json) · [CI 42811965899](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42811965899)
