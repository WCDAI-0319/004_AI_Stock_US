# 固定任務與執行證據

目前沒有正式派工。發布新研究任務時，先定唯一 task ID、scope、Writer、固定 INPUT 與初始 STATE，建立同一 `RESULTS/<task-id>/TASK.md`；發布後不原地改寫已接受的 INPUT。接手時記實際接受的 INPUT blob SHA 與原生執行回執，同一修改範圍只有一位主要 Writer、同一共享資料／回測只有一位計算者。

發布、受理、原生執行、成果保存、測試、CI、研究驗收分開記證據。`done`、帳號可用、訊息送達、報告文字或 hash 均不能替代原生執行與研究核帳。UNKNOWN／失敗保留精確回執，不盲重送。完成／停止更新原 STATE 和 TASK，保留來源與驗收 SHA；下一任務不能從舊任務 ID 推出授權。

003 的 `CODEX_INPUT`、`CODEX_JOB_STATE`、Writer 和 TASK 不屬於 004；其治理內容是參考，不能當本 repo 的既存派工。
