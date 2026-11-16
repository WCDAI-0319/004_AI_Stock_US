"""Quality-first finite research package; 2026 remains unread."""
import csv,json,hashlib
from bisect import bisect_left
from collections import defaultdict,Counter
from datetime import date
from decimal import Decimal as D
from pathlib import Path
from zipfile import ZipFile
from tools.build_expanded_menu import ROOT,LOCAL,ARCHIVE,read_master
from tools.review_expanded_menu import theme
from tools.build_expanded_menu import theme_bucket
from CODE.gim_satellite_inputs import financial_records,select_financial
from CODE.cash_ledger import public_fee,section31_rate

TASK='us-quarterly-quality-first-longrun-20261117';OUT=ROOT/'RESULTS'/TASK
Z=D(0);ONE=D(1)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read_prices(z,member):
    result={};last=''
    with z.open(member) as f:
        if not f.readline().startswith(b'<TICKER>,<PER>,<DATE>'):raise ValueError('archive header')
        for line in f:
            x=line.split(b',');day=x[2].decode('ascii')
            if day>'20251231':break
            if last and day<=last:raise ValueError('unordered dates')
            last=day
            if day<'20221201':continue
            try:o,h,l,c,v=(D(x[i].decode('ascii')) for i in (4,5,6,7,8))
            except Exception:continue
            if Z<l<=min(o,c)<=max(o,c)<=h and v>0:result[day]=(o,h,l,c,v)
    return result

def percentiles(values):
    ordered=sorted(values.values())
    return {k:D(bisect_left(ordered,v))/max(len(ordered)-1,1) for k,v in values.items()}

def calendar_windows(calendar):
    days=[d for d in sorted(calendar) if d<='20251231'];result={}
    for year in (2024,2025):
        for q in range(1,5):
            prefix=f'{year}{(q-1)*3+1:02d}01';next_prefix=f'{year+1}0101' if q==4 else f'{year}{q*3+1:02d}01'
            span=[d for d in days if prefix<=d<next_prefix]
            if not span:continue
            entry=span[0];prior=[d for d in days if d<entry];after=[d for d in days if d>=next_prefix]
            if not prior:raise ValueError('missing cutoff')
            result[f'{year}Q{q}']={'cutoff':prior[-1],'entry':entry,'mark':span[-1],'exit':after[0] if after else None}
    return result

def net_label(entry,exit_price,exit_day,commission):
    amount=D(10000);entry_fill=entry*D('1.001');shares=amount/entry_fill
    sale=shares*exit_price*D('.999');buy_fee,_=public_fee(amount,False,Z,commission_bps=commission)
    sell_fee,reg=public_fee(sale,True,section31_rate(date.fromisoformat(f'{exit_day[:4]}-{exit_day[4:6]}-{exit_day[6:]}')),commission_bps=commission)
    return exit_price/entry-ONE,(sale-sell_fee-reg)/(amount+buy_fee)-ONE

def bucket(r):
    if r['kind']=='STOCK':return r['bucket']
    t=theme(r['ticker'])
    if t!='UNKNOWN':return t
    name=r['name'].upper()
    for words,answer in [(('GOLD MIN','GOLD EXPL'),'GOLD_MINERS'),(('SILVER MIN',),'SILVER_MINERS'),(('URANIUM',),'URANIUM'),(('DEFENSE','AEROSPACE'),'DEFENSE'),(('AIRLINE','JETS'),'AIRLINES')]:
        if any(w in name for w in words):return answer
    t=theme_bucket(r['name']);return 'UNKNOWN' if t=='OTHER_UNKNOWN' else t

def combined(rows,quality=False):
    copies=[dict(r) for r in rows]
    for kind in ('ETF','STOCK'):
        group=[r for r in copies if r['kind']==kind]
        base=percentiles({r['ticker']:r['return126'] for r in group})
        if quality and kind=='STOCK':
            gp=percentiles({r['ticker']:r['growth'] for r in group});fp=percentiles({r['ticker']:r['fcf_margin'] for r in group})
        for r in group:
            r['momentum_pct']=base[r['ticker']]
            r['combined_score']=D('.70')*base[r['ticker']]+D('.15')*(gp[r['ticker']]+fp[r['ticker']]) if quality and kind=='STOCK' else base[r['ticker']]
    ranked=sorted(copies,key=lambda r:(-r['combined_score'],r['kind']!='ETF',r['ticker']))
    for i,r in enumerate(ranked,1):r['rank']=i
    return ranked

