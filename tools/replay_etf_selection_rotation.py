"""Bounded ETF selection by holding-mechanism factorial, using past-only inputs."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
from statistics import correlation, mean

from tools.evaluate_watchlist_timing import Bar, LOCAL, ROOT, load_prices
from tools.replay_gim_timing import ARCHIVE
from tools.replay_gim_satellite import BREADTH
from tools.replay_portfolio_prototype import replay, replay_inputs, serialize, stats, SCENARIOS
from tools.replay_pit_return_discovery import COMMON_COSTS
from tools.replay_c2_portfolio_optimization import audit, paired_bridge
from tools.replay_portfolio_discovery import window
from tools.replay_dynamic_pool_cash import CashObserver, cash_metrics, frozen_risk_sources, same_amounts
from tools.validate_us_core import account_metrics, source_accounts, target_policy, restore

TASK='us-c2-etf-core-selection-rotation-20261112'
ETFS=('SPY','QQQ','SMH',*BREADTH,'XLRE','XLC','IWM','EFA','EEM','BIL','IEF','TLT','GLD')
BENCHMARKS=('SPY','QQQ','SMH')
DESIGNS=tuple(f'{s}_{h}' for s in ('L','C','P') for h in ('Q','B','T'))
CONTROLS=('equal_annual','equal_G','walkforward')
ZERO,ONE=D(0),D(1)
LISTED={'XLRE':date(2015,10,8),'XLC':date(2018,6,19)}
EXTRA={'L_month':('L','Q','month',D('.05')),'L_halfyear':('L','Q','halfyear',D('.05')),
       'L_B03':('L','B','month',D('.03')),'L_B07':('L','B','month',D('.07'))}


def admitted(day,listing,consecutive,price,turnover):
    return day>=listing and consecutive>=252 and price>=5 and turnover>=10_000_000


def assert_quote_coverage(row,previous,observed):
    touched={s for s,q in previous.items() if q}|{s for s,q in row['positions'].items() if q}
    touched.update(f['symbol'] for f in row['executions'] if f['shares'])
    if any(not observed.get(s,True) for s in touched):
        raise ValueError('missing observed quote for a prior/current holding or executed trade')


def ordered(scores):
    return sorted(scores,key=lambda s:(-scores[s],s))


def buffer_select(previous,scores,hurdle,buffer=4):
    ranked=ordered(scores)
    selected=[s for s in previous if s in scores]
    for s in ranked:
        if s in selected:continue
        if len(selected)<2:
            selected.append(s);continue
        worst=min(selected,key=lambda t:(scores[t],t))
        if ranked.index(worst)>=buffer and scores[s]-scores[worst]>=hurdle:
            selected[selected.index(worst)]=s
    return tuple(selected)


def calendar(sessions,kind):
    result=set();last=None
    for day in sessions:
        if day.year<2017:continue
        key={'month':(day.year,day.month),'quarter':(day.year,(day.month-1)//3),
             'halfyear':(day.year,(day.month-1)//6),'year':day.year,'week':day.isocalendar()[:2]}[kind]
        if key!=last:result.add(day)
        last=key
    return result


def make_policy(selector,holding,reviews,hurdle):
    selected=()
    previous_top=set()
    bad_counts=Counter()
    def policy(day,info,previous,positions,refresh):
        nonlocal selected,previous_top
        scores=info['scores'][selector]
        before=selected
        selected=tuple(s for s in selected if s in info['tradable'])
        for s in info['tradable']:
            bad_counts[s]=bad_counts[s]+1 if s in info['bad_trend'] else 0
        if holding=='T':
            selected=tuple(s for s in selected if bad_counts[s]<5)
        if day in reviews:
            if holding=='Q':
                selected=tuple(ordered(scores)[:2])
            elif holding=='B':
                selected=buffer_select(selected,scores,hurdle)
            else:
                top=set(ordered(scores)[:2]);confirmed=top&previous_top
                observed_scores=info.get('all_scores',info['scores'])[selector]
                eligible={s:observed_scores[s] for s in selected}
                eligible.update({s:scores[s] for s in confirmed})
                # Trend-confirmation can replace any incumbent with a sufficiently superior confirmed name.
                selected=buffer_select(selected,eligible,hurdle,buffer=0)
                previous_top=top
        weights=dict.fromkeys(selected,info['cap']/2)
        exits=tuple(s for s in before if s not in selected)
        enters=tuple(s for s in selected if s not in before)
        return selected,{},weights,{'selector':selector,'holding':holding,'ranking':tuple(ordered(scores)),
            'qualified':tuple(sorted(info['tradable'])),'selected':selected,'review':day in reviews,
            'exits':exits,'enters':enters,'score':{s:scores[s] for s in selected if s in scores},
            'confirmed_top':tuple(sorted(previous_top)),'hurdle':hurdle,'intended_cap':info['cap']}
    return policy


def equal_policy(reviews,use_g):
    selected=()
    def policy(day,info,previous,positions,refresh):
        nonlocal selected
        if day in reviews:selected=tuple(sorted(info['tradable']))
        else:selected=tuple(s for s in selected if s in info['tradable'])
        cap=info['cap'] if use_g else ONE
        weights=dict.fromkeys(selected,cap/len(selected)) if selected else {}
        return selected,{},weights,{'selected':selected,'qualified':tuple(sorted(info['tradable'])),
            'review':day in reviews,'intended_cap':cap,'control':'equal_G' if use_g else 'equal_annual'}
    return policy


def prepare():
    *original,frozen=replay_inputs()
    sessions,_,bank,pool,quarters,_,_,_,end=original
    prices=load_prices(ARCHIVE,dict.fromkeys(ETFS,'20160104'))
    keys=[d.strftime('%Y%m%d') for d in sessions]
    panel={};coverage={}
    valid={}
    for s in ETFS:
        valid[s]=[k in prices[s] for k in keys]
        last=ONE;bars=[]
        for k in keys:
            if k in prices[s]:b=prices[s][k];last=b.close
            else:b=Bar(last,last,ZERO)
            bars.append(b)
        panel[s]=bars
        coverage[s]={'observations':sum(valid[s]),'first':min(prices[s]),'last':max(prices[s]),
            'missing_sessions':[sessions[i] for i,v in enumerate(valid[s]) if not v],
            'listing':LISTED.get(s,date(2016,1,4)),
            'placeholder':'pre-admission alignment only; no quote/fill claim; held missing date is rejected'}
    context={};counts=Counter()
    for i,day in enumerate(sessions):
        if day.year<2017:
            for s in ETFS:counts[s]=counts[s]+1 if valid[s][i] else 0
            continue
        tradable=set();scores={s:{} for s in ('L','C','P')};all_scores={s:{} for s in ('L','C','P')};bad=set()
        marks={s:panel[s][i-1].close for s in ETFS}
        for s in ETFS:
            bars=panel[s];past=bars[i-20:i]
            liquidity=sum((b.close*b.volume for b in past),ZERO)/20
            if admitted(day,LISTED.get(s,date(2016,1,4)),counts[s],marks[s],liquidity):
                tradable.add(s)
                below=marks[s]<=sum((b.close for b in bars[i-200:i]),ZERO)/200
                if below:bad.add(s)
                level=marks[s]/bars[i-127].close-ONE
                r63=marks[s]/bars[i-64].close-ONE;r21=marks[s]/bars[i-22].close-ONE
                persistence=D(sum(bars[k].close>bars[k-21].close for k in range(i-63,i)))/63
                all_scores['L'][s]=level
                all_scores['C'][s]=(level+r63)/2+(r21-r63/3)/4
                all_scores['P'][s]=level*persistence
                if level>ZERO and not below:
                    for name in scores:scores[name][s]=all_scores[name][s]
        spy=panel['SPY'];cap=ONE if marks['SPY']>sum((b.close for b in spy[i-200:i]),ZERO)/200 else D('.5')
        context[day]={'i':i,'marks':marks,'rank':{},'scores':scores,'all_scores':all_scores,'tradable':tradable,'bad_trend':bad,
            'cap':cap,'adv':{s:sum((b.volume for b in panel[s][i-20:i]),ZERO)/20 for s in ETFS},
            'drawdowns':{},'rejected':{},'filings':{},'issuer_block':{},'raw_observed':{s:valid[s][i] for s in ETFS}}
        for s in ETFS:counts[s]=counts[s]+1 if valid[s][i] else 0
    args=(sessions,panel,bank,pool,quarters,ETFS,context,{},end)
    return args,frozen,coverage


def historical_choice(accounts,day):
    values={}
    last=None
    for name,rows in accounts.items():
        past=[r for r in rows if day.year-2<=r['day'].year<day.year and r['day']<day]
        if not past:continue
        v=window(past,past[0]['prior_nav'],2);values[name]=(v['cagr'],v['mdd'])
        last=max(last or past[-1]['day'],past[-1]['day'])
    good={n:v for n,v in values.items() if v[1]>=D('-.25')}
    selected=max(good,key=lambda n:(good[n][0],n)) if good else max(values,key=lambda n:(values[n][1],values[n][0],n))
    return selected,{'day':day,'last_observation':last,'window_years':(day.year-2,day.year-1),
        'selected':selected,'qualified_count':len(good),'scores':values}


def meta_policy(accounts,sessions,panel):
    dates=list(accounts['L_Q'][i]['day'] for i in range(len(accounts['L_Q'])))
    index={d:i for i,d in enumerate(dates)}
    selected='L_Q';year=None;weights={};decisions=[]
    def policy(day,info,previous,positions,monthly):
        nonlocal selected,year,weights
        switched=False
        if year!=day.year:
            if day.year>=2019:
                selected,proof=historical_choice(accounts,day);decisions.append(proof)
            year=day.year;switched=True
        j=index[day];source=accounts[selected];prior=source[j-1] if j else None
        changed=bool(prior and (j==1 or prior['positions']!=source[j-2]['positions']))
        if switched or monthly or changed:
            weights={s:q*panel[s][info['i']-1].close/prior['nav'] for s,q in prior['positions'].items() if q} if prior else {}
        return tuple(weights),{},weights,{'meta_design':selected,'source_asof':prior['day'] if prior else None,
            'intended_cap':sum(weights.values(),ZERO)}
    return policy,decisions


def forward_pair(new,old,i,horizon,cost):
    if i+horizon>=len(new):return None
    nr,or_=new[i+horizon]/new[i]-ONE,old[i+horizon]/old[i]-ONE
    value=nr-or_
    return {'new_return':nr,'old_return':or_,'relative_return':value,'net_relative_return':value-cost}


def rotations(rows,sessions,panel,roundtrip):
    index={d:i for i,d in enumerate(sessions)}
    events=[]
    closes={s:[b.close for b in bars] for s,bars in panel.items()}
    for j,row in enumerate(rows):
        trace=row.get('policy_trace',{})
        exits,enters=trace.get('exits',()),trace.get('enters',())
        for old,new in zip(exits,enters):
            i=index[row['day']]
            first=None
            for k in range(j,len(rows)):
                if new not in rows[k]['policy_trace']['selected']:break
                if any(f['symbol']==new and f['shares']>0 for f in rows[k]['executions']):
                    first=k;break
            actual_i=index[rows[first]['day']] if first is not None else None
            events.append({'signal_day':row['day'],'asof':row['asof'],'old':old,'new':new,
                'g_cap':row['g_cap'],'old_held_before':bool(j and rows[j-1]['positions'].get(old,0)),
                'first_buy_day':rows[first]['day'] if first is not None else None,
                'first_buy_lag_sessions':first-j if first is not None else None,
                'new_buy_executed':any(f['symbol']==new and f['shares']>0 for f in row['executions']),
                'old_sell_executed':any(f['symbol']==old and f['shares']<0 for f in row['executions']),
                'signal_close_windows':{h:forward_pair(closes[new],closes[old],i,h,roundtrip) for h in (5,10,20,60)},
                'windows':{h:forward_pair(closes[new],closes[old],actual_i,h,roundtrip) if actual_i is not None else None for h in (5,10,20,60)}})
    summary={}
    for h in (5,10,20,60):
        observed=[e['windows'][h] for e in events if e['windows'][h] is not None]
        summary[h]={'events':len(observed),'incomplete_end_windows':len(events)-len(observed),
            'mean_gross_relative':mean(v['relative_return'] for v in observed) if observed else None,
            'mean_net_relative':mean(v['net_relative_return'] for v in observed) if observed else None,
            'net_win_fraction':D(sum(v['net_relative_return']>ZERO for v in observed))/len(observed) if observed else None,
            'relative_underperformance_fraction':D(sum(v['relative_return']<ZERO for v in observed))/len(observed) if observed else None,
            'missed_rebound_fraction':D(sum(v['relative_return']<ZERO and v['old_return']>ZERO for v in observed))/len(observed) if observed else None}
    regime={}
    for cap in (ONE,D('.5')):
        subset=[e for e in events if e['g_cap']==cap]
        regime[str(cap)]={h:{'events':sum(e['windows'][h] is not None for e in subset),
            'mean_net_relative':mean(e['windows'][h]['net_relative_return'] for e in subset if e['windows'][h] is not None) if any(e['windows'][h] is not None for e in subset) else None}
            for h in (5,10,20,60)}
    return {'replacement_events':len(events),'never_bought_during_selection':sum(e['first_buy_day'] is None for e in events),
        'forward':summary,'by_signal_G_regime':regime,'events':events,
        'interpretation':'overlapping dependent ex-post diagnostic from first actual buy-day close; modeled transition friction; no portfolio return or expected-return claim'}


def extra_metrics(rows,panel,sessions):
    index={d:i for i,d in enumerate(sessions)}
    caught=Counter();total=Counter();overlap=0
    for row in rows:
        i=index[row['day']]
        for s in ETFS:
            if not panel[s][i].volume or not panel[s][i-1].volume:continue
            r=panel[s][i].close/panel[s][i-1].close-ONE
            if r>=D('.02'):
                total[s]+=1;caught[s]+=int(row['positions'].get(s,0)>0)
        held={s for s,q in row['positions'].items() if q}
        overlap+=len(held&{'SPY','QQQ','SMH','XLK'})>=2
    net=[float(r['nav']/r['prior_nav']-ONE) for r in rows]
    codown={};corr={}
    for s in BENCHMARKS:
        b=[float(panel[s][index[r['day']]].close/panel[s][index[r['day']]-1].close-ONE) for r in rows]
        stressful=[i for i,v in enumerate(b) if v<=-.02]
        codown[s]={'days':len(stressful),'negative_fraction':D(sum(net[i]<0 for i in stressful))/len(stressful) if stressful else None}
        corr[s]=D(str(correlation(net,b))) if len(set(net))>1 else None
    return {'deduplicated_symbol_days':len({(r['day'],f['symbol']) for r in rows for f in r['executions']}),
        'technology_broad_overlap_sessions':overlap,'historical_weighted_lookthrough':'UNKNOWN',
        'full_period_correlation_diagnostic':corr,'benchmark_stress_co_decline':codown,
        'up_2pct_close_sessions_held':{s:{'available':total[s],'held_at_close':caught[s]} for s in ETFS}}


def qualify(metrics):
    result={}
    for cost,accounts in metrics.items():
        result[cost]={}
        for name in (*DESIGNS,'walkforward'):
            a,b=accounts[name+'_raw'],accounts[name+'_12v']
            time={p:all(b['periods'][p]['cagr']>accounts[s+'_12v']['periods'][p]['cagr'] for s in BENCHMARKS) for p in ('2019-2021','2022-2025')}
            result[cost][name]={'raw_pass':a['mdd']>=D('-.25') and all(a['cagr']>accounts[s+'_raw']['cagr'] for s in BENCHMARKS),
                'raw_best_etf_gap':a['cagr']-max(accounts[s+'_raw']['cagr'] for s in BENCHMARKS),
                'risk_full_beats_all':all(b['cagr']>accounts[s+'_12v']['cagr'] for s in BENCHMARKS),
                'risk_periods_beats_all':time,'risk_pass':b['mdd']>=D('-.25') and all(time.values()) and all(b['cagr']>accounts[s+'_12v']['cagr'] for s in BENCHMARKS)}
    return result


def run(output):
    args,frozen,coverage=prepare();sessions,panel,_,_,_,_,context,_,_=args
    old,source=source_accounts();risk_source,risk_receipt=frozen_risk_sources()
    output.mkdir(parents=True,exist_ok=True)
    metrics,fingerprints,events,bridges,risk_decisions,meta_decisions={},{},{},{},{},{}
    training={}
    digest=hashlib.sha256();index={d:i for i,d in enumerate(sessions)}
    with (output/'LEDGERS.jsonl').open('wb') as ledger,(output/'USD_NAV_EXPORT.csv').open('w',encoding='utf-8',newline='') as nav:
        writer=csv.writer(nav);writer.writerow(('scenario','account','day','currency','nav','net_return','commission','section31','slippage'))
        for cost in COMMON_COSTS:
            scenario=SCENARIOS[cost];commission,slip,_=scenario
            hurdle=max(D('.05'),D(4)*D(2*(commission+slip))/10000)
            roundtrip=D(2*(commission+slip))/10000
            metrics[cost],fingerprints[cost],events[cost],bridges[cost],risk_decisions[cost]={},{},{},{},{}
            shadows={}
            def save(name,rows):
                previous={}
                for r in rows:
                    assert_quote_coverage(r,previous,context[r['day']]['raw_observed']);previous=r['positions']
                metrics[cost][name]={**account_metrics(rows),'cash_attribution':cash_metrics(rows),**extra_metrics(rows,panel,sessions)}
                data=serialize({'scenario':cost,'name':name,'daily':rows});ledger.write(data);digest.update(data)
                fingerprints[cost][name]=hashlib.sha256(data).hexdigest()
                for r in rows:
                    fees=[sum((f[k] for f in r['executions'] if f['shares']),ZERO) for k in ('commission','section31','slippage')]
                    writer.writerow((cost,name,r['day'],'USD',r['nav'],r['nav']/r['prior_nav']-ONE,*fees))
            for name in ('ON',*BENCHMARKS):
                # ON source stock panel is not used for new selection or marking.
                if name=='ON':
                    for suffix,rows in (('raw',old[cost][name]),('12v',risk_source[cost][name+'_12v'])):
                        metrics[cost][name+'_'+suffix]={**account_metrics(rows),'cash_attribution':cash_metrics(rows)}
                        data=serialize({'scenario':cost,'name':name+'_'+suffix,'daily':rows});ledger.write(data);digest.update(data)
                        fingerprints[cost][name+'_'+suffix]=hashlib.sha256(data).hexdigest()
                        for r in rows:
                            fees=[sum((f[k] for f in r['executions'] if f['shares']),ZERO) for k in ('commission','section31','slippage')]
                            writer.writerow((cost,name+'_'+suffix,r['day'],'USD',r['nav'],r['nav']/r['prior_nav']-ONE,*fees))
                else:
                    save(name+'_raw',old[cost][name]);save(name+'_12v',risk_source[cost][name+'_12v'])
            for name in DESIGNS:
                selector,holding=name.split('_');reviews=calendar(sessions,{'Q':'quarter','B':'month','T':'week'}[holding])
                policy=make_policy(selector,holding,reviews,hurdle)
                rows=replay('prototype',scenario,*args,policy=policy,rebalance_calendar=reviews,allocation=CashObserver())
                shadows[name]=rows;save(name+'_raw',rows)
                p,decisions=target_policy(rows,sessions,panel,D('.12'))
                risk=replay('prototype',scenario,*args,policy=p,allocation=CashObserver(risk_control=True))
                save(name+'_12v',risk);risk_decisions[cost][name]=decisions
                events[cost][name]=rotations(rows,sessions,panel,roundtrip)
                print(cost,name,round(metrics[cost][name+'_raw']['cagr']*100,3),round(metrics[cost][name+'_raw']['mdd']*100,3),flush=True)
            for name in ('equal_annual','equal_G'):
                reviews=calendar(sessions,'year')
                rows=replay('prototype',scenario,*args,policy=equal_policy(reviews,name=='equal_G'),rebalance_calendar=reviews,allocation=CashObserver())
                shadows[name]=rows;save(name+'_raw',rows)
                p,decisions=target_policy(rows,sessions,panel,D('.12'))
                save(name+'_12v',replay('prototype',scenario,*args,policy=p,allocation=CashObserver(risk_control=True)))
                risk_decisions[cost][name]=decisions
            p,meta=meta_policy({n:shadows[n] for n in DESIGNS},sessions,panel)
            rows=replay('prototype',scenario,*args,policy=p,allocation=CashObserver(risk_control=True))
            save('walkforward_raw',rows);meta_decisions[cost]=meta
            p,decisions=target_policy(rows,sessions,panel,D('.12'))
            save('walkforward_12v',replay('prototype',scenario,*args,policy=p,allocation=CashObserver(risk_control=True)));risk_decisions[cost]['walkforward']=decisions
            for name in DESIGNS:
                bridges[cost][name+'_vs_equal_G']=paired_bridge(shadows[name],shadows['equal_G'],panel,index)
                s,h=name.split('_')
                if h!='Q':bridges[cost][name+'_vs_'+s+'_Q']=paired_bridge(shadows[name],shadows[s+'_Q'],panel,index)
            if cost=='25c_10s':
                training={n:stats([r for r in shadows[n] if r['day'].year<=2021],5) for n in DESIGNS}
            if cost in ('25c_10s','50c_10s'):
                for name,(s,h,freq,gap) in EXTRA.items():
                    reviews=calendar(sessions,freq);policy=make_policy(s,h,reviews,max(gap,4*roundtrip))
                    rows=replay('prototype',scenario,*args,policy=policy,rebalance_calendar=reviews,allocation=CashObserver())
                    save(name+'_raw',rows);p,decisions=target_policy(rows,sessions,panel,D('.12'))
                    save(name+'_12v',replay('prototype',scenario,*args,policy=p,allocation=CashObserver(risk_control=True)));risk_decisions[cost][name]=decisions
    qualification=qualify(metrics)
    readiness={n:{'raw':all(qualification[c][n]['raw_pass'] for c in ('25c_10s','50c_10s')),
                  'core':all(qualification[c][n]['risk_pass'] for c in ('25c_10s','50c_10s'))} for n in (*DESIGNS,'walkforward')}
    effect={}
    base=metrics['25c_10s']
    for s in ('L','C','P'):
        effect[s]={h:{'cagr':base[s+'_'+h+'_raw']['cagr'],
            'selector_delta_vs_L_same_hold':base[s+'_'+h+'_raw']['cagr']-base['L_'+h+'_raw']['cagr'],
            'holding_delta_vs_Q_same_selector':base[s+'_'+h+'_raw']['cagr']-base[s+'_Q_raw']['cagr'],
            'interaction_delta':base[s+'_'+h+'_raw']['cagr']-base[s+'_Q_raw']['cagr']-base['L_'+h+'_raw']['cagr']+base['L_Q_raw']['cagr']} for h in ('Q','B','T')}
    # Materiality chooses only the preregistered2017-21 comparison, never2022-25.
    best=max(training,key=lambda n:(training[n]['cagr'],n))
    # Cash figures are from primary cost, independent of the loop's final cost account.
    cash=base[best+'_raw']['cash_attribution']
    vacancy=cash['amount_days']['preopen']['no_opportunity']/cash['denominators']['end']
    materiality={'training_best_design':best,'selection_cost_scenario':'25c_10s',
        'evaluated_cash_cost_scenario':'25c_10s','vacancy_amount_days_over_nav_amount_days':vacancy,
        'trigger':vacancy>D('.05'),'threshold':D('.05'),'defense_excluded':True}
    payload=serialize({'accounts':metrics,'qualification':qualification,'readiness':readiness,'effects':effect,
        'paired_log_bridges':bridges,'cash_materiality':materiality})
    (output/'METRICS.json').write_bytes(payload)
    (output/'ROTATIONS.json').write_bytes(serialize(events));(output/'RISK_DECISIONS.json').write_bytes(serialize(risk_decisions));(output/'META_DECISIONS.json').write_bytes(serialize(meta_decisions))
    (output/'RECEIPT.json').write_bytes(serialize({'frozen':frozen,'universe':coverage,'names':ETFS,
        'source_accounts':source,'prior_risk_source':risk_receipt,'account_sha256':fingerprints,
        'ledgers_sha256':digest.hexdigest(),'metrics_sha256':hashlib.sha256(payload).hexdigest(),
        'arms_by_cost':{c:tuple(v) for c,v in metrics.items()},
        'local_exports_sha256':{n:hashlib.sha256((output/n).read_bytes()).hexdigest() for n in ('USD_NAV_EXPORT.csv','ROTATIONS.json','RISK_DECISIONS.json','META_DECISIONS.json')}}))


def audit_all(output):
    receipt=json.loads((output/'RECEIPT.json').read_bytes())
    # Shared auditor expects a rectangle. Audit main rectangle and extra cases separately
    # in a streaming independent pass below instead of dropping the sensitivity accounts.
    metrics=json.loads((output/'METRICS.json').read_bytes())['accounts']
    if hashlib.sha256((output/'METRICS.json').read_bytes()).hexdigest()!=receipt['metrics_sha256']:raise ValueError('metrics identity')
    for n,h in receipt['local_exports_sha256'].items():
        if hashlib.sha256((output/n).read_bytes()).hexdigest()!=h:raise ValueError('export identity '+n)
    args,_,_=prepare();sessions,panel,_,_,_,_,context,_,_=args
    seen=set();digest=hashlib.sha256();max_tickets=0;candidate_days=0
    for line in (output/'LEDGERS.jsonl').open('rb'):
        digest.update(line);account=json.loads(line);cost,name=account['scenario'],account['name'];key=(cost,name)
        if key in seen or hashlib.sha256(line).hexdigest()!=receipt['account_sha256'][cost][name]:raise ValueError('account identity')
        seen.add(key);rows=restore(account['daily'])
        if len(rows)!=2262:raise ValueError('calendar coverage')
        previous=None;nav=D(100000);fees=dict.fromkeys(('commission','section31','slippage'),ZERO)
        base=name.rsplit('_',1)[0];raw=name.endswith('_raw')
        policy=None
        if raw and base in DESIGNS:
            s,h=base.split('_');reviews=calendar(sessions,{'Q':'quarter','B':'month','T':'week'}[h])
            c,sl,_=SCENARIOS[cost];policy=make_policy(s,h,reviews,max(D('.05'),D(8*(c+sl))/10000))
        selected=();positions={}
        for r in rows:
            if r['prior_nav']!=nav or r['previous_day']!=previous or r['asof']>=r['day'] or r['buying_power']<ZERO:
                raise ValueError('continuity or causal clock')
            if abs(r['nav']-nav-sum(r['pnl'].values(),ZERO))>D('1e-17'):raise ValueError('NAV PNL')
            if len(r['tickets'])>15 or len(r['tickets'])!=len(r['executions']) or sum(t['reserve'] for t in r['tickets'])>r['opening_buying_power']:
                raise ValueError('frozen batch or buying power')
            max_tickets=max(max_tickets,len(r['tickets']))
            if policy:
                selected,_,weights,trace=policy(r['day'],context[r['day']],selected,positions,r['day'] in reviews)
                if serialize(weights)!=serialize(r['targets']) or serialize(trace)!=serialize(r['policy_trace']):raise ValueError('causal selection/holding reconstruction')
                if any(s not in context[r['day']]['tradable'] for s in selected):raise ValueError('prelisting/missing/liquidity admission')
                candidate_days+=1
            for t,f in zip(r['tickets'],r['executions'],strict=True):
                q=f['shares'];s=f['symbol']
                if t['id']!=f['id'] or t['shares']!=q+f['remainder'] or q*t['shares']<0 or abs(q)>min(abs(t['shares']),r['planned_capacity'][s]):raise ValueError('ticket integrity')
                if q and ((q>0 and (f['price']>t['limit'] or q*f['price']+f['fee']>t['reserve'])) or (q<0 and f['price']<t['limit'])):raise ValueError('price/fee reserve')
                if q:
                    for k in fees:fees[k]+=f[k]
            if 'allocation' in r and 'preopen' in r['allocation']:
                if any(abs(sum(r['allocation'][c].values(),ZERO)-r['opening_buying_power'])>D('1e-16') for c in ('preopen','at_submission')):raise ValueError('cash clock partition')
            if base!='ON':
                assert_quote_coverage(r,positions,context[r['day']]['raw_observed'])
                invested=sum((q*panel[s][context[r['day']]['i']].close for s,q in r['positions'].items()),ZERO)
                if abs(r['nav']-r['cash']-sum((v for d,v in r['pending']),ZERO)-invested)>D('1e-16'):raise ValueError('cash/pending/holdings NAV')
                after=positions.copy()
                for f in r['executions']:
                    if f['shares']:after[f['symbol']]=after.get(f['symbol'],0)+f['shares']
                if {s:q for s,q in after.items() if q}!={s:q for s,q in r['positions'].items() if q}:raise ValueError('position continuity')
            previous,nav,positions=r['day'],r['nav'],r['positions']
        if nav!=D(metrics[cost][name]['end_nav']) or any(v!=D(metrics[cost][name][k]) for k,v in fees.items()):raise ValueError('terminal/fee identity')
    if seen!={(c,n) for c,arms in receipt['arms_by_cost'].items() for n in arms} or digest.hexdigest()!=receipt['ledgers_sha256']:raise ValueError('coverage identity')
    risks=json.loads((output/'RISK_DECISIONS.json').read_bytes());risk_count=0
    for accounts in risks.values():
        for rows in accounts.values():
            for r in rows:
                if r['asof']>=r['day'] or not ZERO<D(r['scale'])<=ONE:raise ValueError('risk clock/leverage')
                risk_count+=1
    meta=json.loads((output/'META_DECISIONS.json').read_bytes())
    if any(r['last_observation']>=r['day'] for rows in meta.values() for r in rows):raise ValueError('meta choice future')
    result={'status':'PASS','accounts':len(seen),'account_days':len(seen)*2262,'max_tickets':max_tickets,
        'reconstructed_candidate_days':candidate_days,'causal_risk_decisions':risk_count,
        'causal_meta_decisions':sum(map(len,meta.values())),'source_and_export_hashes':'PASS','universe_and_cash_clocks':'PASS'}
    (output/'AUDIT.json').write_bytes(serialize(result));print(json.dumps(result,sort_keys=True))


def complete_diagnostics(output):
    """Derive review-complete diagnostics only; never alter strategy accounts or metrics."""
    args,_,_=prepare();sessions,panel,*_=args
    index={d:i for i,d in enumerate(sessions)}
    receipt=json.loads((output/'RECEIPT.json').read_bytes())
    events={c:{} for c in COMMON_COSTS};breakeven={c:{} for c in COMMON_COSTS}
    for cost in COMMON_COSTS:
        book={}
        for line in (output/'LEDGERS.jsonl').open('rb'):
            record=json.loads(line)
            if record['scenario']==cost and record['name'].endswith('_raw'):
                name=record['name'][:-4]
                if name in DESIGNS or name=='equal_G':book[name]=restore(record['daily'])
        commission,slip,_=SCENARIOS[cost];roundtrip=D(2*(commission+slip))/10000
        for name in DESIGNS:
            events[cost][name]=rotations(book[name],sessions,panel,roundtrip)
            selector,holding=name.split('_')
            controls=['equal_G']+([selector+'_Q'] if holding!='Q' else [])+(['L_'+holding] if selector!='L' else [])
            for control in controls:
                left,right=book[name],book[control]
                bridge=paired_bridge(left,right,panel,index)
                notionals=[sum((abs(f['shares'])*f['price']/r['prior_nav'] for r in rows for f in r['executions'] if f['shares']),ZERO) for rows in (left,right)]
                incremental=notionals[0]-notionals[1]
                friction=sum((bridge['contribution'][k] for k in ('commission','section31','slippage')),ZERO)
                gross=bridge['terminal_log_gap']-friction
                breakeven[cost][name+'_vs_'+control]={**bridge,'left_normalized_notional':notionals[0],
                    'right_normalized_notional':notionals[1],'incremental_normalized_notional':incremental,
                    'before_direct_friction_log_gap':gross,
                    'local_all_in_breakeven_bps':10000*gross/incremental if incremental>ZERO else None,
                    'interpretation':'locally linear direct-friction diagnostic; not an exact independently replayed tariff; negative means no nonnegative tariff rescues this paired pre-friction gap'}
    for name,value in (('ROTATIONS.json',events),('FRICTION_BREAKEVEN.json',breakeven)):
        data=serialize(value);(output/name).write_bytes(data);receipt['local_exports_sha256'][name]=hashlib.sha256(data).hexdigest()
    receipt['diagnostic_basis']='Actual first-fill-close event windows, regime and true missed rebound; normalized-notional friction approximation'
    (output/'RECEIPT.json').write_bytes(serialize(receipt))
    print('PASS diagnostics rebuilt from saved accounts; no ledger or metric changes')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,default=LOCAL/TASK);p.add_argument('--audit',action='store_true');p.add_argument('--diagnostics',action='store_true')
    opts=p.parse_args()
    if opts.diagnostics:complete_diagnostics(opts.output)
    elif opts.audit:audit_all(opts.output)
    else:run(opts.output)
