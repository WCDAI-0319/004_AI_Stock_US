"""Preregistered historical stock/ETF universe and bank-funded cash experiment."""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
from statistics import correlation, mean
from math import sqrt

from tools.evaluate_watchlist_timing import LOCAL, ROOT, load_prices
from tools.replay_gim_timing import ARCHIVE
from tools.replay_gim_satellite import BREADTH
from tools.replay_pit_return_discovery import input_data, observed, COMMON_COSTS
from tools.replay_portfolio_discovery import fixed_calendar
from tools.replay_portfolio_prototype import replay, serialize, SCENARIOS, I_FIRST, I_END
from tools.replay_c2_portfolio_optimization import audit, paired_bridge
from tools.validate_us_core import account_metrics, source_accounts, target_policy, restore

TASK='us-c2-dynamic-etf-stock-pool-idle-cash-20261112'
PRIOR='us-core-etf-relative-return-risk-validation-20261112'
ETFS=('SPY','QQQ','SMH',*BREADTH)
BENCHMARKS=('SPY','QQQ','SMH')
ZERO,ONE=D(0),D(1)
ARMS={f'{pool}_{kind}_{cash}':(pool=='dynamic',kind=='mixed',cash=='fill',False)
      for pool in ('fixed','dynamic') for kind in ('stock','mixed') for cash in ('reserve','fill')}
ARMS.update({f'core_{cash}':(True,True,cash=='fill',True) for cash in ('reserve','fill')})


def choose(scores,groups,correlations,quality,slots=3):
    """Past-only correlation screen; unknown correlation cannot prove diversification."""
    result=[]
    counts=Counter()
    for s in sorted(scores,key=lambda s:(-scores[s],-int(quality.get(s,False)),s)):
        if counts[groups[s]]>=2:
            continue
        if any(correlations.get(tuple(sorted((s,t))),ZERO)>D('.85') for t in result):
            continue
        result.append(s)
        counts[groups[s]]+=1
        if len(result)==slots:
            break
    return tuple(result)


class PastCorrelations:
    def __init__(self,returns,i):
        self.returns,self.i,self.cache=returns,i,{}

    def get(self,pair,default=None):
        if pair not in self.cache:
            a,b=pair
            try:
                value=D(str(correlation(self.returns[a][self.i-63:self.i],self.returns[b][self.i-63:self.i])))
            except (ValueError,ZeroDivisionError):
                value=default
            self.cache[pair]=value
        return self.cache[pair]


def cash_buckets(nav,available,cap,weight_sum,demand,reserved):
    """Mutually exclusive within each clock; never add across clocks."""
    remaining=available
    defense=min(remaining,max(ZERO,nav*(ONE-cap)));remaining-=defense
    empty=min(remaining,max(ZERO,nav*(cap-weight_sum)));remaining-=empty
    target=min(remaining,demand);remaining-=target
    if not ZERO<=reserved<=available:
        raise ValueError('submission reservation exceeds bank funds')
    return {'preopen':{'defense':defense,'no_opportunity':empty,'target_demand':target,'sizing_residual':remaining},
            'at_submission':{'reserved':reserved,'not_reserved':available-reserved}}


def same_amounts(left,right):
    return left.keys()==right.keys() and all(abs(left[k]-right[k])<=D('1e-16') for k in left)


def entry_delays(control,other):
    """Matched satellite selection entries, actual first fills before selection exits."""
    if [r['day'] for r in control]!=[r['day'] for r in other]:
        raise ValueError('entry comparison calendars differ')
    events=[]
    previous=set()
    held_excluded=0
    for i,row in enumerate(control):
        selected=set(row['policy_trace']['ranked_holdings'])
        for s in sorted(selected-previous):
            if i and (control[i-1]['positions'].get(s,0) or other[i-1]['positions'].get(s,0)):
                held_excluded+=1;continue
            first=[]
            for account in (control,other):
                found=None
                for j in range(i,len(account)):
                    r=account[j]
                    if s not in r['policy_trace']['ranked_holdings']:
                        break
                    if any(f['symbol']==s and f['shares']>0 for f in r['executions']):
                        found=j;break
                first.append(found)
            a,b=first
            events.append({'signal_day':row['day'],'symbol':s,
                'control_first_fill':control[a]['day'] if a is not None else None,
                'other_first_fill':other[b]['day'] if b is not None else None,
                'extra_fill_sessions':b-a if a is not None and b is not None else None})
        previous=selected
    lags=[e['extra_fill_sessions'] for e in events if e['extra_fill_sessions'] is not None]
    return {'entry_events':len(events),'already_held_excluded':held_excluded,'both_filled':len(lags),
        'mean_extra_fill_sessions':mean(lags) if lags else None,'max_extra_fill_sessions':max(lags) if lags else None,
        'other_later_events':sum(v>0 for v in lags),'other_earlier_events':sum(v<0 for v in lags),
        'control_filled_other_unfilled':sum(e['control_first_fill'] is not None and e['other_first_fill'] is None for e in events),
        'other_filled_control_unfilled':sum(e['other_first_fill'] is not None and e['control_first_fill'] is None for e in events),
        'events':events}


