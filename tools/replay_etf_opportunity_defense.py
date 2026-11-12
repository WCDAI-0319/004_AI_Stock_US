"""ETF core, PIT stock opportunity, and account-specific deterioration arms."""
import argparse
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
from statistics import stdev
from math import sqrt

from tools.evaluate_watchlist_timing import LOCAL, ROOT, load_prices
from tools.replay_gim_timing import ARCHIVE
from tools.replay_pit_return_discovery import input_data, tape, observed, COMMON_COSTS
from tools.replay_portfolio_prototype import replay, serialize, SCENARIOS
from tools.replay_c2_portfolio_optimization import audit, paired_bridge
from tools.replay_portfolio_discovery import fixed_calendar
from tools.replay_dynamic_pool_cash import CashObserver, cash_metrics, cash_buckets, frozen_risk_sources
from tools.validate_us_core import account_metrics, source_accounts, target_policy, restore

TASK='us-c2-etf-core-stock-opportunity-defense-20261112'
ZERO,ONE=D(0),D(1)
ARMS={'etf_only':(False,False,False,False),
      'unfiltered':(True,False,False,False),
      'opportunity':(True,True,False,False),
      'market_defense':(True,True,True,False),
      'holding_defense':(True,True,False,True),
      'combined_defense':(True,True,True,True)}


def choose_opportunities(scores,etf_return,threshold,gap=D('.10')):
    return tuple(sorted((s for s,v in scores.items() if not threshold or v-etf_return>=gap),
                        key=lambda s:(-scores[s],s))[:2])


def holding_alarm(returns,weights=None):
    if len(returns)<2:return None
    weights=weights or [ONE]*len(returns)
    return sum((r*w for r,w in zip(returns,weights,strict=True)),ZERO)/sum(weights,ZERO)<=D('-.05') and sum(r<0 for r in returns)*2>=len(returns)


def market_alarm(current,prior):
    return current<=D('-.02') and current-prior<=D('-.01')


def good_quality(fact,day):
    return bool(observed(fact,day) and fact['status']=='ELIGIBLE' and fact['growth']>=ZERO and fact['margin']>ZERO)


def prepare():
    original,args,frozen,small,activation,proof,old_context=input_data()
    sessions,panel,bank,pool,quarters,candidates,_,groups,end=args
    data=load_prices(ARCHIVE,{'QQQ':'20160104'})['QQQ']
    keys=[d.strftime('%Y%m%d') for d in sessions]
    if set(data)!=set(keys):raise ValueError('QQQ source calendar mismatch')
    panel['QQQ']=[data[d] for d in keys]
    args=(sessions,panel,bank,pool,quarters,candidates,None,groups,end)
    context,coverage=tape(args,small,activation,old_context,D(5))
    for day,info in context.items():
        i=info['i'];info['adv']['QQQ']=sum((b.volume for b in panel['QQQ'][i-20:i]),ZERO)/20
    return (sessions,panel,bank,pool,quarters,candidates,context,groups,end),frozen,proof,coverage


def make_policy(config,panel,sessions,gap=D('.10'),core_review=False,quality=False):
    stock_enabled,threshold,market_defense,holding_defense=config
    selected=();active=False;basket=();stored_core=None
    def policy(day,info,previous,positions,monthly):
        nonlocal selected,active,basket,stored_core
        i=info['i'];eligible=[]
        for s,limit in (('QQQ',.50),('SPY',.35)):
            bars=panel[s];past=[float(bars[k].close/bars[k-1].close-ONE) for k in range(i-63,i)]
            if bars[i-1].close>sum((b.close for b in bars[i-200:i]),ZERO)/200 and stdev(past)*sqrt(252)<=limit:
                eligible.append(s)
        if core_review:
            if monthly:stored_core=eligible[0] if eligible else None
            elif stored_core not in eligible:stored_core=None
            core=stored_core
        else:
            core=eligible[0] if eligible else None
        etf_return=(panel[core][i-1].close/panel[core][i-127].close-ONE) if core else ZERO
        scores={s:v for s,v in info['rank'].items() if not quality or good_quality(info['facts'].get(s),day)}
        if monthly:
            selected=choose_opportunities(scores,etf_return,threshold,gap) if stock_enabled and core else ()
        else:
            selected=tuple(s for s in selected if s in info['trends'])
        current=tuple(sorted(s for s,q in positions.items() if q and s not in ('SPY','QQQ','SMH')))
        def five(s):return panel[s][i-1].close/panel[s][i-6].close-ONE
        h=holding_alarm([five(s) for s in current],[positions[s]*info['marks'][s] for s in current])
        spy=panel['SPY'];current3=spy[i-1].close/spy[i-4].close-ONE
        prior3=spy[i-4].close/spy[i-7].close-ONE
        market=market_alarm(current3,prior3)
        trigger=(market_defense and market) or (holding_defense and h is True)
        if trigger and not active:
            active=True;basket=current
        if active and not trigger:
            recovered_market=spy[i-1].close>sum((b.close for b in spy[i-20:i]),ZERO)/20
            recovered_basket=all(five(s)>ZERO for s in basket)
            if recovered_market and recovered_basket:active=False;basket=()
        weights={}
        if core:
            if active:weights[core]=D('.60')
            else:
                weights[core]=ONE-D('.20')*len(selected)
                for s in selected:weights[s]=D('.20')
        info['cap']=D('.60') if active else ONE
        return tuple(weights),info['issuer_block'],weights,{'core':core,'selected_stock':selected,
            'relative_threshold':threshold,'market_alert':market,'holding_alert':h,'active_defense':active,
            'fixed_recovery_basket':basket,'etf_past_return':etf_return,'stock_scores':scores if monthly else {},
            'asof':sessions[i-1],'market_three_day_return':current3,'market_acceleration':current3-prior3,
            'note':'decision uses preceding completed session; returns are strength proxies'}
    return policy


