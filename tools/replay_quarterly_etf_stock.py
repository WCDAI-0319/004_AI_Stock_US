"""Frozen historical QQQ core and quarterly satellite; exploratory, not production."""
import argparse, hashlib, json
from decimal import Decimal as D
from pathlib import Path
from tools.evaluate_watchlist_timing import ROOT,LOCAL
from tools.replay_etf_opportunity_defense import prepare, good_quality, own_risk_policy
from tools.replay_dynamic_pool_cash import CashObserver,cash_metrics,frozen_risk_sources
from tools.replay_pit_return_discovery import COMMON_COSTS
from tools.replay_portfolio_discovery import fixed_calendar
from tools.replay_portfolio_prototype import replay,serialize,SCENARIOS
from tools.replay_c2_portfolio_optimization import audit,paired_bridge
from tools.validate_us_core import account_metrics,source_accounts,restore
from tools.replay_fubon_buying_power import BrokerExecution
from CODE.cash_ledger import public_fee,section31_rate

TASK='us-c2-etf-stock-opportunity-continue-20261113'
Z,O=D(0),D(1)
ARMS={'absolute63':False,'absolute63_quality':True}

def choose_stock(scores,eligible):
    return tuple(sorted((s for s in eligible if s in scores and scores[s]>Z),key=lambda s:(-scores[s],s))[:1])

def target_weights(selected):
    if len(selected)>1 or 'QQQ' in selected:raise ValueError('invalid stock selection')
    return {'QQQ':D('.8'),selected[0]:D('.2')} if selected else {'QQQ':O}

def make_policy(panel,sessions,activation,quality):
    selected=()
    def policy(day,info,previous,positions,review):
        nonlocal selected
        i=info['i'];scores={};eligible=[]
        if review:
            for s,start in activation.items():
                if day<start or s not in info['trends'] or info['marks'][s]<D(5):continue
                bars=panel[s]
                if sum((b.close*b.volume for b in bars[i-20:i]),Z)<D('200000000'):continue
                if quality and not good_quality(info['facts'].get(s),day):continue
                scores[s]=bars[i-1].close/bars[i-64].close-O
                eligible.append(s)
            selected=choose_stock(scores,eligible)
        else:
            selected=tuple(s for s in selected if s in info['trends'])
        weights=target_weights(selected);info['cap']=O
        return tuple(weights),info['issuer_block'],weights,{'asof':sessions[i-1],
            'review':review,'selected_stock':selected,'quality':quality,
            'eligible_count':len(eligible) if review else None,'scores':scores if review else {}}
    return policy

def run(out):
    args,frozen,proof,coverage=prepare()
    sessions,panel,bank,pool,quarters,candidates,context,groups,end=args
    index={d:i for i,d in enumerate(sessions)};calendar=fixed_calendar(sessions,'quarter')
    activation=proof['active_from']
    old,source=source_accounts();risk_source,risk_receipt=frozen_risk_sources()
    accounts,hashes,bridges,decisions={},{},{},{}
    out.mkdir(parents=True,exist_ok=True);h=hashlib.sha256()
    with (out/'LEDGERS.jsonl').open('wb') as stream:
        for cost in COMMON_COSTS:
            accounts[cost]={};hashes[cost]={};bridges[cost]={};decisions[cost]={}
            for name,quality in ARMS.items():
                p=make_policy(panel,sessions,activation,quality)
                raw=replay('prototype',SCENARIOS[cost],*args,policy=p,rebalance_calendar=calendar,allocation=CashObserver())
                shadow,dec=target_policy(raw,sessions,panel,D('.12'))
                risk=replay('prototype',SCENARIOS[cost],*args,policy=own_risk_policy(make_policy(panel,sessions,activation,quality),shadow),rebalance_calendar=calendar,allocation=CashObserver(risk_control=True))
                decisions[cost][name]=dec
                for suffix,rows in (('raw',raw),('12v',risk)):
                    key=name+'_'+suffix
                    accounts[cost][key]={**account_metrics(rows),'cash_attribution':cash_metrics(rows)}
                    b=serialize({'scenario':cost,'name':key,'daily':rows});stream.write(b);h.update(b);hashes[cost][key]=hashlib.sha256(b).hexdigest()
                bridges[cost][name+'_vs_QQQ']=paired_bridge(raw,old[cost]['QQQ'],panel,index)
                print(cost,name,'CAGR',round(accounts[cost][name+'_raw']['cagr']*100,2),'MDD',round(accounts[cost][name+'_raw']['mdd']*100,2),flush=True)
    result=serialize({'accounts':accounts,'paired_bridges':bridges})
    (out/'METRICS.json').write_bytes(result);(out/'RISK_DECISIONS.json').write_bytes(serialize(decisions))
    (out/'RECEIPT.json').write_bytes(serialize({'arms':[f'{a}_{b}' for a in ARMS for b in ('raw','12v')],'account_sha256':hashes,'ledgers_sha256':h.hexdigest(),'metrics_sha256':hashlib.sha256(result).hexdigest(),'risk_decisions_sha256':hashlib.sha256((out/'RISK_DECISIONS.json').read_bytes()).hexdigest(),'sources':source,'risk_source':risk_receipt,'frozen':frozen,'historical_pool':proof,'coverage':coverage}))

