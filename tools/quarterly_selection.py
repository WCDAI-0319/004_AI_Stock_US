"""Frozen eight-quarter exploratory selection; never read 2026 OHLCV."""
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

TASK='us-quarterly-top20-top10-selection-20261116';OUT=ROOT/'RESULTS'/TASK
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

def main():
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
                eligible[p].append(r)
            if i%2000==0:print('read',i,'/',len(symbols),flush=True)
    top_rows=[];rec_rows=[];class_rows=[];effect=[];details=[];summaries={};method_rows=[]
    for p,w in windows.items():
        rows=eligible[p];covered=[r for r in rows if r['kind']=='STOCK' and r['financial_observed']]
        mp=percentiles({r['ticker']:r['return126'] for r in covered});gp=percentiles({r['ticker']:r['growth'] for r in covered});fp=percentiles({r['ticker']:r['fcf_margin'] for r in covered})
        for r in rows:
            if r['financial_observed']:
                t=r['ticker'];r.update(growth_pct=gp[t],fcf_pct=fp[t],blend_score=D('.70')*mp[t]+D('.15')*(gp[t]+fp[t]))
        ranked=combined(rows);top=ranked[:20];picked,reasons=recommend(top)
        for r in top:r['top20_reason']='類別內126日動能百分位合併前20';r['top10_reason']=reasons[r['ticker']];r['recommended']=r in picked
        for n,r in enumerate(picked,1):rec_rows.append({**r,'recommendation_rank':n})
        top_rows.extend(top)
        for kind in ('ETF','STOCK'):
            part=sorted((r for r in rows if r['kind']==kind),key=lambda r:(-r['return126'],r['ticker']))
            for n,r in enumerate(part[:20],1):class_rows.append({**r,'asset_rank':n})
            if kind=='STOCK' and any(r['ticker']=='TSM' for r in part):tsm[p]={'status':'QUALIFIED','asset_rank':next(n for n,r in enumerate(part,1) if r['ticker']=='TSM'),'source':next(r['security_class'] for r in part if r['ticker']=='TSM')}
        common=[r for r in rows if r['kind']=='ETF' or r['financial_observed']]
        cover_rank=combined(common);blend_rank=combined(common,True);cover_top=cover_rank[:20];blend_top=blend_rank[:20];cover_rec,_=recommend(cover_top);blend_rec,_=recommend(blend_top)
        groups={'ALL_TOP20':top,'ALL_MOM_TOP10':ranked[:10],'ALL_RESEARCH_TOP10':picked,'COVERED_MOM_TOP10':cover_rank[:10],'COVERED_BLEND_TOP10':blend_rank[:10],'COVERED_MOM_DEDUP':cover_rec,'COVERED_BLEND_DEDUP':blend_rec}
        for name,selection in groups.items():
            for n,r in enumerate(selection,1):method_rows.append({'period':p,'method':name,'selection_rank':n,'ticker':r['ticker'],'kind':r['kind'],'score':r['combined_score'],'financial_status':r['financial_status'],'filed':r['filed']})
        for ticker,b in panels.items():
            groups[ticker]=[{'ticker':ticker,'kind':'ETF','entry_open':b.get(w['entry'],(None,))[0],'mark_close':b[w['mark']][3] if w['mark'] in b else None,'exit_open':b[w['exit']][0] if w['exit'] and w['exit'] in b else None}]
        for method,selection in groups.items():
            for label,pricefield,day in [('MARK_CLOSE','mark_close',w['mark']),('NEXT_OPEN_EXIT','exit_open',w['exit'])]:
                for commission in (25,50):
                    values=[];gross_values=[]
                    for r in selection:
                        start=r['entry_open'];end=r[pricefield];gross=net=None
                        if start is not None and end is not None and day:gross,net=net_label(start,end,day,commission);values.append(net);gross_values.append(gross)
                        details.append({'period':p,'method':method,'label':label,'commission_bps':commission,'slippage_bps':10,'ticker':r['ticker'],'entry_day':w['entry'],'entry_open_proxy':start,'endpoint_day':day,'endpoint_price_proxy':end,'gross_proxy':gross,'net_proxy':net,'status':'CALCULABLE_PRICE_PROXY_RIGHTS_UNVERIFIED' if net is not None else 'UNKNOWN_UNMATURED' if not day else 'UNKNOWN_PRICE','rights_verified':False})
                    full=len(selection)>0 and len(values)==len(selection)
                    item={'period':p,'method':method,'label':label,'commission_bps':commission,'slippage_bps':10,'n_total':len(selection),'n_calculable':len(values),'unverified_rights':len(selection),'complete_net_proxy':sum(values,Z)/len(values) if full else None,'partial_net_mean':sum(values,Z)/len(values) if values else None,'complete_gross_proxy':sum(gross_values,Z)/len(values) if full else None,'positive_fraction_proxy':D(sum(v>0 for v in values))/len(values) if values else None,'min_net_proxy':min(values) if values else None,'max_net_proxy':max(values) if values else None,'status':'COMPLETE_PRICE_PROXY_ONLY' if full else 'UNKNOWN_INCOMPLETE'}
                    effect.append(item)
        summaries[p]={'dates':{k:v for k,v in w.items() if not k.startswith('days')},'qualified_etf':sum(r['kind']=='ETF' for r in rows),'qualified_stock':sum(r['kind']=='STOCK' for r in rows),'financial_stock_observed':len(covered),'top20':len(top),'top10':len(picked),'etf_in_top20':sum(r['kind']=='ETF' for r in top),'TSM':tsm[p],'filters':dict(rejected[p])}
    fields=['period','rank','ticker','kind','name_zh','name','venue','security_class','sector','source_sector','industry','source_industry','review_theme','cutoff','entry','snapshot','source_id','cusip','return126','momentum_pct','combined_score','growth','fcf_margin','growth_pct','fcf_pct','blend_score','financial_observed','financial_status','filed','accession','avg20_dollar_proxy','close_proxy','top20_reason','recommended','top10_reason','risk_note']
    write('TOP20.csv',top_rows,fields);write('TOP10.csv',rec_rows,['recommendation_rank',*fields]);write('ASSET_TOP20.csv',class_rows,['asset_rank',*fields]);write('METHOD_SELECTIONS.csv',method_rows,list(method_rows[0]));write('EFFECTS.csv',effect,list(effect[0]));write('LABELS.csv',details,list(details[0]));write('USER_CHOICES.csv',[{'period':p,'user_focus':'','user_final_list':''} for p in windows],['period','user_focus','user_final_list'])
    sources={'summary':summaries,'snapshots':snap_counts,'archive_sha256':archive_hash,'master_receipts':{f'nyse-security-master-{s}.txt':receipts[f'nyse-security-master-{s}.txt'] for s in stamps},'financial_files':finance_hash,'financial_source_count':len(records),'finance_mapping_scope':'ONLY_VERIFIED_EXISTING_MAPPING_NOT_FULL_MARKET','prices_read_through':'2025-12-31','universe':'RETROSPECTIVE_DATED_SNAPSHOT_ADJUSTED_PROXY','protocol_sha256':sha(OUT/'PROTOCOL.md'),'predecessor_sources_sha256':sha(old),'execution_kind':'FIXED_HOLD_SELECTION_PROXY_NOT_CONTINUOUS_ACCOUNT'}
    (OUT/'SOURCES.json').write_text(json.dumps(sources,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(summaries,ensure_ascii=True,indent=2))
if __name__=='__main__':main()