class CashObserver:
    def __init__(self,*,core=False,risk_control=False):
        self.core,self.risk_control=core,risk_control
        self.core_year=None
        self.core_shares={}

    def plan(self,day,info,positions,desired,weights,nav,buying_power,refresh):
        cap=info['cap']
        # Core keeps half in broad ETFs; G controls the satellite half.
        planned=desired.copy()
        if self.core:
            cap=info.get('allocation_cap',D('.5')+cap/2)
            if self.core_year!=day.year:
                self.core_shares={s:int(nav*D('.25')/info['marks'][s]) for s in ('SPY','QQQ')}
                self.core_year=day.year
            for s,q in self.core_shares.items():
                planned[s]=q+int(nav*max(ZERO,weights.get(s,ZERO)-D('.25'))/info['marks'][s])
        if self.risk_control:
            cap=sum(weights.values(),ZERO)
        demand=sum((max(0,q-positions.get(s,0))*info['marks'][s] for s,q in planned.items()),ZERO)
        self.pre=(nav,buying_power,max(cap,sum(weights.values(),ZERO)),sum(weights.values(),ZERO),demand)
        return planned

    def observe(self,day,tickets,fills,remaining):
        reserved=sum((t.reserve for t in tickets),ZERO)
        result=cash_buckets(*self.pre,reserved)
        spent=sum((f['shares']*f['price']+f['fee'] for f in fills if f['shares']>0),ZERO)
        result['submission_reserve_release']=reserved-spent
        result['post_batch_available']=remaining
        result['unfunded_demand_proxy']=max(ZERO,self.pre[-1]-self.pre[1])
        return result


def make_policy(wide,mixed,fill,core,small,groups,months):
    selected=()
    core_weights={}
    last_year=None
    def policy(day,info,previous,positions,monthly):
        nonlocal selected,core_weights,last_year
        eligible={s:v for s,v in info['scores'].items()
                  if (s in ETFS and mixed) or (s not in ETFS and (wide or s in small))}
        if core:
            eligible={s:v for s,v in eligible.items() if s not in ('SPY','QQQ')}
        if day in months:
            selected=choose(eligible,groups,info['correlations'],info['quality'])
        else:
            selected=tuple(s for s in selected if s in info['trends'])
        weights=dict.fromkeys(selected,info['cap']/3)
        if core:
            # Fixed broad core, no monthly resizing; satellite sizes use past volatility.
            if last_year!=day.year:
                core_weights={'SPY':D('.25'),'QQQ':D('.25')}
                last_year=day.year
            vol=max((info['volatility'][s] for s in selected),default=D('.24'))
            sat=min(D('.5'),D('.12')/max(vol,D('.01')))*info['cap']
            weights=dict.fromkeys(selected,sat/3)
            cap=D('.5')+sat
        else:
            cap=info['cap']
        info['allocation_cap']=cap
        added=()
        if fill:
            broad=[s for s in ('SPY','QQQ') if s in info['scores'] and s not in info['issuer_block']] if mixed else [
                s for s in selected if s in info['scores'] and s not in info['issuer_block']]
            room=(cap-D('.5') if core else cap)-sum(weights.values(),ZERO)
            if broad and room>ZERO:
                recipients=(max(broad,key=lambda s:(info['scores'][s],s)),) if mixed else tuple(broad)
                for s in recipients:weights[s]=weights.get(s,ZERO)+room/len(recipients)
                added=recipients
        if core:
            for s,w in core_weights.items():
                weights[s]=weights.get(s,ZERO)+w
        if sum(weights.values(),ZERO)>cap+D('1e-24'):
            raise ValueError('cash fill violated preregistered exposure cap')
        return tuple(weights),info['issuer_block'],weights,{
            'eligible':tuple(sorted(eligible)),'ranked_holdings':selected,'fill_symbols':added,
            'observed_quality':tuple(s for s in selected if info['quality'].get(s)),
            'quality_unknown_or_not_positive':tuple(s for s in selected if not info['quality'].get(s)),
            'intended_cap':cap,'core':core}
    return policy


