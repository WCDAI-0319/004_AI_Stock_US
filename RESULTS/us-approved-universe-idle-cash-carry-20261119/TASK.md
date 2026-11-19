# us-approved-universe-idle-cash-carry-20261119

task_id: us-approved-universe-idle-cash-carry-20261119
repo: WCDAI-0319/004_AI_Stock_US
target_branch: main
executor_intended: C_AIStock_11
writer_intended: C_AIStock_11
native_thread_id_to_reuse: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
source_head_sha: 97e77543d89733aa17d8a597c2f5bb4fcd9f8ca8
predecessor_task_id: us-approved-universe-reduce-reentry-20261119
predecessor_state_blob_sha: bf21ec973ad712db50188f6e215c08243f8d06cf
predecessor_task_blob_sha: f1e84ac1f60b7347774ae337063e347b4eca21ed
predecessor_writer_stopped: true
publication_guard_central_input_blob_sha: ab290701518a7e154e84c368cd14bfc1b46818c3
publication_guard_central_state_blob_sha: 208697b832595a8f6109024d6266687095ac6b56
roadmap_reference_sha: 92bc00158eee8be0ca9833e11341fdac871f1d24
research_roadmap_reference_sha: 300ae092fd5e674a7e552540c5c341d885dc1b19
spec_reference_sha: f45a2e7dbfc0c6cbad1c9590ba0ae4c66e798757
dispatch_contract_sha: 0f5a25e964af86e2f826a850b86c4fa331501a2f
runtime_mapping_blob_sha: 188a16eee8976e93b9408e96dff4bb3d81c5f348
research_reference_blob_sha: cf769163591753285ce517680ed960f6b57e2d6c
work_class: L3
recommended_main_work_class: L3
requested_main_profile: SOL_62_HIGH
requested_main_model: gpt-6.2-sol
requested_main_effort: high
observed_main_model: gpt-6.2-sol
observed_main_effort: high
research_window: 2022-2025
holdout: 2026_SEALED
research_budget_twd: 0

- **預計交付**：固定前案交易路徑，重現零收益後，交三臂可計息現金與短端收益前後的完整 NAV、年化、回撤、費用及退場差距回補。
- **Roadmap 對應**：承接 CENTRAL/ROADMAP.md 核准名單與部位管理，以及 RESEARCH_ROADMAP.md 的完整費後組合驗收。前案平均留現金約 1.1%、15.9%、30.5%，本單直接區分可計息現金收益與退場的機會成本。

publication_status: NATIVE_ACCEPTED
status: COMPLETE_IDLE_CASH_CARRY_RESEARCH_WITH_LIMITATIONS
native_codex_started: true
native_host_status: FINAL_RESPONSE_PENDING
native_handoff_status: ORIGINAL_THREAD_DIRECT_RECEIPT
writer: C_AIStock_11
writer_stopped: true
accepted_input_blob_sha: 84370e923039b9cc6321ddad1ca062ccd86b023b
research_executed: true
ci: SUCCESS
input_path: RESULTS/us-approved-universe-idle-cash-carry-20261119/INPUT.md
task_path: RESULTS/us-approved-universe-idle-cash-carry-20261119/TASK.md
report_path: RESULTS/us-approved-universe-idle-cash-carry-20261119/REPORT.md

## 發布者核對

Roadmap Alignment PASS。已核 [前案 TASK](../us-approved-universe-reduce-reentry-20261119/TASK.md)／[STATE](../us-approved-universe-reduce-reentry-20261119/STATE.md) 終態且停寫，直接復用 [既有研究](../us-approved-universe-reduce-reentry-20261119/REPORT.md)。僅研究固定交易的現金收益，核准投資名單維持。

## 接單與執行

原 C_AIStock_11 核前案已停、同案固定 INPUT／TASK／STATE 及最新 main。以既有 L3 配置接手，先保存真實原生受理、同回合 gpt-6.2-sol／high 的宿主證據與固定 INPUT blob。受理、模型觀察、研究成果和來源 CI 分開記；單一 Writer，不開額外任務。結案交可重現結果、來源提交、必要 CI 與停止寫入回執。無付費、券商、正式採納或實盤操作。

## 研究問題

原核准投資名單 QQQ、SMH、SPCX、LLY、ETN、VRT、BNTX、AMGN 維持。只估算固定交易路徑上的美元短債／現金收益。短端利率或工具只作研究對照，不加入核准股票／ETF 名單、不產生真實委託。固定三個既有 2022–2025 帳戶：無退場濾網逆波動、減半即回、全出即回。兩種既有費用情境和原股票買賣、股數、成交價、規費、時點、交割完全固定。2026 封存。

