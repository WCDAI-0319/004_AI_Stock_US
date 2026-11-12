"""Render the audited 004 pool/cash study without reading new market data."""
from collections import Counter
import csv
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
import shutil

from tools.replay_dynamic_pool_cash import TASK, ARMS, BENCHMARKS, COMMON_COSTS, entry_delays, serialize
from tools.evaluate_watchlist_timing import LOCAL, ROOT
from tools.validate_us_core import restore


def pct(v):
    return 'UNKNOWN' if v is None else f'{D(str(v))*100:.2f}%'


def number(v):
    return 'UNKNOWN' if v is None else f'{D(str(v)):,.2f}'


def read(path):
    return json.loads(path.read_bytes())


def write(path,text):
    path.write_text(text+'\n',encoding='utf-8')


def main():
    work=LOCAL/TASK;out=ROOT/'RESULTS'/TASK
    raw=read(work/'METRICS.json');park=read(work/'parking/METRICS.json')
    m,p=raw['accounts'],park['accounts']
    receipt,pr=read(work/'RECEIPT.json'),read(work/'parking/RECEIPT.json')
    main_audit,park_audit=read(work/'AUDIT.json'),read(work/'parking/AUDIT.json')
    if any(a['status']!='PASS' for a in (main_audit,park_audit)):
        raise ValueError('report requires real saved audits')
    for accounts in (*m.values(),*p.values()):
        for v in accounts.values():
            if abs(sum(map(D,v['net_pnl_by_type'].values()),D(0))-(D(v['end_nav'])-100000))>D('1e-15'):
                raise ValueError('ETF/stock contribution does not reconcile to terminal NAV')
    # This review fix must not silently alter the eight unrelated matrix arms.
    old=read(work/'review-pre-vol-defense-fix/RECEIPT.json')
    unchanged=[(c,n) for c,accounts in receipt['account_sha256'].items() for n,h in accounts.items()
               if not n.startswith('core_') and old['account_sha256'][c][n]==h]
    expected_noncore=len(COMMON_COSTS)*(len(receipt['arms'])-4)
    if len(unchanged)!=expected_noncore:
        raise ValueError('review fix changed an unrelated account')
    wanted={f'{b}_{v}_raw' for b in ('dynamic_mixed','core') for v in ('reserve','fill')}
    control_rows={}
    with (work/'LEDGERS.jsonl').open('rb') as stream:
        for line in stream:
            a=json.loads(line)
            if a['scenario']=='25c_10s' and a['name'] in wanted:
                control_rows[a['name']]=restore(a['daily'])
    comparisons={}
    export=work/'parking/USD_NAV_EXPORT.csv'
    export_rows=0
    with export.open('w',encoding='utf-8',newline='') as nav,(work/'parking/LEDGERS.jsonl').open('rb') as stream:
        writer=csv.writer(nav);writer.writerow(('scenario','account','day','currency','nav','net_return','commission','section31','slippage'))
        for line in stream:
            a=json.loads(line);rows=restore(a['daily'])
            for r in rows:
                fees=[sum((f[k] for f in r['executions'] if f['shares']),D(0)) for k in ('commission','section31','slippage')]
                writer.writerow((a['scenario'],a['name'],r['day'],'USD',r['nav'],r['nav']/r['prior_nav']-1,*fees));export_rows+=1
            if a['scenario']=='25c_10s' and a['name'].endswith('_raw'):
                base=a['name'].replace('_park_raw','')
                comparisons[base+'_parking_vs_reserve']=entry_delays(control_rows[base+'_reserve_raw'],rows)
    for base in ('dynamic_mixed','core'):
        comparisons[base+'_fill_vs_reserve']=entry_delays(control_rows[base+'_reserve_raw'],control_rows[base+'_fill_raw'])
    (out/'REENTRY_AUDIT.json').write_bytes(serialize(comparisons))
    metadata={'currency':'USD','initial_capital':100000,'research_sessions':'2017-01-03 through 2025-12-31',
        'warmup':'2016','seal':'2026_SEALED','timezone':'US exchange session date',
        'execution':'One frozen preopen batch, max15 tickets including misses and partials; BANK_ONLY',
        'fees':'25/50bps public commission counterfactual; dated Section31; 0/10/25bps slippage scenarios',
        'distributions':'vendor adjusted-price proxy, independent cash dividends and withholding UNKNOWN',
        'cash':'USD bank cash modeled zero yield; BIL modeled as actually traded ETF, not cash interest',
        'fx':'UNKNOWN_NOT_CONVERTED','private_account_or_broker_fills':False}
    (out/'EXPORT_METADATA.json').write_bytes(serialize(metadata))
    source={**receipt,'parking':pr,'public_primary_sources':[
        {'url':'https://www.fbs.com.tw/OverseasStocks/OverseasStocks','used_for':'current public25bps web order scenario, not historical personal rate'},
        {'url':'https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil','used_for':'BIL identity,1-3month Treasury exposure,May25 2007 inception only'},
        {'url':'https://www.ssga.com/us/en/individual/capabilities/equities/sector-investing/select-sector-etfs','used_for':'sector ETF identities, not present holdings backfill'}],
        'unchanged_noncore_account_fingerprints':len(unchanged),
        'parking_usd_export_rows':export_rows,'parking_usd_export_sha256':hashlib.sha256(export.read_bytes()).hexdigest(),
        'reentry_audit_sha256':hashlib.sha256((out/'REENTRY_AUDIT.json').read_bytes()).hexdigest(),
        'research_cost_twd':0,'historical_weighted_lookthrough':'UNKNOWN',
        'formal_data_and_personal_net_performance':'NOT_CERTIFIED'}
    (out/'SOURCES.json').write_bytes(serialize(source))
    for src,dst in ((work/'METRICS.json','METRICS.json'),(work/'parking/METRICS.json','PARKING_METRICS.json')):
        shutil.copy2(src,out/dst)
    (out/'AUDIT.json').write_bytes(serialize({'main':main_audit,'parking':park_audit,
        'review_noncore_hash_preservation':'PASS','unchanged_noncore_accounts':len(unchanged),
        'combined_accounts':main_audit['accounts']+park_audit['accounts'],
        'combined_account_days':main_audit['account_days']+park_audit['account_days'],
        'combined_max_tickets':max(main_audit['max_tickets'],park_audit['max_tickets']),
        'parking_usd_export_rows':export_rows,'contribution_reconciliation':'PASS'}))
    a={**m['25c_10s'],**p['25c_10s']}
    names=['ON',*BENCHMARKS,*ARMS,'dynamic_mixed_park','core_park']
    lines=['# 動態 ETF／個股池與現金研究結案','',
        '**DECISION_READY_NEGATIVE。** 原 ON 仍是本單最強既有主動帳戶；新矩陣、ETF核心與BIL停泊均未取得v3.4升階資格。保留所有負結果，不升C3、不Champion、不LIVE，2026封存。',
        '', '已完成160組完整帳戶，含100組新主矩陣、40組精確復用對照及20組BIL補充，共361,920個帳戶日。2016暖機、2017–2025 USD100,000、每天盤前一批、已交割買力、最多15票，主情境實際最高9票。全部是受限調整價代理研究，非券商實收淨績效。',
        '', '## 主情境完整帳戶', '',
        '|方案|原始CAGR|原始MDD|期末USD|12v CAGR|12v MDD|',
        '|---|---:|---:|---:|---:|---:|']
    for n in names:
        x,y=a[n+'_raw'],a[n+'_12v']
        lines.append(f'|{n}|{pct(x["cagr"])}|{pct(x["mdd"])}|{number(x["end_nav"])}|{pct(y["cagr"])}|{pct(y["mdd"])}|')
    lines += ['', '12v是同一事前63日波動方法、12%年化目標、無槓桿且實際交易計費的帳戶，並非事後除以全期波動。實際波動及尾部仍不同，詳見DETAIL_TABLES與METRICS。原始報酬最高基準SMH回撤也較大；不能把低風險比較寫成原始報酬超越SMH。',
        '', '## 池子究竟有沒有輪動', '',
        '原ON的可選九股名單固定，持股會輪換，賣出後已交割資金可補到仍強持股。本單才測候選成員按歷史來源更新。歷史代理股票池2017年84股，2020-01-31才加入21股，合計105股；另有12檔事前ETF來源集合。每天資格取決於當時前一交易日價格、20日成交金額、200MA與126日正動能，月首排名選入、每日跌破趨勢退出。更新股票身分、每天資格與輪換持倉是三件事。',
        '', 'ETF包括SPY、QQQ、SMH及九個原1998產業SPDR，SOXX及槓桿／反向排除。ETF來源集合固定12檔、每日合格子池會變，不宣稱已建全美股ETF上市／退市動態名錄。原九股是歷史策略小池對照，不能拿它當無偏全市場。',
        '', '股票初始85個歷史候選、2020來源111個產業內身分，其中101個通過當期起始價格條件。最終105股有12個排除身分／退市衝突或連續代理缺口，這個全期覆蓋篩選帶存活偏誤。2025來源僅用於身分衝突排除，沒有用它向2017加入贏家；仍不能把受限池稱完整PIT市場。排除名單、啟用日、CIK與來源hash見SOURCES。',
        '', '## 規則與比較的含義', '',
        '8組因子為固定／歷史動態股票池×不持ETF／ETF共同競爭×保留空缺／補位。排序是126日動能÷過去63日波動，最多3個風險槽、直接產業最多2個、入選者過去63日相關>0.85則略過。基本面僅用已披露且未超150日的正FCF及非負成長作同分優先，缺值未冒稱基本面良好，並非全面品質股篩選。',
        '', 'stock_fill只把空槽分到仍合格個股，沒有偷放ETF；mixed_fill以合格SPY／QQQ補空槽。兩者都保留SPY趨勢G=1或0.5的風險預算。core是SPY／QQQ各四分之一、股數年度重設並跨日長抱，衛星依歷史波動壓低額度。補位只能用真正空槽，波動減碼額度屬防禦。BIL只停泊該空槽，沒有把防禦或未交割款假裝可用。整體核心加衛星仍可能有換手，不能把整帳稱低換手長抱。',
        '', '上述是這批事前規則的負結果，不代表ETF或擴池普遍無效。新小池CAGR和原ON差距同時含月頻、風險調整排序及持股規則，不能將差距全歸因池大小。真正的池／ETF／補位增量以本矩陣配對及對數損益橋歸因。',
        '', '## 閒置資金得到什麼結論', '',
        f'動態混合池補位把平均經濟現金由{pct(a["dynamic_mixed_reserve_raw"]["cash_ratio"])}降至{pct(a["dynamic_mixed_fill_raw"]["cash_ratio"])}，CAGR由{pct(a["dynamic_mixed_reserve_raw"]["cagr"])}變為{pct(a["dynamic_mixed_fill_raw"]["cagr"])}。BIL停泊為{pct(a["dynamic_mixed_park_raw"]["cagr"])}，也未改善。核心保留／廣泛ETF補位／BIL的CAGR依序為{pct(a["core_reserve_raw"]["cagr"])}/{pct(a["core_fill_raw"]["cagr"])}/{pct(a["core_park_raw"]["cagr"])}。資金使用率上升不足以抵銷成本與持倉改變。',
        '', '原ON平均21.28%是日終經濟現金含淨未交割款，不能全稱可回收idle。其盤前新分類未保存，維持UNKNOWN；未觀測欄位為null。新帳分盤前買力、掛單預留、日終現金三個時鐘，互斥只在各自時鐘成立，禁止把不同分母相加。真正的費用、未成／部分成交、已交割買力和再進場延遲見ATTRIBUTION及REENTRY_AUDIT。',
        '', '## 風險與升階驗收', '',
        '事前風險預算為最大回撤25%。原始資格需CAGR嚴格勝SPY／QQQ／SMH最高值且回撤合格。核心資格以同一12v可交易方法，要求全期與19–21、22–25均勝三ETF、回撤合格，並在25c10s及50c10s兩成本情境通過。10個主矩陣設計全部未過；2個BIL設計亦未勝三ETF。2017–18為設計參考，19–21研究、22–25後段檢查，但全部歷史已曝光，沒有全新OOS宣稱。',
        '', '年度、12／36月滾動中位數與正報酬比例、尾部、實際波動、恢復時間、集中、換手、成本與交易品質皆見完整METRICS，摘要見DETAIL_TABLES。ETF未平倉長抱沒有可比較交易勝率，不拿其空白勝率證明優劣。',
        '', '## 來源與結論邊界', '',
        '行情只用既有合法個人研究Stooq封存檔、2016–2025固定hash，沒有逐檔多源拼接。以調整價當股價、成交與整股數量是代理，實際原價／股利／分割／扣稅／可交易狀態仍未獨立核齊。歷史穿透成分及權重不完整，精確ETF+個股重複曝險UNKNOWN；直接產業、可能重疊警示與實際共跌有計算，不能把產業名稱不同稱獨立。',
        '', '[富邦官方](https://www.fbs.com.tw/OverseasStocks/OverseasStocks)可支持目前網路單25bps情境與取整規則，不證明2017–2025個人適用費率。Section31沿已保存日期表；滑價、容量、券商早期銀行時鐘、TAF轉收與權益扣稅各有代理或UNKNOWN，五情境保留。BIL身份與2007成立日期依[發行商](https://www.ssga.com/us/en/individual/etfs/state-street-spdr-bloomberg-1-3-month-t-bill-etf-bil)核對，未使用網頁2026績效。BIL不是銀行現金，費用、ETF分配扣稅及賣出交割可能吃掉停泊收益。美元帳無逐票虛加換匯費，TWD統一比較需另有可信匯率。',
        '', '直接ETF替代仍明確保留SPY／QQQ／SMH原始及12v表。SMH原始報酬較高但回撤不符25%研究預算；12v SMH在本代理較低回撤，原ON12v全期稍勝但前案時段及成本穩健性不合格。本單沒有新的可信主動增益，不改名為成功，不自動採納任何實際配置。',
        '', '## 驗證與可重播', '',
        '主帳140組／316680日，BIL20組／45240日。主矩陣重建113100個候選日、226200個新帳現金分類日；美元主匯出316680列、BIL45240列。來源／帳戶／匯出hash、NAV連續、費用、盤前預留、交割、票數、持股與資格時鐘均核。唯讀獨立審查找出核心波動防禦被誤補位，已RED→GREEN修正並重算；拒用舊輸出留ignored快照，120個非核心對照帳戶hash未改。',
        '', '重播指令依序 `python -m tools.replay_dynamic_pool_cash`、同入口 `--audit`、`--parking`、`--parking --audit`、`python -m tools.report_dynamic_pool_cash`，再跑完整unittest與governance。原始行情、逐日候選／持股／委託／成交帳本及CSV保留DATA/local，Git僅放程式、非敏感來源、指標和報告。CI與遠端讀回依TASK及STATE另證。']
    write(out/'REPORT.md','\n'.join(lines))
    details=['# 全部摘要表','', '主情境25c10s。完整逐滾動窗與所有費用結果保留METRICS／PARKING_METRICS。', '',
        '|帳戶|實際波動|12月中位累積報酬|12月正比例|36月中位累積報酬|36月正比例|年雙向換手|平均現金|恢復日曆日|',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for n in names:
        for suffix in ('raw','12v'):
            v=a[n+'_'+suffix]
            details.append(f'|{n}_{suffix}|{pct(v["realized_volatility"])}|{pct(v["rolling"]["12"]["median_net_return"])}|{pct(v["rolling"]["12"]["positive_fraction"])}|{pct(v["rolling"]["36"]["median_net_return"])}|{pct(v["rolling"]["36"]["positive_fraction"])}|{number(v["yearly_two_way_turnover"])}|{pct(v["cash_ratio"])}|{v["trough_to_recovery_calendar_days"]}|')
    details+=['','## 年度','','|帳戶|年|年報酬|期末USD|MDD|平均曝險|最大單一持倉|','|---|---:|---:|---:|---:|---:|---:|']
    for n in names:
        for suffix in ('raw','12v'):
            for y,v in a[n+'_'+suffix]['annual'].items():
                details.append(f'|{n}_{suffix}|{y}|{pct(v["net_return"])}|{number(v["end_nav"])}|{pct(v["mdd"])}|{pct(v["avg_exposure"])}|{pct(v["max_largest"])}|')
    details+=['','## 時段與成本','','|成本|帳戶|全期CAGR|MDD|19–21 CAGR|22–25 CAGR|佣金USD|規費USD|滑價USD|','|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for c in COMMON_COSTS:
        for n,v in {**m[c],**p[c]}.items():
            details.append(f'|{c}|{n}|{pct(v["cagr"])}|{pct(v["mdd"])}|{pct(v["periods"]["2019-2021"]["cagr"])}|{pct(v["periods"]["2022-2025"]["cagr"])}|{number(v["commission"])}|{number(v["section31"])}|{number(v["slippage"])}|')
    write(out/'DETAIL_TABLES.md','\n'.join(details))
    attr=['# 現金、交易與曝險歸因','',
        '金額天為USD×交易日。盤前與掛單分母為各日確認銀行買力總和，日終分母為NAV總和。分母不同，不混加。防禦優先、再機會空缺、再目標需求、最後 sizing residual 是可重播分類優先序，不是唯一經濟因果分解；residual包含整股、價格、費用緩衝與目標重設殘餘，不能再硬拆為未知實測原因。',
        '', '|帳戶|買力分母金額天|防禦|無合格機會／空槽|目標需求|其他sizing殘餘|實際預留|釋放預留金額天|',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for n in (*ARMS,'dynamic_mixed_park','core_park'):
        v=a[n+'_raw']['cash_attribution'];d=v['amount_days']
        attr.append(f'|{n}|{number(v["denominators"]["preopen"])}|{number(d["preopen"]["defense"])}|{number(d["preopen"]["no_opportunity"])}|{number(d["preopen"]["target_demand"])}|{number(d["preopen"]["sizing_residual"])}|{number(d["at_submission"]["reserved"])}|{number(v["released_reservation_amount_days"])}|')
    attr+=['','## 日終分項與實際交易','','|帳戶|銀行現金/NAV|未交割應付/NAV|未交割應收/NAV|ETF淨損益USD|個股淨損益USD|完成票|未成票|部分成交票|','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for n in ('ON',*ARMS,'dynamic_mixed_park','core_park'):
        v=a[n+'_raw'];cash=v['cash_attribution']['fractions']['end'];s=v['execution_status']
        attr.append(f'|{n}|{pct(cash["bank_cash"])}|{pct(cash["unsettled_payables"])}|{pct(cash["unsettled_receivables"])}|{number(v["net_pnl_by_type"].get("etf",0))}|{number(v["net_pnl_by_type"].get("stock",0))}|{s.get("FILLED",0)}|{s.get("LIMIT_MISS",0)+s.get("CAPACITY_MISS",0)}|{s.get("PARTIAL",0)}|')
    attr+=['','## 實際衛星進場差','','同一選入事件，兩邊原本均無持股，追到退出選入狀態前首筆實際買入。既有持股事件剔除。額外延遲按美股交易日；沒有成交維持null，沒有填成零。這是帳戶機制總效果，含銀行交割、票序、價格、容量及資金占用，不能全稱交割的單一因果。', '',
        '|比較|合格進場事件|雙方有成交|另一帳較晚|平均多等交易日|最多多等交易日|保留帳成交、另一帳未成|',
        '|---|---:|---:|---:|---:|---:|---:|']
    for n,v in comparisons.items():
        attr.append(f'|{n}|{v["entry_events"]}|{v["both_filled"]}|{v["other_later_events"]}|{number(v["mean_extra_fill_sessions"])}|{v["max_extra_fill_sessions"]}|{v["control_filled_other_unfilled"]}|')
    attr+=['','## 分散與穿透','','|帳戶|直接平均XLK|直接平均XLI|直接平均XLU|廣泛ETF|半導體/科技ETF與個股共持警示天|SPY跌2%時本帳負報酬比例|SMH跌2%時本帳負報酬比例|','|---|---:|---:|---:|---:|---:|---:|---:|']
    for n in (*ARMS,'dynamic_mixed_park','core_park'):
        v=a[n+'_raw'];g=v['mean_direct_group_exposure'];co=v['benchmark_down_2pct']
        attr.append(f'|{n}|{pct(g.get("XLK",0))}|{pct(g.get("XLI",0))}|{pct(g.get("XLU",0))}|{pct(g.get("BROAD",0))}|{v["overlap_warning_sessions"]}|{pct(co["SPY"]["negative_fraction"])}|{pct(co["SMH"]["negative_fraction"])}|')
    attr+=['','直接群組不含完整ETF穿透。警示是持科技ETF與任意個股的保守可能重疊上界，非證明該股在ETF成分，也非重疊權重。過去相關篩選及每月候選數證據在local SIGNAL_AUDIT，精確hash在AUDIT。相關只在選入時用過去63日，之後持股相關可升高。全期共跌是事後風險診斷，不作當日訊號。各股票損益及全部直接群組已列METRICS。', '',
        '額外損益橋以逐日對數報酬精確加總到終值對數差，分持股標記變化、日內成交、佣金、Section31與滑價。所有配對包含在METRICS.paired_log_bridges；費用及成交價格已改變後續持倉，不能把直接費用差當成全部淨影響。']
    write(out/'ATTRIBUTION.md','\n'.join(attr))
    print(json.dumps({'report':'saved','accounts':160,'account_days':361920,'max_tickets':9,
                      'unchanged_noncore_accounts':len(unchanged),'parking_export_rows':export_rows},sort_keys=True))


if __name__=='__main__':main()