def parking_policy(base):
    def policy(day,info,previous,positions,monthly):
        selected,blocked,weights,trace=base(day,info,previous,positions,monthly)
        room=max(ZERO,trace['intended_cap']-sum(weights.values(),ZERO))
        if info['parking_eligible'] and room>ZERO:
            weights['BIL']=room
        return tuple(weights),blocked,weights,{**trace,'parking_weight':weights.get('BIL',ZERO)}
    return policy


def prepare():
    original,args,frozen,small,activation,proof,old_context=input_data()
    sessions,panel,bank,pool,quarters,_,_,groups,end=args
    expected=[d.strftime('%Y%m%d') for d in sessions]
    for s,bars in load_prices(ARCHIVE,dict.fromkeys(ETFS,'20160104')).items():
        if set(bars)!=set(expected):
            raise ValueError(f'incomplete ETF proxy {s}')
        panel[s]=[bars[d] for d in expected]
    groups={**groups,**{s:s if s in BREADTH else 'XLK' if s=='SMH' else 'BROAD' for s in ETFS}}
    names=tuple(sorted(groups))
    returns={s:[0.0]+[float(b.close/a.close-ONE) for a,b in zip(panel[s],panel[s][1:])] for s in names}
    ma={s:sum((b.close for b in panel[s][:200]),ZERO) for s in names}
    adv={s:sum((b.volume for b in panel[s][180:200]),ZERO) for s in names}
    turnover={s:sum((b.close*b.volume for b in panel[s][180:200]),ZERO) for s in names}
    months=fixed_calendar(sessions,'month')
    context,coverage={},defaultdict(Counter)
    facts={}
    for i in range(200,len(sessions)):
        day=sessions[i]
        if day in quarters:
            facts=quarters[day]
        if day.year>=2017:
            marks={s:panel[s][i-1].close for s in names}
            scores,trends,volatility,quality={ },set(),{},{}
            for s in names:
                if s not in ETFS and day<activation[s]:
                    continue
                r=returns[s][i-63:i]
                average=sum(r)/63
                vol=D(str(sqrt(max(0,sum(v*v for v in r)/63-average*average)*252)))
                volatility[s]=vol
                liquid=marks[s]>=5 and turnover[s]>=200_000_000
                coverage[f'{day.year}/{"etf" if s in ETFS else "stock"}']['universe_days']+=1
                coverage[f'{day.year}/{"etf" if s in ETFS else "stock"}']['liquid_days']+=liquid
                if marks[s]>ma[s]/200:
                    trends.add(s)
                    momentum=marks[s]/panel[s][i-127].close-ONE
                    if liquid and momentum>ZERO:
                        scores[s]=momentum/max(vol,D('.01'))
                f=facts.get(s)
                quality[s]=bool(observed(f,day) and f['status']=='ELIGIBLE' and f['growth']>=ZERO and f['margin']>ZERO)
            context[day]={'i':i,'marks':marks,'rank':scores if day in months else {},'scores':scores,
                'eligible':set(scores),'volatility':volatility,'quality':quality,
                'correlations':PastCorrelations(returns,i),'trends':trends,'facts':facts,'drawdowns':{},
                'rejected':{},'adv':{s:adv[s]/20 for s in names},'filings':{},
                'cap':old_context[day]['cap'],'issuer_block':{'NVDA':'I_BLOCK'} if I_FIRST<=day<=I_END else {}}
        for s in names:
            bars=panel[s]
            ma[s]+=bars[i].close-bars[i-200].close
            adv[s]+=bars[i].volume-bars[i-20].volume
            turnover[s]+=bars[i].close*bars[i].volume-bars[i-20].close*bars[i-20].volume
    args=(sessions,panel,bank,pool,quarters,names,context,groups,end)
    return args,frozen,small,proof,dict(coverage),months


