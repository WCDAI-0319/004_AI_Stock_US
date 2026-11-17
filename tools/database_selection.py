"""Selections from the local observation database; all gaps stay explicit."""
import csv,json,hashlib
from collections import defaultdict,Counter
from datetime import date
from decimal import Decimal as D
from tools.historical_research_db import connect,OUT,CACHE,ROOT
from tools.database_financial import get_contexts,select_contexts,legacy_records
from tools.database_catalog import tags
from tools.build_expanded_menu import etf_allowed,stock_bucket,theme_bucket,VENUES,ZH
from tools.quality_first import net_label,choose as old_choose
from CODE.gim_satellite_inputs import financial_records,select_financial

Z=D(0);ONE=D(1)
def write(n,rs,fields=None):
    with (OUT/n).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields or list(rs[0]),extrasaction='ignore');w.writeheader();w.writerows(rs)
def load_csv(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def universe(c,stamp,catalog,source_limit=2147483647):
    result={};counts=Counter();ambiguous=set()
    for payload, in c.execute("SELECT payload FROM observations WHERE kind='security_master' AND observed_day=? AND source_id<=?",(stamp,source_limit)):
        v=json.loads(payload);r=v['source_fields'];t=r[2].strip();kind='ETF' if r[8]=='ETF' else 'STOCK'
        if t in ambiguous:continue
        counts['raw']+=1
        if r[9]!='N' or r[11] not in VENUES:counts['test_or_venue']+=1;continue
        if kind=='STOCK' and (r[8] not in ('A','H') or r[11] not in ('Q','N')):counts['type_excluded']+=1;continue
        if kind=='STOCK' and (r[104]=='Closed End Investments' or any(w in r[6].upper() for w in ('PREFERRED','WARRANT','RIGHTS',' UNIT','ETF'))):counts['fund_or_other_instrument']+=1;continue
        legacy=etf_allowed(t,r[5]+' '+r[6]+' '+r[87],r[95].strip(),r[86].strip())
        corrected=kind=='ETF' and t in catalog and not r[95].strip() and etf_allowed(t,r[5]+' EQUITY', 'EQUITY',r[86].strip())
        if kind=='ETF' and not (legacy or corrected):counts['ETF_scope_unknown_or_excluded']+=1;continue
        if t=='ARKW' or (t=='ARKF' and stamp>='20241203'):counts['mixed_asset_isolated']+=1;continue
        fine,coarse,multi=tags(r[5]+' '+r[6],r[104],kind);old=theme_bucket(r[5]+' '+r[6]) if kind=='ETF' else stock_bucket(r[101],r[104])
        if fine=='OTHER_UNKNOWN':fine=old
        if coarse=='OTHER_UNKNOWN':coarse={'SEMICONDUCTOR':'TECH','NASDAQ100':'TECH','TECH':'TECH','GOLD_MINERS':'RESOURCE','SILVER_MINERS':'RESOURCE','URANIUM':'RESOURCE','UTILITIES':'POWER','US_BROAD':'BROAD','INTERNATIONAL':'REGIONAL','HEALTH':'HEALTH','FINANCIAL':'FINANCIAL','ENERGY':'ENERGY','INDUSTRIAL':'INDUSTRIAL'}.get(old,r[101] if kind=='STOCK' and r[101] else 'UNKNOWN')
        row={'ticker':t,'kind':kind,'name':r[5].strip(),'name_zh':ZH.get(t,''),'industry':r[104] or 'UNKNOWN','sector':r[101] or 'UNKNOWN','review_theme':fine,'coarse_group':coarse,'legacy_theme':old,'tags':';'.join(multi),'venue':VENUES[r[11]],'security_class':'ADR/ADS' if r[8]=='H' else kind,'source_security_id':r[0],'cusip':r[3],'snapshot':stamp,'scope_reason':'PRIOR_EQUITY_CATALOG_AND_HISTORICAL_ETF_IDENTITY' if corrected and not legacy else 'MASTER_AND_CONSERVATIVE_SCOPE','ipo':r[70]}
        if t in result and result[t]['cusip']!=row['cusip']:counts['identity_ambiguous']+=1;result.pop(t,None);ambiguous.add(t);continue
        result[t]=row
    return result,dict(counts)
def bars(c,t,source_limit=2147483647):
    b={}
    for day,payload in c.execute("SELECT observed_day,payload FROM observations WHERE kind='price' AND json_extract(payload,'$.ticker')=? AND observed_day<='20251231' AND source_id<=? ORDER BY observed_day,source_id",(t,source_limit)):
        if not day:continue
        r=json.loads(payload)
        try:o,h,l,cl,v=(D(r[k]) for k in ('o','h','l','c','v'))
        except Exception:continue
        if Z<l<=min(o,cl)<=max(o,cl)<=h and v>0:b[day]=(o,h,l,cl,v)
    return b
def select(top,policy):
    if policy=='A':return old_choose(top,True)
    chosen=[];groups=Counter()
    for r in top:
        g=r['coarse_group'] if policy=='B' else r['legacy_theme']
        if len(chosen)>=10:break
        if r['ticker']=='RGC' or g in ('UNKNOWN','OTHER_UNKNOWN') or groups[g]>=3:continue
        chosen.append(r);groups[g]+=1
    return chosen
def main(source_limit=2147483647):
    c=connect();limit=min(source_limit,c.execute('SELECT max(id) FROM sources').fetchone()[0])
    catalog={r['ticker'] for r in load_csv(ROOT/'RESULTS/us-four-halfyear-ranking-extract-20261113/RANKINGS.csv') if r['type']=='ETF'}
    masters={};mastercounts={}
    for s in ('20220927','20240328','20241203'):masters[s],mastercounts[s]=universe(c,s,catalog,limit)
    mappings=json.loads((CACHE/'issuer-mappings.json').read_bytes());oldmap=json.loads((ROOT/'RESULTS/us-quarterly-quality-first-longrun-20261117/SOURCES.json').read_bytes())['financial_files'];oldrecords={};newcontexts={}
    for t,m in oldmap.items():
        row=c.execute("SELECT id FROM sources WHERE kind='financial_context_v2' AND sha=? AND id<=?",(m['sha256'],limit)).fetchone()
        if row:oldrecords[t]=legacy_records(get_contexts(c,m['cik'],row[0]))
    for t in set(mappings)-set(oldmap):
        row=c.execute("SELECT id FROM sources WHERE kind='financial_context_v2' AND sha=? AND id<=?",(mappings[t]['sha256'],limit)).fetchone()
        if row:newcontexts[t]=get_contexts(c,mappings[t]['cik'],row[0])
    cal=sorted(bars(c,'SPY',limit));windows={};coverage=[]
    for y in range(2021,2026):
        for q in range(1,5):
            start=f'{y}{q*3-2:02d}01';end=f'{y+1}0101' if q==4 else f'{y}{q*3+1:02d}01';ds=[d for d in cal if start<=d<end];entry=ds[0];i=cal.index(entry);cut=cal[i-1];available=[s for s in masters if s<=cut];p=f'{y}Q{q}'
            if not available:coverage.append({'period':p,'coverage':'NO_BROAD_DATED_MASTER','snapshot':'UNKNOWN','raw':None,'price_eligible':None,'financial_observed':None,'quality_qualified':None});continue
            after=[d for d in cal if d>=end];windows[p]={'entry':entry,'cutoff':cut,'mark':ds[-1],'exit':after[0] if after else None,'snapshot':max(available),'prior':cal[i-127:i],'last20':cal[i-20:i],'days':ds}
    eligible=defaultdict(list);funnel=[];rejected=defaultdict(Counter);focus={'QQQ','QQQM','TSM','ASML','NVDA','AMD','AVGO','SMH','SOXQ','SOXX','SLVP','GDXJ','SIL','URA'};diagnostic=[];calendar_bench={s:bars(c,s,limit) for s in ('SPY','QQQ','SMH')}
    symbols=set().union(*(set(v) for v in masters.values()));processed=0
    for t in sorted(symbols):
        b=bars(c,t,limit);processed+=1
        for p,w in windows.items():
            source=masters[w['snapshot']].get(t)
            if not source:continue
            # Preserve the predecessor's already evidenced historical sector corrections.
            correction=({'AFRM':('20230825','FINTECH','FINANCIAL','Payments and Consumer Credit'),
                         'SEZL':('20250225','FINTECH','FINANCIAL','Payments and Consumer Credit'),
                         'NUTX':('20240111','HEALTH','HEALTH','Healthcare Providers')}).get(t)
            if correction and w['cutoff']>correction[0]:
                source=dict(source,review_theme=correction[1],legacy_theme=correction[1],coarse_group=correction[2],industry=correction[3],scope_reason=source['scope_reason']+'; PRIOR_HISTORICAL_SEC_SECTOR_CORRECTION')
            reason=''
            if len(w['prior'])!=127 or any(d not in b for d in w['prior']):reason='MISSING_127_VALID_BARS'
            else:
                cl=b[w['cutoff']][3];adv=sum((b[d][3]*b[d][4] for d in w['last20']),Z)/20
                if cl<5:reason='ADJUSTED_PRICE_BELOW_5'
                elif adv<10000000:reason='ADJUSTED_TURNOVER_BELOW_10M'
                elif source['ipo'] and source['ipo']>w['cutoff'][:4]+'-'+w['cutoff'][4:6]+'-'+w['cutoff'][6:]:reason='IPO_AFTER_CUTOFF'
            if reason:
                rejected[p][reason]+=1
                if t in focus:diagnostic.append({'period':p,'ticker':t,'stage':reason,'financial_status':'NOT_EVALUATED','quality_rank':None,'in_top20':False,'in_top10':False,'reason':reason})
                continue
            day=date.fromisoformat(w['cutoff'][:4]+'-'+w['cutoff'][4:6]+'-'+w['cutoff'][6:]);fact=select_financial(oldrecords[t],day) if t in oldrecords else select_contexts(newcontexts[t],day) if t in newcontexts else None
            if fact and t in oldrecords:fact=dict(fact,form=oldrecords[t][fact['accession']][1],unit='USD')
            observed=bool(fact and fact['status'] in ('ELIGIBLE','NONPOSITIVE_FCF') and fact.get('margin') is not None and fact.get('growth') is not None);good=source['kind']=='ETF' or (observed and fact['margin']>0 and t!='RGC');score=cl/b[w['prior'][0]][3]-ONE;rr=[b[y][3]/b[x][3]-ONE for x,y in zip(w['prior'],w['prior'][1:])];mean=sum(rr,Z)/126;vol=(sum(((v-mean)**2 for v in rr),Z)/125).sqrt()*D(252).sqrt()
            r={**source,'period':p,'cutoff':w['cutoff'],'entry':w['entry'],'return126':score,'risk_score':max(D(-5),min(D(5),score/max(vol,D('.05')))),'financial_status':'N/A' if source['kind']=='ETF' else fact['status'] if fact else 'UNKNOWN_NO_MAPPED_SOURCE','financial_observed':observed,'quality':good,'old_coverage':t in oldmap,'filed':str(fact.get('filed','')) if fact else '', 'form':fact.get('form','10-K/10-Q') if fact else '', 'unit':fact.get('unit','USD') if fact else '', 'period_start':str(fact.get('period_start',fact.get('start',''))) if fact else '', 'period_end':str(fact.get('period_end',fact.get('period',''))) if fact else '', 'growth':fact['growth'] if observed else None,'fcf_margin':fact['margin'] if observed else None,'avg20_dollar_proxy':adv,'entry_open':b[w['entry']][0] if w['entry'] in b else None,'mark_close':b[w['mark']][3] if w['mark'] in b else None,'exit_open':b[w['exit']][0] if w['exit'] and w['exit'] in b else None,'limitation':'ADJUSTED_PRICE_AND_LIFECYCLE_PROXY; RAW_RIGHTS_UNKNOWN; ETF_LOOKTHROUGH_UNKNOWN'}
            eligible[p].append(r)
        if processed%2000==0:print('database symbols',processed,flush=True)
    methods={'OLD_M1_A':('old','M1','A'),'OLD_M2_A':('old','M2','A'),'NEW_M1_A':('new','M1','A'),'NEW_M2_A':('new','M2','A'),'NEW_M1_B':('new','M1','B'),'NEW_M2_B':('new','M2','B'),'OBS_M1_B':('obs','M1','B'),'NEW_M1_LEGACY_GROUP':('new','M1','L'),'ETF_ONLY':('etf','M1','B')};tops=[];recs=[];historytops=[];selections=[];effects=[];leadership=[];identity=[]
    from tools.quality_first import evaluate
    for p,w in windows.items():
        rows=eligible[p];coverage.append({'period':p,'coverage':'DATED_MASTER_PROXY','snapshot':w['snapshot'],'raw':mastercounts[w['snapshot']]['raw'],'price_eligible':len(rows),'financial_observed':sum(r['kind']=='STOCK' and r['financial_observed'] for r in rows),'quality_qualified':sum(r['kind']=='STOCK' and r['quality'] for r in rows)})
        primary=[];picked=[];ranking=[]
        for method,(pool,score,policy) in methods.items():
            candidates=[r for r in rows if (r['kind']=='ETF' or (r['financial_observed'] if pool=='obs' else r['quality'])) and (pool!='old' or r['kind']=='ETF' or r['old_coverage']) and (pool!='etf' or r['kind']=='ETF')]
            ranked=sorted(candidates,key=lambda r:(-r['return126'] if score=='M1' else -r['risk_score'],r['ticker']));top=ranked[:20];choice=select(top,policy)
            for n,r in enumerate(choice,1):selections.append({'period':p,'method':method,'rank':n,'ticker':r['ticker'],'kind':r['kind'],'coarse_group':r['coarse_group'],'score':r['return126'] if score=='M1' else r['risk_score']})
            for cost in (25,50):effects.extend(evaluate(method,p,choice,w,cost))
            if method=='NEW_M1_B':
                primary=top;picked=choice;ranking=ranked;groups=Counter()
                for n,r in enumerate(top,1):
                    why='SELECTED_QUALITY_AND_SCORE_COMPETITION' if r in choice else 'COARSE_GROUP_CAP_3' if groups[r['coarse_group']]>=3 else 'UNKNOWN_RISK_GROUP' if r['coarse_group'] in ('UNKNOWN','OTHER_UNKNOWN') else 'TOP10_CAPACITY'
                    if r in choice:groups[r['coarse_group']]+=1
                    historytops.append(dict(r,rank=n,selection_reason=why))
                    if p[:4] in ('2024','2025'):tops.append(dict(r,rank=n,selection_reason=why))
                for n,r in enumerate(choice,1):
                    if p[:4] in ('2024','2025'):recs.append(dict(r,rank=n,selection_reason='QUALITY_GATE_THEN_COMMON_SCORE; ETF_AND_STOCK_COMPETE'))
                for m,s in [('PRIMARY_TOP20',top),('PRIMARY_PLAIN_TOP10',top[:10])]:
                    for cost in (25,50):effects.extend(evaluate(m,p,s,w,cost))
        selected={r['ticker'] for r in picked};topset={r['ticker'] for r in primary}
        bygroup=defaultdict(list)
        for r in rows:
            stage='QUALITY_SOURCE_UNKNOWN' if r['kind']=='STOCK' and not r['financial_observed'] else 'QUALITY_GATE_FAILED' if not r['quality'] else 'RANK_BELOW_TOP20' if r['ticker'] not in topset else 'TOP20_NOT_TOP10' if r['ticker'] not in selected else 'SELECTED'
            funnel.append({'period':p,'ticker':r['ticker'],'kind':r['kind'],'group':r['coarse_group'],'data':'PRICE_AVAILABLE','financial_status':r['financial_status'],'quality':r['quality'],'stage':stage,'forward_proxy':(r['mark_close']/r['entry_open']-1) if r['mark_close'] and r['entry_open'] else None})
            bygroup[r['coarse_group']].append(r)
            if r['ticker'] in focus:diagnostic.append({'period':p,'ticker':r['ticker'],'stage':stage,'financial_status':r['financial_status'],'quality_rank':next((n for n,x in enumerate(ranking,1) if x['ticker']==r['ticker']),None),'in_top20':r['ticker'] in topset,'in_top10':r['ticker'] in selected,'filed':r['filed'],'form':r['form'],'unit':r['unit'],'period_start':r['period_start'],'period_end':r['period_end'],'reason':r['scope_reason']+'; '+('COARSE_GROUP_CAP_3' if stage=='TOP20_NOT_TOP10' and sum(x['coarse_group']==r['coarse_group'] for x in picked)>=3 else stage)+'; '+r['limitation']})
        from statistics import median
        for g,rs in bygroup.items():
            future=[r['mark_close']/r['entry_open']-1 for r in rs if r['mark_close'] and r['entry_open']]
            leadership.append({'period':p,'group':g,'source_count':len(rs),'prior126_median':median(r['return126'] for r in rs),'prior_positive_breadth':D(sum(r['return126']>0 for r in rs))/len(rs),'in_primary_top20':sum(r['ticker'] in topset for r in rs),'in_primary_top10':sum(r['ticker'] in selected for r in rs),'future_gross_median_diagnostic_only':median(future) if future else None,'future_price_count':len(future),'limit':'Security counts may duplicate ETF lookthrough; future label is diagnosis only'})
        for t in focus:
            if not any(r['ticker']==t for r in rows) and not any(r['period']==p and r['ticker']==t for r in diagnostic):diagnostic.append({'period':p,'ticker':t,'stage':'MASTER_SCOPE_EXCLUDED_OR_MISSING','financial_status':'UNKNOWN','quality_rank':None,'in_top20':False,'in_top10':False,'reason':'SOXX explicit exclusion' if t=='SOXX' else 'Check master scope counters; do not silently treat as unprofitable'})
        for t,b in calendar_bench.items():
            r={'entry_open':b[w['entry']][0] if w['entry'] in b else None,'mark_close':b[w['mark']][3] if w['mark'] in b else None,'exit_open':b[w['exit']][0] if w['exit'] and w['exit'] in b else None}
            for cost in (25,50):effects.extend(evaluate(t,p,[r],w,cost))
    fields=['period','rank','ticker','kind','name','name_zh','security_class','review_theme','coarse_group','tags','snapshot','source_security_id','cusip','scope_reason','cutoff','entry','financial_status','filed','form','unit','period_start','period_end','growth','fcf_margin','return126','risk_score','avg20_dollar_proxy','selection_reason','limitation']
    write('TOP20.csv',tops,fields);write('TOP10.csv',recs,fields);write('HISTORICAL_TOP20.csv',historytops,fields)
    for n,r in [('COVERAGE.csv',sorted(coverage,key=lambda r:r['period'])),('SELECTION_FUNNEL.csv',funnel),('LEADERSHIP.csv',leadership),('PAIRED_EFFECTS.csv',effects),('METHOD_SELECTIONS.csv',selections)]:write(n,r)
    write('DIAGNOSTICS.csv',diagnostic,['period','ticker','stage','financial_status','quality_rank','in_top20','in_top10','filed','form','unit','period_start','period_end','reason'])
    write('USER_CHOICES.csv',[{'period':p,'focus':'','final_list':''} for p in windows if p[:4] in ('2024','2025')])
    sources={'source_id_limit':limit,'database_sources':[list(r) for r in c.execute('SELECT id,sha,kind,uri FROM sources WHERE id<=? ORDER BY id',(limit,))],'master_filters':mastercounts,'price_filters':{p:dict(v) for p,v in rejected.items()},'new_financial_originals':json.loads((CACHE/'new-financial-receipts.json').read_bytes()),'methods':methods,'breadth_prices_read_through':'2025-12-31','scope':'13 broad dated-master quarters; earlier periods explicitly unavailable; 8 main tables','protocol_sha256':hashlib.sha256((OUT/'PROTOCOL.md').read_bytes()).hexdigest()}
    (OUT/'SOURCES.json').write_text(json.dumps(sources,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');c.close();print('completed',len(windows),'broad quarters',len(tops),len(recs),'recommendations')
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--source-limit',type=int,default=2147483647);main(p.parse_args().source_limit)