def recommend(top):
    picked=[];used=set();industries=set();reasons={}
    etfs=[r for r in top if r['kind']=='ETF'];stocks=[r for r in top if r['kind']=='STOCK']
    stocks.sort(key=lambda r:(not r['financial_observed'],-(r['blend_score'] if r['financial_observed'] else r['combined_score']),r['ticker']))
    for r in etfs+stocks:
        t=r['ticker'];b=r['review_theme'];ind=r['industry']
        if len(picked)>=10:why='名額已滿'
        elif t=='RGC':why='拆股調整待核'
        elif r['kind']=='ETF' and b=='UNKNOWN':why='主題未知，不能當分散'
        elif r['kind']=='ETF' and b in used:why='ETF同主題重複'
        elif r['kind']=='STOCK' and ind in ('UNKNOWN','Closed End Investments'):why='產業未知或基金'
        elif r['kind']=='STOCK' and ind in industries:why='個股產業重複'
        elif r['kind']=='STOCK' and b in used and b not in ('OTHER_UNKNOWN','UNKNOWN','US_BROAD','INTERNATIONAL','REGIONAL','NASDAQ100'):why='與ETF已知主題重疊'
        else:
            picked.append(r);why='ETF優先／同主題去重' if r['kind']=='ETF' else '可觀察財務混合分優先' if r['financial_observed'] else '無財務，僅動能代理補位'
            if r['kind']=='ETF':used.add(b)
            else:industries.add(ind)
        reasons[t]=why
    return picked,reasons

def write(name,rows,fields):
    with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fields,extrasaction='ignore');w.writeheader();w.writerows(rows)