def cash_metrics(rows):
    clocks={'preopen':defaultdict(lambda:ZERO),'at_submission':defaultdict(lambda:ZERO),'end':defaultdict(lambda:ZERO)}
    denominators=defaultdict(lambda:ZERO)
    releases,unfunded=ZERO,ZERO
    delayed,wait,episodes=[],0,0
    observed_count=0
    for row in rows:
        a=row.get('allocation')
        if a and 'preopen' in a:
            observed_count+=1
            for clock in ('preopen','at_submission'):
                amounts=a[clock]
                if abs(sum(amounts.values(),ZERO)-row['opening_buying_power'])>D('1e-18'):
                    raise ValueError('cash partition mismatch')
                for k,v in amounts.items():clocks[clock][k]+=v
                denominators[clock]+=row['opening_buying_power']
            releases+=a['submission_reserve_release']
            unfunded+=a['unfunded_demand_proxy']
            if a['unfunded_demand_proxy']>ZERO:
                wait+=1
            elif wait:
                delayed.append(wait);wait=0;episodes+=1
        pending=[v for d,v in row['pending']]
        clocks['end']['bank_cash']+=row['cash']
        clocks['end']['unsettled_payables']+=sum((v for v in pending if v<ZERO),ZERO)
        clocks['end']['unsettled_receivables']+=sum((v for v in pending if v>ZERO),ZERO)
        economic=row['nav']*(ONE-row['exposure'])
        if abs(row['cash']+sum(pending,ZERO)-economic)>D('1e-16'):
            raise ValueError('economic cash partition mismatch')
        denominators['end']+=row['nav']
    return {'unit':'USD times trading session; preopen/submission denominator bank buying power, end denominator NAV',
        'amount_days':clocks,'denominators':denominators,
        'fractions':{c:{k:v/denominators[c] if denominators[c] else None for k,v in b.items()} for c,b in clocks.items()},
        'preopen_observed_sessions':observed_count,
        'released_reservation_amount_days':releases if observed_count else None,
        'unfunded_demand_proxy_amount_days':unfunded if observed_count else None,
        'funding_pressure_episodes_completed':episodes if observed_count else None,
        'funding_pressure_sessions_max':max(delayed+[wait]) if observed_count else None,
        'funding_pressure_sessions_mean_completed':mean(delayed) if delayed else None,
        'funding_pressure_open_at_end':wait if observed_count else None}


def diagnostics(rows,groups,panel,index):
    pnl=defaultdict(lambda:ZERO)
    expo=defaultdict(lambda:ZERO)
    co={s:[0,0,ZERO] for s in BENCHMARKS}
    candidate_counts=[]
    held=set()
    overlap=0
    for row in rows:
        for s,v in row['pnl'].items():pnl['etf' if s in (*ETFS,'BIL') else 'stock']+=v
        for s,q in row['positions'].items():
            if q:
                held.add(s)
                expo[groups[s]]+=q*panel[s][index[row['day']]].close/row['nav']
        active={s for s,q in row['positions'].items() if q}
        overlap+=bool(active&{'SMH','XLK','QQQ'} and active- set(ETFS))
        candidate_counts.append(len(row.get('policy_trace',{}).get('eligible',())))
        r=row['nav']/row['prior_nav']-ONE
        i=index[row['day']]
        for s in BENCHMARKS:
            b=panel[s][i].close/panel[s][i-1].close-ONE
            if b<=D('-.02'):
                co[s][0]+=1;co[s][1]+=int(r<ZERO);co[s][2]+=r
    return {'net_pnl_by_type':pnl,'mean_direct_group_exposure':{k:v/len(rows) for k,v in expo.items()},
        'held_symbols':sorted(held),'mean_daily_candidate_count':mean(candidate_counts),
        'overlap_warning_sessions':overlap,'historical_weighted_lookthrough':'UNKNOWN_INCOMPLETE_HISTORICAL_CONSTITUENT_WEIGHTS',
        'benchmark_down_2pct':{s:{'days':n,'negative_fraction':D(neg)/n if n else None,'mean_return':v/n if n else None} for s,(n,neg,v) in co.items()}}


def gates(accounts):
    result={}
    for cost,values in accounts.items():
        result[cost]={}
        for name in ARMS:
            a,b=values[name+'_raw'],values[name+'_12v']
            pieces={p:all(b['periods'][p]['cagr']>values[s+'_12v']['periods'][p]['cagr'] for s in BENCHMARKS) for p in ('2019-2021','2022-2025')}
            result[cost][name]={'raw_pass':a['mdd']>=D('-.25') and all(a['cagr']>values[s+'_raw']['cagr'] for s in BENCHMARKS),
                'raw_best_etf_cagr_gap':a['cagr']-max(values[s+'_raw']['cagr'] for s in BENCHMARKS),
                'risk_beats_all':all(b['cagr']>values[s+'_12v']['cagr'] for s in BENCHMARKS),
                'risk_mdd_pass':b['mdd']>=D('-.25'),'risk_period_pass':pieces,
                'risk_pass':b['mdd']>=D('-.25') and all(pieces.values()) and all(b['cagr']>values[s+'_12v']['cagr'] for s in BENCHMARKS)}
    return result


