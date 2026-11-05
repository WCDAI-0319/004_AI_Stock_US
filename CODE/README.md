# 計算碼

[`cash_ledger.py`](cash_ledger.py) 是 USD 合成帳務元件。輸入為已知成交與費用、清算日曆、可選的客戶現金日及權益事件。整股成交當天變動經濟股數與應收付，現金按入帳日撥轉。用 `python -m unittest discover -s tests -v` 驗證。真實資料介接、下單、完整事件處理與回測入口待建。