def build_panel():
    raw=LOCAL/'us-complete-market-data-20261107'
    receipts=json.loads((raw/'nyse-reference-receipts.json').read_bytes());receipts.update(json.loads((raw/'master-joins-receipts.json').read_bytes()))
    stamps=('20220927','20240328','20241203');snapshots={};snap_counts={}
    for s in stamps:snapshots[s],snap_counts[s]=read_master(s,receipts)
    old=ROOT/'RESULTS/us-c2-etf-stock-opportunity-continue-20261113/SOURCES.json';proof=json.loads(old.read_bytes());archive_hash=sha(ARCHIVE)
    if archive_hash!=proof['frozen']['archive_sha256']:raise ValueError('archive digest')
    records={};finance_hash={}
    for symbol,meta in proof['historical_pool']['financial_files'].items():
        for base in ('us-m-historical-universe-quality-migration-20261108','us-gim-satellite-defense-matched-20261108'):
            f=LOCAL/base/f"CIK{meta['cik']}.json"
            if f.is_file() and sha(f)==meta['sha256']:
                records[symbol]=financial_records(f);finance_hash[symbol]=meta;break
    records,finance_hash=expand_finance(records,finance_hash)
    eligible=defaultdict(list);rejected=defaultdict(Counter);tsm={};panels={}
    with ZipFile(ARCHIVE) as z:
        members=defaultdict(list)
        for n in z.namelist():members[Path(n).name.lower()].append(n)
        cal=sorted(read_prices(z,members['spy.us.txt'][0]));windows=calendar_windows(cal)
        for p,w in windows.items():
            w['snapshot']=max(s for s in stamps if s<=w['cutoff']);i=cal.index(w['cutoff']);w['days127']=cal[i-126:i+1];w['days20']=cal[i-19:i+1]
        symbols=set().union(*(set(s) for s in snapshots.values()))|{'SPY','QQQ','SMH'}
        for i,symbol in enumerate(sorted(symbols),1):
            match=members.get(symbol.lower()+'.us.txt',[]);bars=read_prices(z,match[0]) if len(match)==1 else {}
            if symbol in ('SPY','QQQ','SMH'):panels[symbol]=bars
            for p,w in windows.items():
                source=snapshots[w['snapshot']].get(symbol)
                if not source:continue
                source=dict(source);source['source_industry']=source['industry'];source['source_sector']=source['sector']
                correction=''
                if symbol=='AFRM' and w['cutoff']>'20230825':correction='FINTECH'
                if symbol=='SEZL' and w['cutoff']>'20250225':correction='FINTECH'
                if symbol=='NUTX' and w['cutoff']>'20240111':correction='HEALTH'
                if correction:
                    source['industry']='Payments and Consumer Credit' if correction=='FINTECH' else 'Healthcare Providers'
                    source['bucket']=correction
                kind=source['kind'];reason=None
                if source['industry']=='Closed End Investments':reason='CLOSED_END_INVESTMENT_COMPANY'
                elif symbol=='ARKW' or (symbol=='ARKF' and p.startswith('2025')):reason='MIXED_ASSET_QUALIFICATION_UNRESOLVED'
                elif len(match)!=1:reason='MISSING_OR_AMBIGUOUS_ARCHIVE'
                elif source['ipo_date'] and source['ipo_date']>w['cutoff'][:4]+'-'+w['cutoff'][4:6]+'-'+w['cutoff'][6:]:reason='IPO_AFTER_CUTOFF'
                elif len(w['days127'])!=127 or any(d not in bars for d in w['days127']):reason='MISSING_127_VALID_SESSIONS'
                else:
                    close=bars[w['cutoff']][3];avg=sum((bars[d][3]*bars[d][4] for d in w['days20']),Z)/20
                    if close<5:reason='ADJUSTED_PRICE_BELOW_5'
                    elif avg<10000000:reason='ADJUSTED_TURNOVER_BELOW_10M'
                if reason:
                    rejected[p][kind+'/'+reason]+=1
                    if symbol=='TSM':tsm[p]={'status':reason}
                    continue
                score=close/bars[w['days127'][0]][3]-ONE;fact=select_financial(records[symbol],date.fromisoformat(f"{w['cutoff'][:4]}-{w['cutoff'][4:6]}-{w['cutoff'][6:]}")) if symbol in records and kind=='STOCK' else None
                observed=bool(fact and fact['status'] in ('ELIGIBLE','NONPOSITIVE_FCF') and fact.get('growth') is not None and fact.get('margin') is not None)
                r={**source,'period':p,'cutoff':w['cutoff'],'entry':w['entry'],'return126':score,'momentum_pct':None,'avg20_dollar_proxy':avg,'close_proxy':close,'financial_observed':observed,'financial_status':fact['status'] if fact else 'N/A' if kind=='ETF' else 'UNKNOWN','filed':str(fact['filed']) if fact else '', 'accession':fact.get('accession','') if fact else '', 'growth':fact['growth'] if observed else None,'fcf_margin':fact['margin'] if observed else None,'growth_pct':None,'fcf_pct':None,'blend_score':None,'review_theme':bucket(source),'risk_note':'調整價量／身分權益及ETF穿透代理未認證'+('；過去動能>=300%，異常待核' if score>=3 else ''),'entry_open':bars.get(w['entry'],(None,))[0], 'mark_close':bars[w['mark']][3] if w['mark'] in bars else None,'exit_open':bars[w['exit']][0] if w['exit'] and w['exit'] in bars else None}
                returns=[bars[b][3]/bars[a][3]-ONE for a,b in zip(w['days127'],w['days127'][1:])]
                mean=sum(returns,Z)/126;vol=(sum(((x-mean)**2 for x in returns),Z)/125).sqrt()*D(252).sqrt()
                r['vol126']=vol;r['risk_score']=max(D(-5),min(D(5),score/max(vol,D('.05'))))
                eligible[p].append(r)
            if i%2000==0:print('read',i,'/',len(symbols),flush=True)
    return eligible,windows,panels,{'snapshots':snap_counts,'filters':{k:dict(v) for k,v in rejected.items()},'archive_sha256':archive_hash,'financial_files':finance_hash}

def expand_finance(records,hashes):
    from tools.replay_second_pit import verified,MIGRATION,HISTORICAL_END
    source=verified(f'RESULTS/{MIGRATION}/SOURCES.json')['companyfacts_receipts']
    migration=verified(f'DATA/local/{MIGRATION}/migration.json')['dates']['2020-01-30']
    mapping=defaultdict(set)
    for fund in migration.values():
        for r in fund['dynamic']['rows']:
            identity=r['identity'];mapping[identity['ticker']].add(identity['cik'])
    for symbol,ciks in mapping.items():
        if symbol in records or symbol in HISTORICAL_END or len(ciks)!=1:continue
        cik=next(iter(ciks));receipt=source.get(cik,{});p=LOCAL/MIGRATION/f'CIK{cik}.json'
        if not p.exists() or receipt.get('status')!='HTTP_200' or sha(p)!=receipt.get('local_sha256'):continue
        payload=json.loads(p.read_bytes())
        if str(payload.get('cik','')).zfill(10)!=str(cik).zfill(10):raise ValueError('CIK identity mismatch')
        records[symbol]=financial_records(p);hashes[symbol]={'cik':cik,'sha256':sha(p),'mapping':'2020-01-30 historical issuer identity; no future continuous-price filter'}
    return records,hashes