def frozen_risk_sources():
    public=json.loads((ROOT/'RESULTS'/PRIOR/'SOURCES.json').read_bytes())
    result={c:{} for c in COMMON_COSTS}
    h=hashlib.sha256()
    with (LOCAL/PRIOR/'LEDGERS.jsonl').open('rb') as stream:
        for line in stream:
            h.update(line);record=json.loads(line)
            c,n=record['scenario'],record['name']
            if n.endswith('_12v'):
                if hashlib.sha256(line).hexdigest()!=public['account_sha256'][c][n]:raise ValueError('risk baseline changed')
                result[c][n]=restore(record['daily'])
    if h.hexdigest()!=public['ledgers_sha256']:raise ValueError('risk source ledger changed')
    return result,{'ledgers_sha256':h.hexdigest(),'account_sha256':public['account_sha256']}


def run(output):
    args,frozen,small,proof,coverage,months=prepare()
    sessions,panel,_,_,_,_,context,groups,_=args
    index={d:i for i,d in enumerate(sessions)}
    old,receipts=source_accounts()
    prior_risk,prior_receipt=frozen_risk_sources()
    output.mkdir(parents=True,exist_ok=True)
    metrics,fingerprints,bridges,risk_decisions={},{},{},{}
    digest=hashlib.sha256()
    with (output/'LEDGERS.jsonl').open('wb') as ledger,(output/'USD_NAV_EXPORT.csv').open('w',encoding='utf-8',newline='') as nav:
        writer=csv.writer(nav);writer.writerow(('scenario','account','day','currency','nav','net_return','commission','section31','slippage'))
        for cost in COMMON_COSTS:
            metrics[cost],fingerprints[cost],bridges[cost],risk_decisions[cost]={},{},{},{}
            raw_rows={}
            def save(name,rows):
                metrics[cost][name]={**account_metrics(rows),'cash_attribution':cash_metrics(rows),**diagnostics(rows,groups,panel,index)}
                data=serialize({'name':name,'scenario':cost,'daily':rows});ledger.write(data);digest.update(data)
                fingerprints[cost][name]=hashlib.sha256(data).hexdigest()
                for r in rows:
                    fees=[sum((f[k] for f in r['executions'] if f['shares']),ZERO) for k in ('commission','section31','slippage')]
                    writer.writerow((cost,name,r['day'],'USD',r['nav'],r['nav']/r['prior_nav']-ONE,*fees))
            for name in ('ON',*BENCHMARKS):
                save(name+'_raw',old[cost][name]);save(name+'_12v',prior_risk[cost][name+'_12v'])
            for name,(wide,mixed,fill,core) in ARMS.items():
                policy=make_policy(wide,mixed,fill,core,set(small),groups,months)
                yearly={min(d for d in context if d.year==y) for y in range(2017,2026)} if core else None
                rows=replay('prototype',SCENARIOS[cost],*args,policy=policy,rebalance_calendar=yearly,allocation=CashObserver(core=core))
                raw_rows[name]=rows
                save(name+'_raw',rows)
                p,decisions=target_policy(rows,sessions,panel,D('.12'))
                risk=replay('prototype',SCENARIOS[cost],*args,policy=p,allocation=CashObserver(risk_control=True))
                risk_decisions[cost][name]=decisions
                save(name+'_12v',risk)
                print(cost,name,round(metrics[cost][name+'_raw']['cagr']*100,3),round(metrics[cost][name+'_raw']['mdd']*100,3),flush=True)
            for pool in ('fixed','dynamic'):
                for kind in ('stock','mixed'):
                    a,b=f'{pool}_{kind}_fill',f'{pool}_{kind}_reserve'
                    bridges[cost][a+'_vs_'+b]=paired_bridge(raw_rows[a],raw_rows[b],panel,index)
            for cash in ('reserve','fill'):
                for pool in ('fixed','dynamic'):
                    a,b=f'{pool}_mixed_{cash}',f'{pool}_stock_{cash}'
                    bridges[cost][a+'_vs_'+b]=paired_bridge(raw_rows[a],raw_rows[b],panel,index)
                for kind in ('stock','mixed'):
                    a,b=f'dynamic_{kind}_{cash}',f'fixed_{kind}_{cash}'
                    bridges[cost][a+'_vs_'+b]=paired_bridge(raw_rows[a],raw_rows[b],panel,index)
            bridges[cost]['core_fill_vs_core_reserve']=paired_bridge(raw_rows['core_fill'],raw_rows['core_reserve'],panel,index)
    gate=gates(metrics)
    readiness={n:{'absolute':all(gate[c][n]['raw_pass'] for c in ('25c_10s','50c_10s')),
                  'core':all(gate[c][n]['risk_pass'] for c in ('25c_10s','50c_10s'))} for n in ARMS}
    payload=serialize({'accounts':metrics,'qualification':gate,'readiness':readiness,'paired_log_bridges':bridges})
    (output/'METRICS.json').write_bytes(payload)
    (output/'RISK_DECISIONS.json').write_bytes(serialize(risk_decisions))
    (output/'RECEIPT.json').write_bytes(serialize({'arms':tuple(metrics[COMMON_COSTS[0]]),'frozen':frozen,
        'historical_pool':proof,'pool_coverage':coverage,'etfs':ETFS,'source_accounts':receipts,'prior_risk_source':prior_receipt,
        'account_sha256':fingerprints,'ledgers_sha256':digest.hexdigest(),'metrics_sha256':hashlib.sha256(payload).hexdigest(),
        'local_exports_sha256':{n:hashlib.sha256((output/n).read_bytes()).hexdigest() for n in ('USD_NAV_EXPORT.csv','RISK_DECISIONS.json')}}))


