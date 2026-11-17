"""Reconcile database-derived selections and record bounded research conclusions."""
import csv,json,hashlib
from collections import Counter,defaultdict
from datetime import date
from decimal import Decimal as D
from pathlib import Path
from statistics import median
from tools.historical_research_db import connect,ingest,build,OUT,CACHE,ROOT,digest
from tools.database_catalog import catalog
from tools.database_selection import bars as source_bars,load_csv,write
from tools.database_financial import get_contexts,legacy_records
from CODE.gim_satellite_inputs import financial_records,select_financial
from CODE.cash_ledger import public_fee,section31_rate

ZERO=D(0)

def dump(name,value):
    (OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf-8')

def window(period,cal):
    year=int(period[:4]);quarter=int(period[-1]);start=f'{year}{quarter*3-2:02d}01'
    end=f'{year+1}0101' if quarter==4 else f'{year}{quarter*3+1:02d}01'
    days=[day for day in cal if start<=day<end];after=[day for day in cal if day>=end]
    return days[0],days[-1],after[0] if after else None,days

def independent_return(entry,exit_price,day,cost):
    # Reuse the established fee schedule, independently reconstruct the cash bridge.
    shares=D(10000)/(entry*D('1.001'))
    gross_sale=shares*exit_price*D('.999')
    buy_fee,_=public_fee(D(10000),False,ZERO,commission_bps=cost)
    sell_fee,regulatory=public_fee(gross_sale,True,section31_rate(date.fromisoformat(day[:4]+'-'+day[4:6]+'-'+day[6:])),commission_bps=cost)
    return (gross_sale-sell_fee-regulatory-D(10000)-buy_fee)/(D(10000)+buy_fee)

def contrast(effects,left,right,scope,label,cost):
    a={r['period']:D(r['net_proxy']) for r in effects if r['method']==left and r['label']==label and int(r['commission_bps'])==cost and r['net_proxy'] and (scope!='MAIN8' or r['period']>='2024Q1')}
    b={r['period']:D(r['net_proxy']) for r in effects if r['method']==right and r['label']==label and int(r['commission_bps'])==cost and r['net_proxy']}
    values=[a[p]-b[p] for p in sorted(set(a)&set(b))]
    return {'scope':scope,'left':left,'right':right,'label':label,'commission_bps':cost,'paired_quarters':len(values),'positive_difference':sum(x>0 for x in values),'median_difference':median(values) if values else None,'mean_difference':sum(values,ZERO)/len(values) if values else None,'worst_difference':min(values) if values else None,'best_difference':max(values) if values else None}

def replay_updates(c):
    first=json.loads((OUT/'DATABASE_RECEIPT.json').read_bytes())
    before=dict(c.execute('SELECT kind,count(*) FROM observations GROUP BY kind'))
    build();catalog()
    replay=json.loads((OUT/'DATABASE_RECEIPT.json').read_bytes());cat=json.loads((OUT/'CATALOG_RECEIPT.json').read_bytes())
    assert all(r['status']=='NOOP' for r in replay['updates']+cat['updates'])
    missing=CACHE/'acceptance-intentionally-absent-source.json'
    assert not missing.exists()
    failed=ingest(c,missing,'ACCEPTANCE_PROBE',lambda _:iter(()))
    after=dict(c.execute('SELECT kind,count(*) FROM observations GROUP BY kind'))
    assert failed['status']=='FAILED_RETAIN_PREVIOUS' and before==after
    receipts=[dict(zip(('kind','outcome','detail'),r)) for r in c.execute('SELECT kind,outcome,detail FROM receipts')]
    dump('DATABASE_UPDATE_CHECK.json',{'initial_or_latest_import':first,'replay_outcomes':Counter(r['status'] for r in replay['updates']+cat['updates']),'partial_missing_source':failed,'row_counts_before':before,'row_counts_after':after,'failure_receipts':receipts,'recovery_evidence':'Initial price-header failure is retained in receipts; corrected price import exists and all replayed sources are NOOP. Parser v2 is a distinct observation kind; original financial observations are retained.'})

def run():
    c=connect();sources=json.loads((OUT/'SOURCES.json').read_bytes());effects=load_csv(OUT/'PAIRED_EFFECTS.csv');tops=load_csv(OUT/'HISTORICAL_TOP20.csv');recs=load_csv(OUT/'TOP10.csv');method_rows=load_csv(OUT/'METHOD_SELECTIONS.csv');coverage=load_csv(OUT/'COVERAGE.csv');funnel=load_csv(OUT/'SELECTION_FUNNEL.csv')
    def bars(connection,ticker):return source_bars(connection,ticker,sources['source_id_limit'])
    assert digest(OUT/'PROTOCOL.md')==sources['protocol_sha256']
    assert c.execute("SELECT max(observed_day) FROM observations WHERE kind='price'").fetchone()[0]<='20251231'
    assert c.execute("SELECT count(*) FROM observations WHERE kind='price' AND observed_day>='20260101'").fetchone()[0]==0
    assert len(coverage)==20 and sum(r['coverage']=='DATED_MASTER_PROXY' for r in coverage)==13
    primary=defaultdict(list);main=defaultdict(list);selected=defaultdict(list)
    for r in tops:primary[r['period']].append(r)
    for r in recs:main[r['period']].append(r)
    for r in method_rows:selected[r['period'],r['method']].append(r['ticker'])
    assert len(tops)==260 and len(main)==8 and all(len(rs)==20 for rs in primary.values())
    facts_checked=0
    oldmap=json.loads((ROOT/'RESULTS/us-quarterly-quality-first-longrun-20261117/SOURCES.json').read_bytes())['financial_files']
    cal=sorted(bars(c,'SPY'))
    # Exact parity with the archived raw-file parser: this is a data-flow change only.
    for ticker,meta in oldmap.items():
        sid,uri=c.execute("SELECT id,uri FROM sources WHERE kind='financial_context_v2' AND sha=?",(meta['sha256'],)).fetchone()
        original=financial_records(Path(uri));normalized=legacy_records(get_contexts(c,meta['cik'],sid))
        assert original==normalized,('financial context parity',ticker)
        for period in primary:
            entry,_,_,_=window(period,cal);cut=cal[cal.index(entry)-1];day=date.fromisoformat(cut[:4]+'-'+cut[4:6]+'-'+cut[6:])
            assert select_financial(original,day)==select_financial(normalized,day);facts_checked+=1
    for period,rs in main.items():
        chosen=set(selected[period,'NEW_M1_B']);assert len(chosen)<=10
        assert chosen<=set(r['ticker'] for r in primary[period])
        assert set(r['ticker'] for r in rs)==chosen
        assert max(Counter(r['coarse_group'] for r in rs).values())<=3
        for r in rs:
            if r['kind']=='STOCK':
                assert r['financial_status']=='ELIGIBLE' and D(r['fcf_margin'])>0
                assert r['filed'].replace('-','')<r['cutoff']
                assert r['form'] in ('10-K','10-Q','20-F','6-K','20-F/A','6-K/A')
    assert all(not r['final_list'] and not r['focus'] for r in load_csv(OUT/'USER_CHOICES.csv'))
    quotes={t:bars(c,t) for t in set(r['ticker'] for r in method_rows)|set(r['ticker'] for r in tops)|{'SPY','QQQ','SMH'}}
    checked=0;unknown=0;max_error=ZERO
    for r in effects:
        period=r['period'];method=r['method'];entry,mark,exit_day,_=window(period,cal)
        names=([method] if method in ('SPY','QQQ','SMH') else [x['ticker'] for x in primary[period]][:(10 if method=='PRIMARY_PLAIN_TOP10' else 20)] if method in ('PRIMARY_TOP20','PRIMARY_PLAIN_TOP10') else selected[period,method])
        assert len(names)==int(r['n'])
        day=mark if r['label']=='MARK_CLOSE' else exit_day;index=3 if r['label']=='MARK_CLOSE' else 0
        returns=[independent_return(quotes[t][entry][0],quotes[t][day][index],day,int(r['commission_bps'])) for t in names if day and entry in quotes[t] and day in quotes[t]]
        assert len(returns)==int(r['calculated'])
        if names and len(returns)==len(names):
            delta=abs(sum(returns,ZERO)/len(returns)-D(r['net_proxy']));assert delta<D('1e-24');max_error=max(max_error,delta);checked+=1
        else:assert not r['net_proxy'];unknown+=1
    # Data-flow refactor must leave all preexisting outcome values unchanged.
    earlier=CACHE/'pre-normalized-effects.csv'
    if earlier.exists():assert earlier.read_bytes()==(OUT/'PAIRED_EFFECTS.csv').read_bytes()
    paths=[];concentration=[];feasibility=[];gaps=[];gapkeys=set()
    for method in ('OLD_M1_A','NEW_M1_B','ETF_ONLY','PRIMARY_TOP20','PRIMARY_PLAIN_TOP10','SPY','QQQ','SMH'):
        previous=None
        for period in sorted(primary):
            names=[method] if method in ('SPY','QQQ','SMH') else [x['ticker'] for x in primary[period]][:(10 if method=='PRIMARY_PLAIN_TOP10' else 20)] if method in ('PRIMARY_TOP20','PRIMARY_PLAIN_TOP10') else selected[period,method]
            entry,_,_,days=window(period,cal);available=bool(names) and all(d in quotes[t] for t in names for d in days)
            for t in names:
                for day in days:
                    if day not in quotes[t] and (period,t,day) not in gapkeys:
                        gapkeys.add((period,t,day));row=c.execute("SELECT payload FROM observations WHERE kind='price' AND observed_day=? AND json_extract(payload,'$.ticker')=? ORDER BY source_id DESC LIMIT 1",(day,t)).fetchone()
                        gaps.append({'period':period,'ticker':t,'day':day,'issue':'STORED_BAR_INVALID_OHLC_OR_NONPOSITIVE_VOLUME' if row else 'SOURCE_DAY_ABSENT','stored_source_row':bool(row),'halt_status':'UNKNOWN','carry':False,'effect':'No artificial fill; quarter path MDD UNKNOWN when required day missing'})
            peak=D(1);mdd=ZERO;underwater=0;longest=0;peakday=entry;recovery=None
            if available:
                for day in days:
                    nav=sum((quotes[t][day][3]/quotes[t][entry][0] for t in names),ZERO)/len(names)
                    if nav>=peak:
                        peak=nav;peakday=day;underwater=0;recovery=day
                    else:underwater+=1;longest=max(longest,underwater)
                    mdd=min(mdd,nav/peak-1)
            paths.append({'period':period,'method':method,'n':len(names),'complete_days':available,'gross_close_proxy_mdd':mdd if available else None,'longest_underwater_sessions_within_quarter':longest if available else None,'ends_at_peak':(underwater==0) if available else None,'last_peak_recovery_day':recovery,'scope':'Quarter-local gross adjusted close proxy; no continuous account, fees, or overnight next-open drawdown'})
            groups=Counter(r['coarse_group'] for r in method_rows if r['period']==period and r['method']==method)
            overlap=len(set(names)&set(previous)) if previous is not None else None
            concentration.append({'period':period,'method':method,'n':len(names),'coarse_resource_count':groups['RESOURCE'],'coarse_tech_count':groups['TECH'],'largest_nominal_group_count':max(groups.values()) if groups else None,'overlap_previous_quarter':overlap,'new_names':len(set(names)-set(previous)) if previous is not None else None,'limit':'Count concentration and identity turnover only; ETF overlap weights and actual share turnover UNKNOWN'})
            previous=names
            if method in ('NEW_M1_B','SPY','QQQ','SMH'):
                for t in names:
                    row=c.execute("SELECT payload FROM observations WHERE kind='price' AND observed_day=? AND json_extract(payload,'$.ticker')=? ORDER BY source_id DESC LIMIT 1",(entry,t)).fetchone();payload=json.loads(row[0]) if row else {}
                    action_count=c.execute("SELECT count(*) FROM observations WHERE kind='corporate_action' AND json_extract(payload,'$.ticker')=?",(t,)).fetchone()[0]
                    assert payload.get('raw_price') is None
                    feasibility.append({'period':period,'method':method,'ticker':t,'entry':entry,'adjusted_open_available':entry in quotes[t],'original_unadjusted_open':None,'split_share_factor':None,'complete_dividend_cash':None,'action_observation_count':action_count,'broker_actual_fee':'UNKNOWN','attempt':'USD100000_15_TICKET_CURRENT_SETTLEMENT_PREREQUISITE_CHECK','outcome':'BLOCKED_RAW_PRICE_AND_COMPLETE_RIGHTS','continuous_account_cagr':None})
    write('HOLDING_PATH.csv',paths);write('CONCENTRATION_TURNOVER.csv',concentration);write('ACCOUNT_FEASIBILITY.csv',feasibility);write('PRICE_GAPS.csv',gaps,['period','ticker','day','issue','stored_source_row','halt_status','carry','effect'])
    pairs=[('NEW_M1_A','OLD_M1_A'),('NEW_M2_A','OLD_M2_A'),('OLD_M2_A','OLD_M1_A'),('NEW_M2_A','NEW_M1_A'),('NEW_M1_B','NEW_M1_A'),('NEW_M2_B','NEW_M1_B'),('NEW_M1_B','OBS_M1_B'),('NEW_M1_B','NEW_M1_LEGACY_GROUP'),('NEW_M1_B','ETF_ONLY'),('NEW_M1_B','PRIMARY_TOP20'),('NEW_M1_B','PRIMARY_PLAIN_TOP10')]+[(m,b) for m in sources['methods'] for b in ('SPY','QQQ','SMH')]
    contrasts=[contrast(effects,a,b,scope,label,cost) for a,b in pairs for scope in ('MAIN8','ALL13') for label in ('MARK_CLOSE','NEXT_OPEN_EXIT') for cost in (25,50)]
    write('CONTRASTS.csv',contrasts)
    lookup={(r['period'],r['method'],r['label'],r['commission_bps']):D(r['net_proxy']) for r in effects if r['net_proxy']}
    interactions=[]
    for period in sorted(primary):
        for label in ('MARK_CLOSE','NEXT_OPEN_EXIT'):
            for cost in ('25','50'):
                values=[lookup.get((period,m,label,cost)) for m in ('OLD_M1_A','OLD_M2_A','NEW_M1_A','NEW_M2_A')]
                a,b,e,d=values
                interactions.append({'period':period,'label':label,'commission_bps':cost,'coverage_M1':e-a if None not in (a,e) else None,'coverage_M2':d-b if None not in (b,d) else None,'coverage_x_ranking':d-b-e+a if None not in values else None,'meaning':'Paired 2x2, same universe identities/classification/policy A; finance coverage expansion only'})
    write('INTERACTIONS.csv',interactions)
    timerows=[]
    for scope in ('2022-2023','2024','2025','MAIN8','ALL13'):
        for method in sorted({r['method'] for r in effects}):
            for label in ('MARK_CLOSE','NEXT_OPEN_EXIT'):
                for cost in ('25','50'):
                    rows=[r for r in effects if r['method']==method and r['label']==label and r['commission_bps']==cost and (scope=='ALL13' or scope=='MAIN8' and r['period']>='2024Q1' or scope=='2022-2023' and r['period']<'2024Q1' or r['period'].startswith(scope))]
                    values=[D(r['net_proxy']) for r in rows if r['net_proxy']]
                    timerows.append({'scope':scope,'method':method,'label':label,'commission_bps':cost,'quarter_count':len(rows),'complete_quarters':len(values),'mean_quarter_proxy':sum(values,ZERO)/len(values) if values else None,'median_quarter_proxy':median(values) if values else None,'positive_quarters':sum(v>0 for v in values),'worst_quarter_proxy':min(values) if values else None,'meaning':'Quarter statistics only; not an annual return or continuous account CAGR'})
    write('TIME_ROBUSTNESS.csv',timerows)
    oldcounts={r['period']:r for r in load_csv(ROOT/'RESULTS/us-quarterly-quality-first-longrun-20261117/LONGRUN_COUNTS.csv')};broad={r['period']:r for r in coverage};history=[]
    for y in range(2017,2026):
        for q in range(1,5):
            p=f'{y}Q{q}';b=broad.get(p,{});old=oldcounts.get(p,{})
            history.append({'period':p,'broad_status':b.get('coverage','NO_BROAD_DATED_MASTER'),'broad_snapshot':b.get('snapshot','UNKNOWN'),'broad_price_count':b.get('price_eligible'),'old105_price_stock':old.get('price_stock'),'old105_observed_stock':old.get('observed_stock'),'old_control_effects':'../us-quarterly-quality-first-longrun-20261117/LONGRUN_EFFECTS.csv','meaning':'Original 105 issuer cohort retained as frozen limited control; not expanded full-market 36 quarters'})
    write('HISTORY_COVERAGE.csv',history)
    stagecounts=Counter((r['period'],r['stage']) for r in funnel);stages=[{'period':p,'stage':s,'count':n,'selected_future_nonpositive':sum(r['period']==p and r['stage']==s and bool(r['forward_proxy']) and D(r['forward_proxy'])<=0 for r in funnel)} for (p,s),n in sorted(stagecounts.items())]
    write('FUNNEL_COUNTS.csv',stages)
    replay_updates(c)
    # Validate all source versions are the exact bytes used; large price archive is checked once.
    source_hash_checks=[]
    for sid,sha,kind,uri in sources['database_sources']:
        assert digest(Path(uri))==sha,('source changed',sid)
        source_hash_checks.append({'source_id':sid,'kind':kind,'sha256':sha,'verified':True})
    dump('AUDIT.json',{'status':'PASS_BOUNDED_PROXY_RECONCILIATION','effect_rows':len(effects),'reconciled_complete_effects':checked,'unknown_effects_retained':unknown,'max_decimal_error':max_error,'financial_context_parity_checks':facts_checked,'source_version_hash_checks':source_hash_checks,'database_counts':dict(c.execute('SELECT kind,count(*) FROM observations GROUP BY kind')),'database_source_versions':c.execute('SELECT count(*) FROM sources').fetchone()[0],'zero_2026_prices':True,'main_quarters':8,'main_top20_rows':sum(len(rs) for p,rs in primary.items() if p>='2024Q1'),'main_top10_rows':len(recs),'broad_quarters':13,'historical_top20_rows':len(tops),'account_prerequisite_attempts':len(feasibility),'account_status':'BLOCKED_RAW_PRICE_AND_COMPLETE_RIGHTS','adoption':'NOT_ESTABLISHED','limits':['Historical master snapshots, not certified daily lifecycle','Only 110 financial mappings; incomplete market denominator','Current companyfacts reconstruction is not a first-seen vintage archive','Price adjustment and ETF lookthrough unknown','All historical windows previously exposed; no OOS claim','No real-share continuous account CAGR; 2025Q4 next-open exit remains UNKNOWN']})
    paths_to_hash=sorted([p for p in OUT.iterdir() if p.suffix in ('.csv','.json','.md') and p.name not in ('HASHES.json','TASK.md','STATE.md','INPUT.md')]+[ROOT/'tools'/n for n in ('historical_research_db.py','database_catalog.py','database_financial.py','database_selection.py','database_audit.py')])
    dump('HASHES.json',{str(p.relative_to(ROOT)):digest(p) for p in paths_to_hash});c.close()
    print('PASS',checked,'complete effects;',unknown,'UNKNOWN;',facts_checked,'financial parity checks')

if __name__=='__main__':run()