def own_risk_policy(base,shadow):
    """Common past-only shadow volatility multiplier; own account drives its alerts."""
    def policy(day,info,previous,positions,monthly):
        _,_,_,risk=shadow(day,info,previous,positions,monthly)
        _,blocked,weights,trace=base(day,info,previous,positions,monthly)
        scale=risk['risk_multiplier']
        scaled={s:w*scale for s,w in weights.items()} if risk['source_asof'] is not None else {}
        return tuple(scaled),blocked,scaled,{**trace,'risk_control':risk}
    return policy


def risk_cash_partition(nav,available,base_cap,scale,targets,demand,reserved):
    """Distinguish volatility/alert defense from an unfilled opportunity budget."""
    weight=sum(targets.values(),ZERO)
    cap=max(weight,base_cap*scale)
    return cash_buckets(nav,available,cap,weight,demand,reserved)


def diagnostics(rows):
    stats={'market_trigger_days':0,'holding_trigger_days':0,'holding_unknown_days':0,'defense_days':0,
        'held_etf_days':0,'held_stock_days':0,'pnl_etf':ZERO,'pnl_stock':ZERO}
    for r in rows:
        t=r['policy_trace'];stats['market_trigger_days']+=bool(t['market_alert']);stats['holding_trigger_days']+=t['holding_alert'] is True
        stats['holding_unknown_days']+=t['holding_alert'] is None;stats['defense_days']+=bool(t['active_defense'])
        stats['held_etf_days']+=any(q and s in ('SPY','QQQ') for s,q in r['positions'].items())
        stats['held_stock_days']+=any(q and s not in ('SPY','QQQ','SMH') for s,q in r['positions'].items())
        for s,v in r['pnl'].items():stats['pnl_etf' if s in ('SPY','QQQ','SMH') else 'pnl_stock']+=v
    return stats