def audit_all(output):
    audit(output,scenarios=COMMON_COSTS)
    receipt=json.loads((output/'RECEIPT.json').read_bytes())
    for name,h in receipt['local_exports_sha256'].items():
        if hashlib.sha256((output/name).read_bytes()).hexdigest()!=h:raise ValueError('export mismatch')
    decisions=json.loads((output/'RISK_DECISIONS.json').read_bytes())
    count=0
    for accounts in decisions.values():
        for rows in accounts.values():
            for r in rows:
                if r['asof']>=r['day'] or not ZERO<D(r['scale'])<=ONE:raise ValueError('risk clock or leverage')
                count+=1
    args,_,small,proof,_,months=prepare()
    sessions,panel,_,_,_,_,context,groups,_=args
    candidate_days=partition_days=0
    sample_signals=[]
    with (output/'LEDGERS.jsonl').open('rb') as stream:
        for line in stream:
            record=json.loads(line)
            name=record['name'];base=name.rsplit('_',1)[0]
            if base not in ARMS:
                continue
            raw=name.endswith('_raw')
            wide,mixed,fill,core=ARMS[base]
            policy=make_policy(wide,mixed,fill,core,set(small),groups,months)
            observer=CashObserver(core=core and raw,risk_control=not raw)
            previous,selected={},()
            for r in restore(record['daily']):
                day=r['day'];info=context[day]
                if raw:
                    expected_selected,_,weights,trace=policy(day,info,selected,previous,day in months)
                    if weights!=r['targets'] or trace!=r['policy_trace']:
                        # JSON arrays restore to lists, while in-memory traces use tuples.
                        if serialize(weights)!=serialize(r['targets']) or serialize(trace)!=serialize(r['policy_trace']):
                            raise ValueError('saved candidate/hold/weight tape differs from causal reconstruction')
                    selected=expected_selected
                    for s in trace['eligible']:
                        if (s in ETFS and not mixed) or (s not in ETFS and (
                                (not wide and s not in small) or day<proof['active_from'][s])):
                            raise ValueError('historical pool leaked ETF, fixed scope or activation date')
                    if not mixed and any(s in ETFS and q for s,q in r['positions'].items()):
                        raise ValueError('no-ETF account held an ETF')
                    candidate_days+=1
                    if record['scenario']=='25c_10s' and day in months:
                        chosen=trace['ranked_holdings']
                        sample_signals.append({'account':base,'day':day,'asof':r['asof'],
                            'eligible_count':len(trace['eligible']),'selected':chosen,
                            'past_correlations':{f'{a}/{b}':info['correlations'].get(tuple(sorted((a,b))))
                                for j,a in enumerate(chosen) for b in chosen[j+1:]}})
                planned=observer.plan(day,info,previous,r['target_shares'],r['targets'],r['prior_nav'],r['opening_buying_power'],False)
                if planned!=r['effective_target_shares']:
                    raise ValueError('saved allocation differs from causal bank-funded target reconstruction')
                reserved=sum((t['reserve'] for t in r['tickets']),ZERO)
                expected=cash_buckets(*observer.pre,reserved)
                a=r['allocation']
                if any(not same_amounts(expected[c],a[c]) for c in ('preopen','at_submission')):
                    raise ValueError(f'saved cash clocks do not reconcile {record["scenario"]}/{name}/{day}: {expected} != {a}')
                previous=r['positions'];partition_days+=1
    signal_bytes=serialize(sample_signals)
    (output/'SIGNAL_AUDIT.json').write_bytes(signal_bytes)
    # Verify each NAV/cost export against the hashed account metrics, not just its file hash.
    totals=defaultdict(lambda:[0,ZERO,ZERO,ZERO,None])
    with (output/'USD_NAV_EXPORT.csv').open(encoding='utf-8',newline='') as stream:
        for r in csv.DictReader(stream):
            key=(r['scenario'],r['account']);x=totals[key]
            if r['currency']!='USD' or (x[4] and r['day']<=x[4]):raise ValueError('export currency/date mismatch')
            x[0]+=1;x[4]=r['day']
            for j,k in enumerate(('commission','section31','slippage'),1):x[j]+=D(r[k])
    metrics=json.loads((output/'METRICS.json').read_bytes())['accounts']
    if set(totals)!={(c,n) for c in COMMON_COSTS for n in receipt['arms']}:raise ValueError('missing exported account')
    for (cost,name),values in totals.items():
        if values[0]!=2262 or values[4]!='2025-12-31' or any(
                v!=D(metrics[cost][name][k]) for v,k in zip(values[1:4],('commission','section31','slippage'))):
            raise ValueError('export totals differ from account ledger')
    audit_path=output/'AUDIT.json';result=json.loads(audit_path.read_bytes())
    result.update(risk_decisions=count,causal_risk_clock='PASS',export_identity='PASS',
        reconstructed_candidate_days=candidate_days,reconstructed_cash_partition_days=partition_days,
        historical_pool_and_no_etf_factorial='PASS',usd_export_rows=sum(x[0] for x in totals.values()),
        signal_audit_sha256=hashlib.sha256(signal_bytes).hexdigest())
    audit_path.write_bytes(serialize(result));print(json.dumps(result,sort_keys=True))


