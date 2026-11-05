# 工作、Git 與資料保存

本 repo 的寫入範圍只有 `C:\Users\User\Desktop\OPEN_AI\AI 選股_US` 與遠端 `WCDAI-0319/004_AI_Stock_US`。003、002、TW_Stock/DATA、原 ZIP 唯讀。來源、行情、私人持倉、券商資訊、金鑰、快取及執行輸出放 Git 忽略的 `DATA/local/`；Git 只存可公開審核的規則、manifest（不含秘密）、報告和必要小型合成資料。

`MODEL` 保存版本，不覆寫 FREEZE；`RESULTS/<task-id>/TASK.md` 為同任務唯一執行紀錄，`REPORT.md` 保存正負結果，`RESEARCH_INDEX.md` 只導航。輸入更新另立 manifest，舊帳戶與報告不改寫。Git push 前核 scope、diff、HEAD 與遠端；不可把 003 的受理／CI／研究身份移來 004。

2026 資料與研究期分開存放與授權。凍結前不得載入或在 CI 中使用 2026；解封與檢查須留下精確日期、SHA、實際執行與失敗結果。私有 repo 仍不應包含券商帳號或持倉截圖。
