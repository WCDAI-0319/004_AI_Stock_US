"""Publish audited ETF-factorial summaries and verify saved USD exports."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
import hashlib
import json
import shutil

from tools.replay_etf_selection_rotation import TASK, DESIGNS, ETFS, COMMON_COSTS, BENCHMARKS, EXTRA
from tools.evaluate_watchlist_timing import LOCAL, ROOT
from tools.replay_portfolio_prototype import serialize


def pct(x):return 'UNKNOWN' if x is None else f'{D(str(x))*100:.2f}%'
def num(x):return 'UNKNOWN' if x is None else f'{D(str(x)):,.2f}'
def read(p):return json.loads(p.read_bytes())
def write(p,lines):p.write_text('\n'.join(lines)+'\n',encoding='utf-8')


def main():
    w=LOCAL/TASK;p=ROOT/'RESULTS'/TASK
    receipt=read(w/'RECEIPT.json');m=read(w/'METRICS.json');a=m['accounts']['25c_10s'];audit=read(w/'AUDIT.json')
    if audit['status']!='PASS':raise ValueError('saved audit missing')
    totals=defaultdict(lambda:[0,D(0),D(0),D(0),None,None])
    with (w/'USD_NAV_EXPORT.csv').open(encoding='utf-8',newline='') as stream:
        for r in csv.DictReader(stream):
            key=(r['scenario'],r['account']);v=totals[key]
            if r['currency']!='USD' or (v[4] and v[4]>=r['day']):raise ValueError('export clock/currency')
            v[0]+=1;v[4]=r['day'];v[5]=D(r['nav'])
            for j,k in enumerate(('commission','section31','slippage'),1):v[j]+=D(r[k])
    if set(totals)!={(c,n) for c,arms in receipt['arms_by_cost'].items() for n in arms}:raise ValueError('export coverage')
    for (c,n),v in totals.items():
        expected=m['accounts'][c][n]
        if v[0]!=2262 or v[4]!='2025-12-31' or v[5]!=D(expected['end_nav']) or any(v[j]!=D(expected[k]) for j,k in enumerate(('commission','section31','slippage'),1)):
            raise ValueError('export NAV/fees')
    # Extract historical membership diagnostics from one already computed primary account.
    first_admission={};coverage=defaultdict(Counter)
    prior=read(w/'pre-confirmation-fix/RECEIPT.json')
    unchanged=[]
    for c,accounts in receipt['account_sha256'].items():
        for n,h in accounts.items():
            if n not in ('L_T_raw','L_T_12v','C_T_raw','C_T_12v','P_T_raw','P_T_12v','walkforward_raw','walkforward_12v'):
                if h!=prior['account_sha256'][c][n]:raise ValueError('unrelated account changed in confirmation fix')
                unchanged.append((c,n))
    with (w/'LEDGERS.jsonl').open('rb') as stream:
        for line in stream:
            record=json.loads(line)
            if record['scenario']=='25c_10s' and record['name']=='L_Q_raw':
                for row in record['daily']:
                    qualified=row['policy_trace']['qualified'];ranking=row['policy_trace']['ranking']
                    year=row['day'][:4]
                    coverage[year]['sessions']+=1;coverage[year]['qualified_asset_days']+=len(qualified);coverage[year]['signal_candidate_days']+=len(ranking)
                    for s in qualified:first_admission.setdefault(s,row['day'])
                break
    audit.update(usd_export_rows=sum(v[0] for v in totals.values()),usd_export_fees_nav_dates='PASS',
                 confirmation_fix_unrelated_accounts_unchanged=len(unchanged))
    (p/'AUDIT.json').write_bytes(serialize(audit))
    for n in ('METRICS.json','ROTATIONS.json','FRICTION_BREAKEVEN.json','META_DECISIONS.json'):
        shutil.copy2(w/n,p/n)
    sources={**receipt,'first_historical_admission':first_admission,'membership_by_year':coverage,
        'public_primary_identity_sources':[
            'https://www.ssga.com/us/en/individual/etfs/state-street-communication-services-select-sector-spdr-etf-xlc',
            'https://www.ssga.com/us/en/intermediary/etfs/state-street-real-estate-select-sector-spdr-etf-xlre',
            'https://www.ishares.com/us/products/etf-investments',
            'https://www.spdrgoldshares.com/usa/gld/',
            'https://www.invesco.com/qqq-etf/en/about.html',
            'https://www.fbs.com.tw/OverseasStocks/OverseasStocks'],
        'metadata_boundary':'issuer identity/inception/listing only; no2026 prices, returns, yields, holdings or ratings used',
        'selection_boundary':'finite economic category universe; omitted/dead ETF population UNKNOWN; no all-history completeness filter',
        'formal_execution_distributions_withholding_lookthrough':'UNKNOWN_NOT_CERTIFIED',
        'verification_unrelated_hashes_unchanged':len(unchanged),'research_budget_twd':0}
    # Generic pre2016 bounds are not actual historical listing dates.
    for s,v in sources['universe'].items():
        v['admission_not_before']=v.pop('listing')
        if s not in ('XLC','XLRE'):v['exact_listing_date']='UNKNOWN_PRE2016_EXISTENCE_SUPPORTED'
    (p/'SOURCES.json').write_bytes(serialize(sources))
    (p/'EXPORT_METADATA.json').write_bytes(serialize({'currency':'USD','initial_capital':100000,'sessions':'2017-01-03/2025-12-31',
        'warmup':'2016','seal':'2026_SEALED','fees':'public commission25/50bps, datedSection31, slippage0/10/25bps, named capacity scenarios',
        'execution':'BANK_ONLY; one frozen preopen batch,max15 actual tickets including misses; source settlement clocks',
        'cash':'zero-yield modeled bank cash; BIL is a traded candidate, not free interest',
        'distributions':'embedded adjusted-price proxy; independent cash/withholding UNKNOWN; no double-count',
        'fx':'UNKNOWN_NOT_CONVERTED','local_nav_export_sha256':receipt['local_exports_sha256']['USD_NAV_EXPORT.csv']}))
    lines=['# ETF主力篩選與續抱／輪動研究','',
        '**DECISION_READY_NEGATIVE。ETF-only完整主體已建立，本輪九種選擇×持有機制沒有取得v3.4主動資格。保留ETF主力方向及直接長抱替代，這個負結果不等於ETF不適合作主力。**',
        '', '176組完整帳戶、398112帳戶日，含9個主要設計、等權控制、過去資料選模型的真實連續交易帳戶、有限相鄰敏感度及40組復用對照。2016暖機、2017–2025 USD100000、單批盤前、BANK_ONLY、每日最多15票含未成／部分成交，最高實際15票。所有數字均為受限調整價代理，不是正式個人實收淨績效。',
        '', '## 三種篩選 × 三種持有', '',
        '|篩選|季度續抱Q CAGR／MDD|月度排名緩衝B CAGR／MDD|每週持續確認T CAGR／MDD|',
        '|---|---:|---:|---:|']
    for s,label in (('L','126日動能水準'),('C','多期相對強弱與變化'),('P','動能乘歷史持續性')):
        cells=[f'{pct(a[s+"_"+h+"_raw"]["cagr"])} / {pct(a[s+"_"+h+"_raw"]["mdd"])}' for h in ('Q','B','T')]
        lines.append('|'+label+'|'+'|'.join(cells)+'|')
    lines+=['','主情境每邊佣金25bps、滑價10bps與日期Section31。三種篩選共用歷史資格、最多2個ETF等權風險槽與SPY200MA的G=1/.5。兩個槽是本輪集中度研究選擇，非使用者永久限制。沒有沿用舊三槽或0.85相關剔除。C/P沒有同時改成低曝險規則，另用相同12v方法比較風險。',
        '', 'Q季首排名並續抱到下次檢查；B月首保留前4名，只有落後且挑戰者優勢跨越固定分數／成本門檻才換；T需連續兩週前2名確認，日趨勢失效須連續5個已完成收盤，或被確認更優者替換。資格喪失另行退出。0.05與4倍往返摩擦是分數優勢門檻，動能分數不是校準預期報酬。完整協定和修正回執在TASK。',
        '', '## 完整帳戶對照', '',
        '|方案|原始CAGR|原始MDD|期末USD|12v CAGR|12v MDD|', '|---|---:|---:|---:|---:|---:|']
    names=('L_Q','P_Q','equal_annual','equal_G','walkforward','L_month','L_halfyear','L_B03','L_B07','SPY','QQQ','SMH','ON')
    for n in names:
        x,y=a[n+'_raw'],a[n+'_12v']
        lines.append(f'|{n}|{pct(x["cagr"])}|{pct(x["mdd"])}|{num(x["end_nav"])}|{pct(y["cagr"])}|{pct(y["mdd"])}|')
    lines += ['', '主要矩陣原始最佳L_Q為10.94%，風險匹配最佳P_Q為8.44%。半年續抱敏感度11.42%較高，但回撤30.22%，亦輸直接ETF；不能看完敏感度把它升為已鎖定主設計。等權無擇時11.90%優於全部主要矩陣；同G等權9.45%，L_Q與P_Q原始稍勝，但承擔更多實現回撤。同12v下相對增量很小，成本與時間分段不能支持對三ETF的穩健優勢。',
        '', '12v以各帳過去63日實現波動、相同12%目標、無槓桿及實際成交費用重播；不是事後按全期波動相除。實際波動不完全相同，詳表列明。固定25%研究MDD門檻未倒改，沒有任何主要設計或walkforward通過原始／核心兩路資格。三固定ETF全部報告，不能事後選較弱者；ON僅歷史帳戶對照，未作新ETF主力或維持九股框架。',
        '', '## 候選池與歷史時點', '',
        '按經濟類別擴展至21個來源ETF：原SPY／QQQ／SMH與九個產業SPDR，再加XLRE／XLC、IWM／EFA／EEM、BIL／IEF／TLT與GLD。股票、槓桿、反向及SOXX不在主體。全球股票、美國公債與黃金仍是美國掛牌工具，但風險來源不同；不把長債或黃金叫作無風險現金。',
        '', f'每日前一收盤至少USD5、20日均成交金額10m、252連續有效歷史後，才有交易資格。訊號另需126日正報酬及200MA上。XLC依[發行商上市資料](https://www.ssga.com/us/en/individual/etfs/state-street-communication-services-select-sector-spdr-etf-xlc)2018-06-19後才存在，來源首日2018-06-21，實際首次合格{first_admission.get("XLC","UNKNOWN")}。XLRE保留兩個2016缺值，連續歷史重建後首次合格{first_admission.get("XLRE","UNKNOWN")}；沒有因全期不完整刪除整檔。未上市對齊值僅供矩陣維度，不可成交或當真報價；先前／當前持有及任何成交碰到缺值均拒絕驗收。',
        '', '這是有限類別樣本，不是完整PIT ETF全市場。沒有依2017–2025勝負刪掉基金，也沒有用全期完整度篩選，但從現存供應者／類別選工具仍有選樣與存活偏誤，退市ETF母體UNKNOWN。發行商今日頁面只用於身份與歷史成立／上市日，2026行情、收益率、持股與評等不進研究。官方來源見SOURCES。',
        '', '## 輪動究竟交付多少增量', '',
        '所有持有與篩選主效應／交互、相同篩選對Q續抱及同G等權的對數終值橋均保存。C的變化項未增益，B/T沒有因更常檢查就勝出；B甚至可能較少總交易，但選入／退出時機仍較差，不能把所有落後歸因手續費。',
        '', '替換事件從新ETF首筆實際買入當日收盤起，對照原ETF繼續持有的5／10／20／60交易日。尚未買入、樣本尾端不足與舊部位其實未持有均有標記。另保留訊號日起的意圖診斷與市場G分組；未把事件平均相加成帳戶收益。往返摩擦是假想同費率的轉換扣減，非逐筆實收歸因。真實持倉、未成／部分成交及費用則已在完整帳戶中實算。',
        '', 'Friction表提供成本前對數差、增量標準化成交名目與局部線性損益兩平bps。負值表示該配對成本前就落後；null表示增量成交名目不為正，不能捏造唯一正成本門檻。這不是以新費率獨立重播的精確臨界點。全部事件及市場分組見ROTATIONS，摘要見DIAGNOSTICS。',
        '', '## 時間先後與穩健性', '',
        '2017–18作設計參考，19–21研究、22–25後段檢查；本資料反覆曝光，不稱新OOS。五種佣金／滑價／容量情境及月／季／半年、緩衝0.03／0.05／0.07有限相鄰診斷全部保留，沒有無限掃參。',
        '', 'walkforward從2019起每年只用前兩個完整曆年的帳戶表現／回撤選9個設計之一，2017–18事前預設L_Q。選定後用該影子帳前日實際部位權重，在另一個連續帳戶實際交易、交割並付費。沒有拿年度冠軍NAV拼接；35次年度選擇的最後觀測日均早於決策日。全期8.64%、12v6.64%，未證明可靠選模能力。',
        '', '## 現金與集中風險', '',
        f'以25c10s的2017–2021選出P_Q後，完整期機會空缺金額天/NAV金額天為{pct(m["cash_materiality"]["vacancy_amount_days_over_nav_amount_days"])}，低於事前5%觸發值。不是把約11%總現金都當idle，防禦、已交割可用、掛單預留、在途與整股／未成殘餘分時鐘保留。依註冊協定不追加BIL補位或重啟九股ON現金單，沒有以滿倉掩蓋篩選失敗。',
        '', '所有ETF貢獻、集中、科技／廣泛ETF共持、實際相關與共跌已計算。相關不是事前硬剔除門檻，不能把兩檔ETF視為天然分散；歷史精確成分穿透權重UNKNOWN。趨勢保留另報ETF大漲日收盤是否持有，這是曝險診斷，非完整大行情獲利捕捉率。',
        '', '## 結論與證據邊界', '',
        '本輪保留ETF主體，淘汰這9組作主動升階方案。直接SPY／QQQ／SMH長抱及同風險表是明確替代；SMH原始30.18%伴隨45.30%回撤，不能以高報酬忽略核心風險。其12v13.16%／17.23%回撤只作同口徑研究參照，不自動成為實際配置。沒有新的可採主動輪動增益，也不回到固定九股當主力。',
        '', '既有合法Stooq封存調整價，股息內嵌，不重扣ETF費用或重加分配；獨立現金股息、分割後原價／股數／成交量、扣稅、歷史真實買力時鐘與個人實收費用仍不完整。富邦公開25bps套歷史是反事實成本情境，Section31按已保存日期表。價格、容量與滑價為明示代理，原始可交易狀態及完整退市母體未驗收。故結論限本次探索，不是正式淨績效、FREEZE或LIVE。',
        '', '完整回測、因果重建與核帳已通過；逐日候選、排名、部位、票、成交、現金及美元CSV留DATA/local，來源hash及非敏感衍生報告入Git。審查、測試、精確提交CI與遠端讀回各有獨立證據，以TASK／STATE／VERIFICATION為準。2026封存。']
    write(p/'REPORT.md',lines)
    detail=['# 全方案年度、滾動與成本表','', '|成本|帳戶|CAGR|MDD|實際波動|19–21 CAGR|22–25 CAGR|年雙向換手|實際票|同股去重日|', '|---|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for c,accounts in m['accounts'].items():
        for n,v in accounts.items():detail.append(f'|{c}|{n}|{pct(v["cagr"])}|{pct(v["mdd"])}|{pct(v["realized_volatility"])}|{pct(v["periods"]["2019-2021"]["cagr"])}|{pct(v["periods"]["2022-2025"]["cagr"])}|{num(v["yearly_two_way_turnover"])}|{v["orders"]}|{v.get("deduplicated_symbol_days","SOURCE_NOT_RECOMPUTED")}|')
    detail+=['','## 年度','','|帳戶|年|年報酬|期末USD|MDD|曝險|單一最大持倉|佣金／滑價USD|','|---|---:|---:|---:|---:|---:|---:|---:|']
    for n,v in a.items():
        for y,x in v['annual'].items():detail.append(f'|{n}|{y}|{pct(x["net_return"])}|{num(x["end_nav"])}|{pct(x["mdd"])}|{pct(x["avg_exposure"])}|{pct(x["max_largest"])}|{num(D(x["commission"])+D(x["slippage"]))}|')
    detail+=['','## 滾動與尾部','','|帳戶|12月中位累積／正比例|36月中位累積／正比例|每日5%ES|恢復日曆日|','|---|---:|---:|---:|---:|']
    for n,v in a.items():detail.append(f'|{n}|{pct(v["rolling"]["12"]["median_net_return"])} / {pct(v["rolling"]["12"]["positive_fraction"])}|{pct(v["rolling"]["36"]["median_net_return"])} / {pct(v["rolling"]["36"]["positive_fraction"])}|{pct(v["es_5pct_daily"])}|{v["trough_to_recovery_calendar_days"] if v["trough_to_recovery_calendar_days"] is not None else "未恢復"}|')
    write(p/'DETAIL_TABLES.md',detail)
    rotations=read(w/'ROTATIONS.json')['25c_10s'];friction=read(w/'FRICTION_BREAKEVEN.json')['25c_10s']
    diag=['# 輪動、成本與現金診斷','', '轉換事件依實際首筆買入日收盤起算，存在重疊／依存，不可相加成帳戶收益或當獨立顯著樣本。舊ETF上漲且新ETF相對落後才列錯過反彈，兩者皆跌不混入。', '',
        '|設計|期間|事件|未買入|尾端不足或未買入|平均相對報酬|扣假想轉換摩擦後|淨相對勝率|錯過舊ETF反彈|',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for n,v in rotations.items():
        for h,x in v['forward'].items():diag.append(f'|{n}|{h}|{x["events"]}|{v["never_bought_during_selection"]}|{x["incomplete_end_windows"]}|{pct(x["mean_gross_relative"])}|{pct(x["mean_net_relative"])}|{pct(x["net_win_fraction"])}|{pct(x["missed_rebound_fraction"])}|')
    diag+=['','## 分數與持有主效應／交互','','|篩選|持有|原始CAGR|相對L同持有|相對Q同篩選|雙差交互|','|---|---|---:|---:|---:|---:|']
    for s,holds in m['effects'].items():
        for h,v in holds.items():diag.append(f'|{s}|{h}|{pct(v["cagr"])}|{pct(v["selector_delta_vs_L_same_hold"])}|{pct(v["holding_delta_vs_Q_same_selector"])}|{pct(v["interaction_delta"])}|')
    diag+=['','## 摩擦門檻','','局部線性估計；負bps表示成本前已落後，null表示增量名目不正，不宣稱存在唯一正臨界費率。明細JSON保留精確對數橋。', '', '|配對|淨終值對數差|成本前對數差|增量標準化名目|局部損平總摩擦bps|','|---|---:|---:|---:|---:|']
    for n,v in friction.items():diag.append(f'|{n}|{num(v["terminal_log_gap"])}|{num(v["before_direct_friction_log_gap"])}|{num(v["incremental_normalized_notional"])}|{num(v["local_all_in_breakeven_bps"])}|')
    diag+=['','## 現金三時鐘','','盤前及掛單金額天以銀行買力為分母，日終以NAV為分母，不混加。下表金額為USD×交易日；防禦先分、再空槽、再需求、最後整股／價格／費用及目標殘餘。原ON新盤前欄位未保存，保持UNKNOWN。', '',
        '|帳戶|銀行買力金額天|防禦|機會空缺|目標需求|其他sizing|預留|日終銀行現金/NAV|未交割應付/NAV|未交割應收/NAV|',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    for n in (*DESIGNS,'equal_annual','equal_G','walkforward'):
        v=a[n+'_raw']['cash_attribution'];b=v['amount_days'];end=v['fractions']['end']
        diag.append(f'|{n}|{num(v["denominators"]["preopen"])}|{num(b["preopen"]["defense"])}|{num(b["preopen"]["no_opportunity"])}|{num(b["preopen"]["target_demand"])}|{num(b["preopen"]["sizing_residual"])}|{num(b["at_submission"]["reserved"])}|{pct(end["bank_cash"])}|{pct(end["unsettled_payables"])}|{pct(end["unsettled_receivables"])}|')
    diag+=['','## 共同下跌與ETF貢獻','','精確歷史穿透權重UNKNOWN。大漲日持有指收盤有部位，並非盤中全程持有或收益歸因。完整逐ETF淨損益、集中與相關保留METRICS。', '',
        '|設計|科技／廣泛ETF共持天|與QQQ相關|SPY跌2%時本帳下跌比例|SMH跌2%時本帳下跌比例|完成／未成／部分票|',
        '|---|---:|---:|---:|---:|---:|']
    for n in DESIGNS:
        v=a[n+'_raw'];s=v['execution_status'];co=v['benchmark_stress_co_decline']
        diag.append(f'|{n}|{v["technology_broad_overlap_sessions"]}|{num(v["full_period_correlation_diagnostic"]["QQQ"])}|{pct(co["SPY"]["negative_fraction"])}|{pct(co["SMH"]["negative_fraction"])}|{s.get("FILLED",0)}/{s.get("LIMIT_MISS",0)+s.get("CAPACITY_MISS",0)}/{s.get("PARTIAL",0)}|')
    write(p/'DIAGNOSTICS.md',diag)
    print(json.dumps({'reports':'PASS','accounts':audit['accounts'],'usd_export_rows':audit['usd_export_rows'],
        'unchanged_accounts':len(unchanged),'first_admission':{s:first_admission.get(s) for s in ('XLRE','XLC')},
        'new_strategy_ready':any(any(v.values()) for v in m['readiness'].values())},sort_keys=True))


if __name__=='__main__':main()