def run_parking(output):
    args,frozen,small,proof,_,months=prepare()
    sessions,panel,_,_,_,_,context,groups,_=args
    bars=load_prices(ARCHIVE,{'BIL':'20160104'})['BIL']
    calendar=[d.strftime('%Y%m%d') for d in sessions]
    if set(bars)!=set(calendar):raise ValueError('BIL history incomplete')
    panel['BIL']=[bars[d] for d in calendar];groups['BIL']='TREASURY_BILLS'
    for day,info in context.items():
        i=info['i'];past=panel['BIL'][i-20:i]
        info['marks']['BIL']=panel['BIL'][i-1].close
        info['adv']['BIL']=sum((b.volume for b in past),ZERO)/20
        info['parking_eligible']=info['marks']['BIL']>=5 and sum((b.close*b.volume for b in past),ZERO)>=200_000_000
    index={d:i for i,d in enumerate(sessions)}
    parent=output.parent
    parent_bytes=(parent/'METRICS.json').read_bytes();parent_metrics=restore(json.loads(parent_bytes)['accounts'])
    output.mkdir(exist_ok=True,parents=True)
    metrics,fingerprints,risk_decisions,decisions={},{},{},{}
    digest=hashlib.sha256()
    with (output/'LEDGERS.jsonl').open('wb') as ledger:
        for cost in COMMON_COSTS:
            metrics[cost],fingerprints[cost],risk_decisions[cost],decisions[cost]={},{},{},{}
            for base,core in (('dynamic_mixed',False),('core',True)):
                policy=parking_policy(make_policy(True,True,False,core,set(small),groups,months))
                yearly={min(d for d in context if d.year==y) for y in range(2017,2026)} if core else None
                raw=replay('prototype',SCENARIOS[cost],*args,policy=policy,rebalance_calendar=yearly,allocation=CashObserver(core=core))
                p,scales=target_policy(raw,sessions,panel,D('.12'))
                risk=replay('prototype',SCENARIOS[cost],*args,policy=p,allocation=CashObserver(risk_control=True))
                risk_decisions[cost][base]=scales
                for suffix,rows in (('raw',raw),('12v',risk)):
                    name=f'{base}_park_{suffix}'
                    metrics[cost][name]={**account_metrics(rows),'cash_attribution':cash_metrics(rows),**diagnostics(rows,groups,panel,index)}
                    data=serialize({'scenario':cost,'name':name,'daily':rows});ledger.write(data);digest.update(data)
                    fingerprints[cost][name]=hashlib.sha256(data).hexdigest()
                    m=metrics[cost][name];refs=parent_metrics[cost]
                    decisions[cost][name]={'cagr_minus_reserve':m['cagr']-refs[f'{base}_reserve_{suffix}']['cagr'],
                        'cagr_minus_eligible_etf_fill':m['cagr']-refs[f'{base}_fill_{suffix}']['cagr'],
                        'beats_all_etfs':all(m['cagr']>refs[f'{s}_{suffix}']['cagr'] for s in BENCHMARKS),
                        'mdd_budget_pass':m['mdd']>=D('-.25'),
                        'periods_beats_all':{p:all(m['periods'][p]['cagr']>refs[f'{s}_{suffix}']['periods'][p]['cagr'] for s in BENCHMARKS) for p in ('2019-2021','2022-2025')}}
                print(cost,base,'BIL',round(metrics[cost][f'{base}_park_raw']['cagr']*100,3),round(metrics[cost][f'{base}_park_raw']['mdd']*100,3),flush=True)
    payload=serialize({'accounts':metrics,'comparison':decisions})
    (output/'METRICS.json').write_bytes(payload);(output/'RISK_DECISIONS.json').write_bytes(serialize(risk_decisions))
    (output/'RECEIPT.json').write_bytes(serialize({'arms':tuple(metrics[COMMON_COSTS[0]]),'frozen':frozen,
        'source_parent_metrics_sha256':hashlib.sha256(parent_bytes).hexdigest(),
        'bil_sessions':len(bars),'bil_first':calendar[0],'bil_last':calendar[-1],
        'bil_source':'same frozen Stooq archive, adjusted proxy, independent distribution withholding UNKNOWN',
        'account_sha256':fingerprints,'ledgers_sha256':digest.hexdigest(),'metrics_sha256':hashlib.sha256(payload).hexdigest(),
        'risk_decisions_sha256':hashlib.sha256((output/'RISK_DECISIONS.json').read_bytes()).hexdigest()}))


