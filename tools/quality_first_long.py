"""Historical-cohort time robustness only; no new ranking hypothesis."""
import json,csv
from collections import defaultdict
from datetime import date
from decimal import Decimal as D
from tools.quality_first import OUT,ROOT,LOCAL,ARCHIVE,Z,ONE,quality,rank_rows,choose,evaluate,write,expand_finance,sha
from tools.evaluate_watchlist_timing import load_prices
from CODE.gim_satellite_inputs import financial_records,select_financial

def run():
    prior=json.loads((ROOT/'RESULTS/us-c2-etf-stock-opportunity-continue-20261113/SOURCES.json').read_bytes())['historical_pool']
    records={};hashes={}
    for symbol,meta in prior['financial_files'].items():
        for base in ('us-m-historical-universe-quality-migration-20261108','us-gim-satellite-defense-matched-20261108'):
            f=LOCAL/base/f"CIK{meta['cik']}.json"
            if f.exists() and sha(f)==meta['sha256']:records[symbol]=financial_records(f);hashes[symbol]=meta;break
    records,hashes=expand_finance(records,hashes)
    symbols=set(prior['active_from'])|{'SPY','QQQ','SMH'};prices=load_prices(ARCHIVE,{s:'20160104' for s in symbols});cal=sorted(prices['SPY']);effects=[];counts=[];selections=[]
    methods=json.loads((OUT/'SOURCES.json').read_text())['methods']
    for year in range(2017,2026):
        for q in range(1,5):
            start=f'{year}{q*3-2:02d}01';end=f'{year+1}0101' if q==4 else f'{year}{q*3+1:02d}01';span=[d for d in cal if start<=d<end];entry=span[0];i=cal.index(entry);cut=cal[i-1];nexts=[d for d in cal if d>=end];w={'entry':entry,'mark':span[-1],'exit':nexts[0] if nexts else None};p=f'{year}Q{q}';rows=[]
            days=cal[i-127:i];cutdate=date.fromisoformat(cut[:4]+'-'+cut[4:6]+'-'+cut[6:])
            for s in sorted(symbols):
                b=prices[s];is_etf=s in ('SPY','QQQ','SMH')
                if not is_etf and str(prior['active_from'][s])[:10]>(entry[:4]+'-'+entry[4:6]+'-'+entry[6:]):continue
                if len(days)!=127 or any(d not in b for d in days):continue
                avg=sum((b[d].close*b[d].volume for d in days[-20:]),Z)/20
                if b[cut].close<5 or avg<10000000:continue
                fact=select_financial(records[s],cutdate) if s in records else None;observed=bool(fact and fact['status'] in ('ELIGIBLE','NONPOSITIVE_FCF') and fact.get('growth') is not None and fact.get('margin') is not None)
                score=b[cut].close/b[days[0]].close-ONE;rets=[b[y].close/b[x].close-ONE for x,y in zip(days,days[1:])];mean=sum(rets,Z)/126;vol=(sum(((x-mean)**2 for x in rets),Z)/125).sqrt()*D(252).sqrt()
                rows.append({'ticker':s,'kind':'ETF' if is_etf else 'STOCK','industry':prior['groups'].get(s,'BROAD'),'review_theme':'SEMICONDUCTOR' if s=='SMH' or prior['groups'].get(s)=='XLK' else 'US_BROAD' if is_etf else prior['groups'].get(s,'UNKNOWN'),'financial_observed':observed,'financial_status':fact['status'] if fact else 'UNKNOWN','fcf_margin':fact['margin'] if observed else None,'growth':fact['growth'] if observed else None,'return126':score,'risk_score':max(D(-5),min(D(5),score/max(vol,D('.05')))),'entry_open':b[entry].opening if entry in b else None,'mark_close':b[w['mark']].close if w['mark'] in b else None,'exit_open':b[w['exit']].opening if w['exit'] and w['exit'] in b else None})
            counts.append({'period':p,'price_stock':sum(r['kind']=='STOCK' for r in rows),'observed_stock':sum(r['kind']=='STOCK' and r['financial_observed'] for r in rows),'Q1_stock':sum(r['kind']=='STOCK' and quality(r,'Q1') for r in rows),'Q2_stock':sum(r['kind']=='STOCK' and quality(r,'Q2') for r in rows)})
            for method,(gate,score,dedup) in methods.items():
                pool=[r for r in rows if (r['kind']=='ETF' if gate=='ETF' else quality(r,gate))];selected=choose(rank_rows(pool,score)[:20],dedup)
                for r in selected:selections.append({'period':p,'method':method,'ticker':r['ticker'],'kind':r['kind']})
                for cost in (25,50):effects.extend(evaluate(method,p,selected,w,cost))
            for s in ('SPY','QQQ','SMH'):
                b=prices[s];r={'entry_open':b[entry].opening,'mark_close':b[w['mark']].close,'exit_open':b[w['exit']].opening if w['exit'] else None}
                for cost in (25,50):effects.extend(evaluate(s,p,[r],w,cost))
    write('LONGRUN_EFFECTS.csv',effects,list(effects[0]));write('LONGRUN_COUNTS.csv',counts,list(counts[0]));write('LONGRUN_SELECTIONS.csv',selections,list(selections[0]));(OUT/'LONGRUN_SOURCES.json').write_text(json.dumps({'cohort_source_sha256':sha(ROOT/'RESULTS/us-c2-etf-stock-opportunity-continue-20261113/SOURCES.json'),'scope':'Old 105 historic stocks with trade-date activation and retrospective continuous-source filter; three historic benchmark ETFs, no 2024 master backfill','financial_files':hashes,'full_account_blockers':['Unadjusted share counts and raw prices not certified','GE/EXC distributions and NVDA splits not fully reconciled','Real broker costs dividends withholding and settlement not fully admitted'],'model_count':10,'quarters':36},indent=2)+'\n',encoding='utf-8');print('longrun',len(counts),'quarters',len(effects),'effects')
if __name__=='__main__':run()