def run_audit(out):
    audit(out,scenarios=COMMON_COSTS)
    args,_,proof,_=prepare()
    sessions,panel,bank,_,_,_,context,_,_=args
    calendar=fixed_calendar(sessions,'quarter');saved={};count=0
    with (out/'LEDGERS.jsonl').open('rb') as stream:
        for line in stream:
            record=json.loads(line);cost=record['scenario'];name=record['name'];rows=restore(record['daily'])
            base=name.rsplit('_',1)[0];quality=ARMS[base]
            if name.endswith('_raw'):
                saved[(cost,base)]=rows
                policy=make_policy(panel,sessions,proof['active_from'],quality)
            else:
                shadow,_=target_policy(saved.pop((cost,base)),sessions,panel,D('.12'))
                policy=own_risk_policy(make_policy(panel,sessions,proof['active_from'],quality),shadow)
            previous=();positions={}
            for r in rows:
                day=r['day'];info=context[day]
                selected,_,weights,trace=policy(day,info,previous,positions,day in calendar)
                if serialize(weights)!=serialize(r['targets']) or serialize(trace)!=serialize(r['policy_trace']):
                    raise ValueError('reconstructed signal/target mismatch')
                if trace['asof']!=r['asof'] or trace['asof']>=day:raise ValueError('lookahead')
                if sum(weights.values(),Z)>O+D('1e-20'):raise ValueError('leverage')
                invested=sum((q*panel[s][info['i']].close for s,q in r['positions'].items()),Z)
                if abs(r['nav']-r['cash']-sum((v for _,v in r['pending']),Z)-invested)>D('1e-16'):
                    raise ValueError('cash/pending/nav mismatch')
                after=positions.copy()
                for fill in r['executions']:
                    q=fill['shares']
                    if q:
                        after[fill['symbol']]=after.get(fill['symbol'],0)+q
                        market,bank_due=BrokerExecution(sessions,bank,'BANK_ONLY').book.dates(day,q<0)
                        if fill['market_due']!=market or fill['bank_due']!=bank_due:
                            raise ValueError('settlement date mismatch')
                        commission,sec=public_fee(abs(q)*fill['price'],q<0,section31_rate(market) if q<0 else Z,commission_bps=SCENARIOS[cost][0])
                        if (fill['commission'],fill['section31'])!=(commission,sec):raise ValueError('fee mismatch')
                if {s:q for s,q in after.items() if q}!={s:q for s,q in r['positions'].items() if q}:
                    raise ValueError('fill/position continuity')
                positions=r['positions'];previous=selected;count+=1
    report=json.loads((out/'AUDIT.json').read_bytes());report.update({'independent_signal_and_nav':'PASS','settlement_and_fee':'PASS','reconstructed_account_days':count})
    (out/'AUDIT.json').write_bytes(serialize(report));print(json.dumps(report,sort_keys=True))

# Imported late so the pure selection helpers remain easy to test.
from tools.validate_us_core import target_policy
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--audit',action='store_true');o=p.parse_args();out=LOCAL/TASK
    run_audit(out) if o.audit else run(out)