def quality(r,gate):
    if r['kind']=='ETF':return True
    if not r['financial_observed']:return False
    if gate=='OBS':return True
    return r['financial_status']=='ELIGIBLE' and r['fcf_margin']>0 and (gate!='Q2' or r['growth']>0)

def rank_rows(rows,score):
    return sorted(rows,key=lambda r:(-r['return126'] if score=='M1' else -r['risk_score'],r['ticker']))

def choose(top,dedup):
    if not dedup:return top[:10]
    picked=[];themes=set();industries=set()
    for r in [a for a in top if a['kind']=='ETF']+[a for a in top if a['kind']=='STOCK']:
        t=r['review_theme'];ind=r['industry']
        if len(picked)>=10:break
        if r['ticker']=='RGC':continue
        if r['kind']=='ETF':
            if t=='UNKNOWN' or t in themes:continue
            themes.add(t)
        else:
            if ind=='UNKNOWN' or ind in industries or (t in themes and t not in ('OTHER_UNKNOWN','UNKNOWN','US_BROAD','INTERNATIONAL','REGIONAL')):continue
            industries.add(ind)
        picked.append(r)
    return picked

def evaluate(method,p,selected,w,cost):
    result=[]
    for label,field,day in [('MARK_CLOSE','mark_close',w['mark']),('NEXT_OPEN_EXIT','exit_open',w['exit'])]:
        values=[]
        for r in selected:
            if r['entry_open'] is not None and r[field] is not None and day:values.append(net_label(r['entry_open'],r[field],day,cost)[1])
        complete=bool(selected) and len(values)==len(selected)
        result.append({'period':p,'method':method,'label':label,'commission_bps':cost,'n':len(selected),'calculated':len(values),'net_proxy':sum(values,Z)/len(values) if complete else None,'partial_mean':sum(values,Z)/len(values) if values else None,'worst_asset':min(values) if values else None,'best_asset':max(values) if values else None,'unverified_rights_count':len(selected)})
    return result