def run(out):
    args,frozen,proof,coverage=prepare();sessions,panel,*_=args;index={d:i for i,d in enumerate(sessions)}
    old,source=source_accounts();risk_source,risk_receipt=frozen_risk_sources()
    metrics,hashes,bridges,riskproof={},{},{},{}
    out.mkdir(parents=True,exist_ok=True);digest=hashlib.sha256()
    with (out/'LEDGERS.jsonl').open('wb') as ledger:
        for cost in COMMON_COSTS:
            metrics[cost],hashes[cost],bridges[cost],riskproof[cost]={},{},{},{}
            book={}
            def save(n,rows,diag=False):
                metrics[cost][n]={**account_metrics(rows),'cash_attribution':cash_metrics(rows)}
                if diag:metrics[cost][n]['opportunity_diagnostics']=diagnostics(rows)
                raw=serialize({'scenario':cost,'name':n,'daily':rows});ledger.write(raw);digest.update(raw);hashes[cost][n]=hashlib.sha256(raw).hexdigest()
            for n in ('ON','SPY','QQQ','SMH'):
                save(n+'_raw',old[cost][n]);save(n+'_12v',risk_source[cost][n+'_12v'])
            for n,config in ARMS.items():
                rows=replay('prototype',SCENARIOS[cost],*args,policy=make_policy(config,panel,sessions),allocation=CashObserver())
                book[n]=rows;save(n+'_raw',rows,True)
                shadow,decisions=target_policy(rows,sessions,panel,D('.12'))
                p=own_risk_policy(make_policy(config,panel,sessions),shadow)
                risk=replay('prototype',SCENARIOS[cost],*args,policy=p,allocation=CashObserver(risk_control=True))
                save(n+'_12v',risk);riskproof[cost][n]=decisions
                print(cost,n,round(metrics[cost][n+'_raw']['cagr']*100,2),round(metrics[cost][n+'_raw']['mdd']*100,2),flush=True)
            for a,b in (('unfiltered','etf_only'),('opportunity','unfiltered'),('market_defense','opportunity'),
                        ('holding_defense','opportunity'),('combined_defense','opportunity')):
                bridges[cost][a+'_vs_'+b]=paired_bridge(book[a],book[b],panel,index)
    result=serialize({'accounts':metrics,'paired_bridges':bridges})
    (out/'METRICS.json').write_bytes(result);(out/'RISK_DECISIONS.json').write_bytes(serialize(riskproof))
    (out/'RECEIPT.json').write_bytes(serialize({'arms':tuple(metrics[COMMON_COSTS[0]]),'frozen':frozen,'historical_pool':proof,
        'pool_coverage':coverage,'source_accounts':source,'risk_source':risk_receipt,'account_sha256':hashes,
        'ledgers_sha256':digest.hexdigest(),'metrics_sha256':hashlib.sha256(result).hexdigest(),
        'risk_decisions_sha256':hashlib.sha256((out/'RISK_DECISIONS.json').read_bytes()).hexdigest()}))


def audit_all(out):
    audit(out,scenarios=COMMON_COSTS)
    receipt=json.loads((out/'RECEIPT.json').read_bytes());raw=(out/'RISK_DECISIONS.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=receipt['risk_decisions_sha256']:raise ValueError('risk decisions changed')
    count=0
    for accounts in json.loads(raw).values():
        for rows in accounts.values():
            for row in rows:
                if row['asof']>=row['day'] or not ZERO<D(row['scale'])<=ONE:raise ValueError('risk timing or leverage')
                count+=1
    args,_,_,_=prepare();sessions,panel,_,_,_,_,context,_,_=args
    months=fixed_calendar(sessions,'month');reconstructed=0
    shadow_rows={}
    with (out/'LEDGERS.jsonl').open('rb') as stream:
        for line in stream:
            account=json.loads(line);name=account['name'];cost=account['scenario'];base=name.rsplit('_',1)[0]
            if base not in ARMS:continue
            rows=restore(account['daily']);positions={};selected=()
            if name.endswith('_raw'):
                shadow_rows[(cost,base)]=rows
                policy=make_policy(ARMS[base],panel,sessions)
            else:
                shadow,_=target_policy(shadow_rows.pop((cost,base)),sessions,panel,D('.12'))
                policy=own_risk_policy(make_policy(ARMS[base],panel,sessions),shadow)
            for row in rows:
                day=row['day'];info=context[day]
                selected,_,weights,trace=policy(day,info,selected,positions,day in months)
                if serialize(weights)!=serialize(row['targets']) or serialize(trace)!=serialize(row['policy_trace']):
                    raise ValueError('account-specific opportunity or defense signal mismatch')
                if trace['asof']!=row['asof'] or trace['asof']>=day:raise ValueError('signal clock mismatch')
                invested=sum((q*panel[s][info['i']].close for s,q in row['positions'].items()),ZERO)
                if abs(row['nav']-row['cash']-sum((v for d,v in row['pending']),ZERO)-invested)>D('1e-16'):
                    raise ValueError('cash, unsettled, holdings and NAV mismatch')
                after=positions.copy()
                for fill in row['executions']:
                    if fill['shares']:after[fill['symbol']]=after.get(fill['symbol'],0)+fill['shares']
                if {s:q for s,q in after.items() if q}!={s:q for s,q in row['positions'].items() if q}:
                    raise ValueError('position continuity mismatch')
                positions=row['positions'];reconstructed+=1
    p=out/'AUDIT.json';r=json.loads(p.read_bytes());r.update(risk_decisions=count,causal_risk='PASS')
    r.update(account_specific_signal_days=reconstructed,signal_and_cash_reconstruction='PASS')
    p.write_bytes(serialize(r));print(json.dumps(r,sort_keys=True))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--audit',action='store_true');o=p.parse_args();out=LOCAL/TASK
    audit_all(out) if o.audit else run(out)
