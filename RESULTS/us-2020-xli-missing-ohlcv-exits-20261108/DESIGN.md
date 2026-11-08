# 2020 XLI 缺價補查設計

固定 2020/01/30 開盤前的前 20 個 NYSE 交易日，從 2019/12/31 到 2020/01/29，排除元旦與 01/20。只更新前案 XLI 當日八個缺價候選，固定舊披露母體、當時財報、M 名次加總及 70/30 配置。公司行動以後續權益證據獨立記錄，不回填選股輸入。 [NYSE 官方日曆](https://ir.theice.com/press/news-details/2018/NYSE-Group-Announces-2019-2020-and-2021-Holiday-and-Early-Closings-Calendar/default.aspx)

- 同日、同代號、Equity、NYSE 主掛牌比對前案開盤目錄與 CIK。舊 ARNC 與 IR 不接後來同碼證券。
- 分別驗最後一個 CTA ConsEOD 綜合高、低、最後價與成交量，以及同時間的 NYSE PartEOD 場地內 OHLCV。將第一版綜合摘要作同口徑敏感度。綜合開盤保持缺值；市場範圍不可混為同一 OHLCV。
- 原 M 價格與流動性用最後一日綜合最後價和 20 日每日最後價乘量的平均，沿用 USD 5／USD 1,000 萬。與舊代理併用只限這一截面，保留原始分母與財報缺項。排名重用原 M 計算和舊資料，原樣保留六組正式准入結果。
- 公開 NYSE 匿名檔留本機，提交 URL、SHA-256、版次、覆蓋、布林門檻和名次，無逐日價量。交易可得時間、撮合、券商入帳與外部重發布分別審核。 [CTA 公開下載](https://www.ctaplan.com/files) · [CTA 2020 格式](https://www.ctaplan.com/publicdocs/ctaplan/notifications/trader-update/CTS_BINARY_OUTPUT_SPECIFICATION.pdf)