1. 復用前案 `tools.replay_approved_reduce_reentry --reproduce-closed` 的逐日帳務及來源清單。逐日區分已交割銀行現金、待交割賣款、已承諾尚未出款的買進價金／費用，以及有效下一批委託預留。用原帳模型的預留時點與交割資格鎖定可計息額，避免重扣相同承諾。盤前尚未知道的後續委託不可回填；已鎖定與尚未鎖定清楚分開，無精確日內現金流水便以可重現的保守日界或區間處理。逐日核證沒有把待入帳賣款、受限準備金或既有帳戶已計收益重算一遍。
2. 做原帳零利息對照及依當時已發布的 3 個月美債短端等公開美元利率推估的毛額、保守淨額兩種。先核工具率定義、發布時間、跨週末假日天數及計息基礎，再用時間上可得的版本。產品能否部署需另核最小額度、成本、費用、適用稅與贖回／交割限制；不能準時回到買力的金額不得列可投。只有收益側帳估算時，忽略其新增買力及股票複投，明標理論估算和假設，不把利率代理冒充短債 ETF 的可交易歷史總報酬或個人券商實收。資料缺時用可查的界限繼續完成對照。
3. 按日加回收益，交三臂每年平均可計息現金、實際閒置天數、利息、淨 NAV、CAGR、最大回撤。再算退場臂相對無濾網原始落差回補比例、剩餘落差與需要的損益兩平現金利率；列前案 SPY、QQQ、SMH 與同日期費後比較。0050 由協調端沿先前的外部標準化比較處理，004 只交公開的起迄日、美元 NAV／年化與可重現費用口徑。

## 成果及判定

交 `REPORT.md`、結構化三臂配對績效、來源時間與假設、逐日可計息現金和 NAV 核對及重現入口。零利息結果須重現前案。逐筆比對原股成交／策略股數、現金與交割的證據，讓本單能判定「留現金沒收益」解釋了多少差距，以及有多少仍來自退場與錯過反彈。風控目的與報酬目的分報，不調策略參數、不採用新標的、不付費取數。原 C11 做完同一批再推送。

## 原生受理

input_blob_sha: 84370e923039b9cc6321ddad1ca062ccd86b023b
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
native_turn_id: 01a1f26f-10d8-7910-bdd2-9c3887dc3d4f
accepted_at_utc: 2026-11-19T06:13:49.281072+00:00
completion_sha: 1f90e8c39a08c1b6db21ca22fce6753e59d69069

Codex Desktop 讀回本回合 inProgress、前回合 01a1efe7-c56c-7c82-88fb-14038f8c3802 completed。原回合 task_started 2026-11-19T06:12:07.555Z，turn_context 2026-11-19T06:12:08.043Z 觀測 gpt-6.2-sol／high。固定發布及前案已停寫證據已查驗，由原 C11 單線執行。

## 歷史研究實算

同一批 6,018 個市場日核帳、1,957 筆原股成交保持原樣，各臂零息及原股費用逐項重現。兩成本保守淨息只填回減半與全出原年化落差的 8.4%–9.1%。主成本無濾網、減半、全出費後年化 21.54%／19.03%／16.07%，裁決維持無濾網為報酬主線基準、減半留風控候選。211 筆競標資料逐筆原 XML 核對，兩成本共 14,766 筆逐日紀錄，246 項測試通過。來源 CI 已核。2026 未進研究，已證實可部署產品與實收保留 UNKNOWN。

## 最終驗收與 Writer 釋放

completion_source_sha: 1f90e8c39a08c1b6db21ca22fce6753e59d69069
ci_run_id: 44471668457
ci_conclusion: success
local_tests: 246_PASS
fixed_stock_market_rows_verified: 6018
fixed_stock_fills_verified: 1957
calendar_interest_rows_verified: 8748
treasury_original_releases_verified: 211
zero_interest_predecessor_parity: EXACT
holdout_2026_opened: false
live_product_deployable_amount: UNKNOWN
adoption_status: NOT_ESTABLISHED
completed_at_utc: 2026-11-19T06:23:25.606903+00:00

原 C11 同回合以 gpt-6.2-sol／high 完成。官方利率時點、原股現金與成交、兩成本的零息／毛息／保守淨息和退場落差均已核對。保守淨息填回 8.4%–9.1% 年化落差，無濾網逆波動仍為報酬研究基準，減半即回留作風控候選。

本收尾提交後釋放本任務 Writer。原回合宿主最後回覆待完成。

[研究報告](REPORT.md) · [CI 回執](CI_RECEIPT.json) · [GitHub CI](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/44471668457)