def audit_parking(output):
    audit(output,scenarios=COMMON_COSTS)
    receipt=json.loads((output/'RECEIPT.json').read_bytes())
    if hashlib.sha256((output.parent/'METRICS.json').read_bytes()).hexdigest()!=receipt['source_parent_metrics_sha256']:
        raise ValueError('parking control identity changed')
    data=(output/'RISK_DECISIONS.json').read_bytes()
    if hashlib.sha256(data).hexdigest()!=receipt['risk_decisions_sha256']:raise ValueError('parking risk decisions changed')
    decisions=json.loads(data)
    for cases in decisions.values():
        for rows in cases.values():
            if any(r['asof']>=r['day'] or not ZERO<D(r['scale'])<=ONE for r in rows):raise ValueError('parking risk clock')
    partitions=0
    with (output/'LEDGERS.jsonl').open('rb') as stream:
        for line in stream:
            record=json.loads(line)
            for r in restore(record['daily']):
                a=r['allocation']
                if any(abs(sum(a[c].values(),ZERO)-r['opening_buying_power'])>D('1e-16') for c in ('preopen','at_submission')):
                    raise ValueError('parking cash clocks')
                if record['name'].endswith('_raw') and sum(r['targets'].values(),ZERO)>r['policy_trace']['intended_cap']+D('1e-24'):
                    raise ValueError('parking swept defensive allocation')
                partitions+=1
    path=output/'AUDIT.json';result=json.loads(path.read_bytes());result.update(cash_partition_days=partitions,
        causal_risk_clock='PASS',parking_inside_original_opportunity_cap='PASS',source_parent_identity='PASS')
    path.write_bytes(serialize(result));print(json.dumps(result,sort_keys=True))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,default=LOCAL/TASK);p.add_argument('--audit',action='store_true');p.add_argument('--parking',action='store_true')
    opts=p.parse_args()
    if opts.parking:
        audit_parking(opts.output/'parking') if opts.audit else run_parking(opts.output/'parking')
    else:
        audit_all(opts.output) if opts.audit else run(opts.output)