def run():
    panel,windows,bench,provenance=build_panel();methods={}
    for gate in ('OBS','Q1'):
        for score in ('M1','M2'):
            for dedup in (False,True):methods[f'{gate}_{score}_{"DEDUP" if dedup else "PLAIN"}']=(gate,score,dedup)
    methods['Q2_M1_DEDUP']=('Q2','M1',True);methods['ETF_M1_DEDUP']=('ETF','M1',True)
    top_rows=[];rec_rows=[];all_selection=[];elig=[];effects=[];ai=[];counts=[]
    ai_symbols={'TSM','NVDA','AMD','AVGO','MU','INTC','AMAT','ASML','SMH','SOXQ','SOXX','QQQ','QQQM','XLK','IGM','IYW','IXN'}
    large=LOCAL/TASK;large.mkdir(parents=True,exist_ok=True)
    for p,w in windows.items():
        rows=panel[p]
        for r in rows:
            elig.append({'period':p,'ticker':r['ticker'],'kind':r['kind'],'cutoff':w['cutoff'],'financial_status':r['financial_status'],'financial_observed':r['financial_observed'],'filed':r['filed'],'accession':r['accession'],'growth':r['growth'],'fcf_margin':r['fcf_margin'],'Q1':quality(r,'Q1'),'Q2':quality(r,'Q2'),'reason':'ETF independent eligibility' if r['kind']=='ETF' else 'UNKNOWN not admitted as quality' if not r['financial_observed'] else 'observed financial qualification, raw rights not verified','identity':'dated snapshot / historical CIK proxy'})
        counts.append({'period':p,'price_qualified_stock':sum(r['kind']=='STOCK' for r in rows),'price_qualified_etf':sum(r['kind']=='ETF' for r in rows),'observed_stock':sum(r['kind']=='STOCK' and r['financial_observed'] for r in rows),'Q1_stock':sum(r['kind']=='STOCK' and quality(r,'Q1') for r in rows),'Q2_stock':sum(r['kind']=='STOCK' and quality(r,'Q2') for r in rows),'cutoff':w['cutoff'],'entry':w['entry'],'mark':w['mark'],'exit':w['exit']})
        primary=[]
        for method,(gate,score,dedup) in methods.items():
            candidates=[r for r in rows if (r['kind']=='ETF' if gate=='ETF' else quality(r,gate))]
            ranked=rank_rows(candidates,score);top=ranked[:20];selected=choose(top,dedup)
            for i,r in enumerate(selected,1):all_selection.append({'period':p,'method':method,'rank':i,'ticker':r['ticker'],'kind':r['kind'],'score':r['return126'] if score=='M1' else r['risk_score']})
            for cost in (25,50):effects.extend(evaluate(method,p,selected,w,cost))
            if method=='Q1_M1_DEDUP':
                primary=top
                for i,r in enumerate(top,1):top_rows.append({**r,'rank':i,'score':r['return126'],'quality_reason':'ETF獨立股票型資格' if r['kind']=='ETF' else '申報可觀察且正FCF','recommendation_reason':'入選：ETF優先／主題產業去重' if r in selected else '未入：名額／主題或產業重複／待核資格'})
                for i,r in enumerate(selected,1):rec_rows.append({**r,'rank':i,'score':r['return126'],'quality_reason':'ETF獨立資格' if r['kind']=='ETF' else '正FCF率、申報早於截止且150日內','recommendation_reason':'依已固定順位與去重，不代表使用者名單'})
                for name,group in [('PRIMARY_TOP20',top),('PRIMARY_MOM_TOP10',top[:10])]:
                    for cost in (25,50):effects.extend(evaluate(name,p,group,w,cost))
        for t in sorted(ai_symbols):
            r=next((r for r in rows if r['ticker']==t),None)
            qualified=bool(r and quality(r,'Q1'));pool=rank_rows([r for r in rows if quality(r,'Q1')],'M1')
            ai.append({'period':p,'ticker':t,'price_available':bool(r),'quality_eligible':qualified,'financial_status':r['financial_status'] if r else 'NOT_IN_PRICE_POOL','quality_rank':next((i for i,a in enumerate(pool,1) if a['ticker']==t),None),'in_top20':any(a['ticker']==t for a in primary),'reason':'SOXX explicit exclusion' if t=='SOXX' else '財務或歷史身分／價量不足' if not qualified else '按共同126日尺度排名，不保送'})
        for ticker,bars in bench.items():
            s={'ticker':ticker,'entry_open':bars[w['entry']][0] if w['entry'] in bars else None,'mark_close':bars[w['mark']][3] if w['mark'] in bars else None,'exit_open':bars[w['exit']][0] if w['exit'] and w['exit'] in bars else None}
            for cost in (25,50):effects.extend(evaluate(ticker,p,[s],w,cost))
    fields=['period','rank','ticker','kind','name','name_zh','industry','review_theme','score','return126','vol126','risk_score','financial_status','filed','accession','growth','fcf_margin','quality_reason','recommendation_reason','avg20_dollar_proxy','snapshot','risk_note']
    write('TOP20.csv',top_rows,fields);write('TOP10.csv',rec_rows,fields)
    for n,rs in [('ELIGIBILITY.csv',elig),('COUNTS.csv',counts),('PAIRED_EFFECTS.csv',effects),('METHOD_SELECTIONS.csv',all_selection),('AI_SEMICONDUCTOR_REASONS.csv',ai)]:write(n,rs,list(rs[0]))
    write('USER_CHOICES.csv',[{'period':p,'focus':'','final_list':''} for p in windows],['period','focus','final_list'])
    provenance.update(methods=methods,round=1,history_window='2024Q1-2025Q4; earlier historical universe not backfilled',prices_read_through='2025-12-31',hypotheses_count=10,protocol_sha256=sha(OUT/'PROTOCOL.md'))
    (OUT/'SOURCES.json').write_text(json.dumps(provenance,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('round1',len(top_rows),len(rec_rows),'financial mappings',len(provenance['financial_files']))
if __name__=='__main__':run()
