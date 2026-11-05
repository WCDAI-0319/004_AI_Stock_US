# us-cost-data-baseline-20261106

status: COMPLETE
writer: C_AIStock_11
writer_stopped: true
native_codex_started: true
native_thread_id: 01a1ac22-3621-7291-ac3e-3f6bf34c5f8a
accepted_input_blob_sha: 9939f62519d9bf5ba1d1cf3396feb78de77c8e0e
accepted_at: 2026-11-05T16:38:01Z
completion_sha: 4114ed3c399cd0c8bc2edfb6f03911e3d6cccbb2

本輪執行人為 C_AIStock_11。以 [固定 INPUT](../../CENTRAL/CODEX_INPUT.md) 的工作範圍、驗收和停止條件執行。富邦美股複委託與 USD 100,000 已確認。完成可獨立取得的成本、資料、核帳及基線證據後，於第一個需要使用者取捨的決策點交付。一般研究選擇由 Codex 決定並留理由。下一份成果放同目錄 REPORT.md。

已在本 Codex 受理，接受遠端發布提交 `54b0d520107711a30a99f871541a70640fc5c23b` 所綁定的 INPUT。前輪結果見 [kickoff](../us-strategy-kickoff-20261105/TASK.md)。

## 執行證據

- R0：保留 [公開費率及資料查核](REPORT.md)，包括逐期 SEC 來源、FINRA 會員費與富邦客戶費／入帳日分列。唯讀助手只查公開來源，C_AIStock_11 寫入及重核富邦取整、2024 費率和入帳公告。
- R1：先查 QQQ／SPY 及兩次清算制度切換。測試限定的歷史 SIP 請求回 401，SEC 原件回 403，Stooq 回 HTML 且無目標列。只保存去識別的探查證據，沒有市場資料進 manifest。
- R2：合成 USD 帳務及 ETF 結構檢查已完成。 `python -m unittest discover -s tests -v` 13 項、`python tools/governance.py` 及文件連結檢查皆 exit 0。未回測實際帳戶。
- 已到 INPUT 所定第一個實質決策點：合法可讀的原始切片及帳戶適用費用。無新增權限或付款；2026 行情未讀入、未解封。下一責任方先提供資料來源或具名代理取捨，再由本 Writer 接續。完整缺口與單一推薦見 REPORT。
- 成果提交 `4114ed3` 的 [GitHub Actions](https://github.com/WCDAI-0319/004_AI_Stock_US/actions/runs/42068466348) 為 Success。這是 R2 合成檢查和治理檢查的 CI；R1 真資料與 R3 基準仍待執行。Writer 於此決策點停止。
