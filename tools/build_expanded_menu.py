"""Historical snapshot menus. Never inspect prices beyond 2025-06-30."""
import csv,hashlib,json,re
from collections import Counter,defaultdict
from decimal import Decimal as D
from pathlib import Path
from zipfile import ZipFile
from tools.attribute_nine_stock import ROOT,digest
from tools.evaluate_watchlist_timing import LOCAL
from tools.replay_gim_timing import ARCHIVE

TASK='us-halfyear-expanded-candidate-menu-20261114'
OUT=ROOT/'RESULTS'/TASK
RAW=LOCAL/'us-complete-market-data-20261107/raw'
PERIODS={'2024-H1':('2023-12-29','2024-01-02','20220927'),'2024-H2':('2024-06-28','2024-07-01','20240328'),'2025-H1':('2024-12-31','2025-01-02','20241203'),'2025-H2':('2025-06-30','2025-07-01','20241203')}
VENUES={'N':'NYSE','Q':'NASDAQ','P':'NYSE Arca','Z':'Cboe BZX','A':'NYSE American'}
ZH={'SPY':'標普500 ETF','QQQ':'納斯達克100 ETF','QQQM':'納斯達克100 ETF','SMH':'半導體 ETF','TSM':'台積電','NVDA':'輝達','AMD':'超微','LLY':'禮來','NVO':'諾和諾德','MSFT':'微軟','AAPL':'蘋果','AMZN':'亞馬遜','META':'Meta','GOOGL':'谷歌 A','GOOG':'谷歌 C','TSLA':'特斯拉','VRT':'維諦','ETN':'伊頓','AMGN':'安進','BNTX':'BioNTech','NLR':'鈾與核能 ETF','SPCX':'SPAC 與新上市 ETF'}
SECTORS={'Technology':'科技','Health Care':'醫療保健','Industrials':'工業','Utilities':'公用事業','Financials':'金融','Consumer Discretionary':'非必需消費','Consumer Staples':'必需消費','Energy':'能源','Basic Materials':'原物料','Real Estate':'不動產','Telecommunications':'電信','Consumer Goods':'消費品','Consumer Services':'消費服務'}
BAN=(' LEVERAGED',' INVERSE',' ULTRA',' SHORT ',' BEAR ',' BULL 2X',' BULL 3X',' 2X',' 3X',' -1X',' -2X',' -3X',' 1.5X',' TREASURY',' TREASURIES',' BOND',' FIXED INCOME',' MORTGAGE',' MUNICIPAL',' BITCOIN',' CRYPTO',' ETHEREUM',' CURRENCY',' COMMODIT',' FUTURES',' PHYSICAL GOLD',' GOLD TRUST',' GOLD SHARES',' GOLD BULLION',' SILVER TRUST',' MONEY MARKET',' T-BILL',' COVERED CALL',' OPTION INCOME',' BUFFER ETF',' LEVERAGE')
POS=(' EQUITY',' EQUITIES',' STOCK',' S&P',' NASDAQ',' RUSSELL',' MSCI',' DOW JONES',' DIVIDEND',' SECTOR',' TECHNOLOGY',' SEMICONDUCTOR',' BIOTECH',' HEALTH CARE',' HEALTHCARE',' PHARMA',' GENOMIC',' INTERNET',' ROBOTIC',' ARTIFICIAL INTELLIGENCE',' INFRASTRUCTURE',' CLEAN ENERGY',' UTILITIES',' INDUSTRIAL',' INTERNATIONAL',' EMERGING MARKETS',' DEVELOPED MARKETS',' NASDAQ-100',' URANIUM',' NUCLEAR',' SOLAR',' AI ',' CYBER',' CLOUD',' SOFTWARE',' INNOVATION',' SPACE',' VANGUARD TOTAL')

def etf_allowed(ticker,name,asset,leverage):
    t=' '+re.sub(r'[^A-Z0-9.+-]+',' ',name.upper())+' '
    if ticker=='SOXX' or (leverage and leverage.strip().lower() not in ('1x','1.0x')):return False
    if any(x in t for x in BAN):return False
    return asset=='EQUITY' or (not asset and any(x in t for x in POS))

def cutoff_history(rows,cutoff):return [r for r in rows if r[0]<=cutoff]

def theme_bucket(name):
    t=name.upper()
    if any(x in t for x in ('SEMICONDUCTOR',' MICROCHIP',' CHIP ETF')):return 'SEMICONDUCTOR'
    if 'NASDAQ 100' in t or 'NASDAQ-100' in t or 'QQQ' in t:return 'NASDAQ100'
    if any(x in t for x in ('BIOTECH','HEALTH','PHARMA','GENOM','CANCER','MEDICAL','DRUG')):return 'HEALTH'
    if any(x in t for x in ('ARTIFICIAL INTELLIGENCE','TECHNOLOGY',' TECH ','INTERNET',' ROBOT','CYBER','SOFTWARE','CLOUD','INNOVATION')):return 'TECH'
    if any(x in t for x in ('UTILIT','NUCLEAR','URANIUM','ELECTRICITY','POWER GRID')):return 'UTILITIES'
    if any(x in t for x in ('ENERGY','SOLAR','OIL','GAS ')):return 'ENERGY'
    if any(x in t for x in ('FINANCIAL','BANK','INSURANCE')):return 'FINANCIAL'
    if any(x in t for x in ('INDUSTRIAL','INFRASTRUCTURE','AEROSPACE')):return 'INDUSTRIAL'
    if any(x in t for x in ('S&P 500','TOTAL STOCK MARKET','RUSSELL 1000','US TOTAL MARKET')):return 'US_BROAD'
    if any(x in t for x in ('EMERGING MARKET','DEVELOPED MARKET','INTERNATIONAL','MSCI EAFE','MSCI WORLD','GLOBAL')):return 'INTERNATIONAL'
    return 'OTHER_UNKNOWN'

def stock_bucket(sector,industry):
    t=(sector+' '+industry).upper()
    if 'SEMICONDUCTOR' in t:return 'SEMICONDUCTOR'
    for word,bucket in [('HEALTH','HEALTH'),('TECHNOLOGY','TECH'),('ENERGY','ENERGY'),('FINANCIAL','FINANCIAL'),('UTILIT','UTILITIES'),('INDUSTRIAL','INDUSTRIAL')]:
        if word in t:return bucket
    return 'OTHER_UNKNOWN'

def recommend(etfs,stocks):
    result=[];used=set();sector_used=set()
    for r in etfs:
        if len(result)>=5:break
        if r['bucket'] in used:continue
        result.append(r);used.add(r['bucket'])
    stock_count=0
    for r in stocks:
        if len(result)>=10 or stock_count>=5:break
        if r['sector_key'] in sector_used:continue
        if r['bucket'] in used and r['bucket'] not in ('NASDAQ100','US_BROAD','INTERNATIONAL','OTHER_UNKNOWN'):continue
        result.append(r);sector_used.add(r['sector_key']);stock_count+=1
    return result

def source_file(stamp):return RAW/f'nyse-security-master-{stamp}.txt'
def field_name(r):
    a=r[5].strip();b=r[6].strip()
    if r[8].strip()=='ETF' and b.upper()!='ETF' and any(word in b.upper() for word in (' ETF',' FUND',' TRUST')):return b
    return a or b

def read_master(stamp,receipts):
    p=source_file(stamp);expected=receipts[p.name]['sha256']
    if digest(p)!=expected:raise ValueError('master digest mismatch '+stamp)
    groups=defaultdict(list);counts=Counter()
    with p.open(encoding='latin-1',newline='') as f:
        for r in csv.reader(f,delimiter='|'):
            if len(r)<121 or not r[0].strip().isdigit():raise ValueError('bad master row')
            counts['source_rows']+=1;symbol=r[2].strip().upper();typ=r[8].strip();market=r[11].strip()
            if r[9].strip()!='N':counts['test_or_unknown']+=1;continue
            if not re.fullmatch(r'[A-Z][A-Z0-9]{0,5}',symbol):counts['symbol_format_excluded']+=1;continue
            if typ in ('A','H') and market in ('Q','N'):
                name=field_name(r);desc=r[6].upper()
                if any(w in desc for w in ('PREFERRED','WARRANT','RIGHTS',' UNIT','ETF')):counts['stock_instrument_excluded']+=1;continue
                kind='STOCK';bucket=stock_bucket(r[101].strip(),r[104].strip())
            elif typ=='ETF' and market in VENUES:
                name=field_name(r);fullname=r[5]+' '+r[6];classification_text=fullname+' '+r[87]
                if not etf_allowed(symbol,classification_text,r[95].strip(),r[86].strip()):counts['etf_scope_or_ambiguous_excluded']+=1;continue
                kind='ETF';bucket=theme_bucket(fullname)
            else:counts['instrument_or_venue_excluded']+=1;continue
            row={'ticker':symbol,'kind':kind,'name':name,'name_zh':ZH.get(symbol,''),'description':r[6].strip(),
                 'venue':VENUES[market],'security_class':'ADR/ADS' if typ=='H' else '普通股' if kind=='STOCK' else '股票型ETF代理',
                 'sector':r[101].strip() or 'UNKNOWN','sector_zh':SECTORS.get(r[101].strip(),''),'industry':r[104].strip() or 'UNKNOWN','sector_key':r[104].strip().upper() or 'UNKNOWN',
                 'bucket':bucket,'snapshot':stamp,'source_id':r[0].strip(),'cusip':r[3].strip(),'ipo_date':r[70].strip(),
                 'source_asset_class':r[95].strip() or 'UNKNOWN','etf_scope_basis':('MASTER_EQUITY' if r[95].strip()=='EQUITY' else 'NAME_TEXT_PROXY') if kind=='ETF' else '',
                 'data_limit':'非當日歷史主檔；調整價量與權益代理；證券生命週期及ETF穿透未認證'}
            groups[symbol].append(row)
    chosen={}
    for symbol,items in groups.items():
        identities={(x['cusip'],x['kind']) for x in items}
        if len(identities)!=1:counts['ambiguous_identity_excluded']+=1;continue
        chosen[symbol]=items[0]
    counts['candidate_symbols']=len(chosen)
    return chosen,dict(counts)

def read_bars(z,member,max_day='20250630'):
    result={};prior=''
    with z.open(member) as f:
        if not f.readline().startswith(b'<TICKER>,<PER>,<DATE>'):raise ValueError('unexpected archive header')
        for line in f:
            x=line.split(b',');day=x[2].decode('ascii')
            if day>max_day:break
            if prior and day<=prior:raise ValueError('archive days out of order')
            prior=day
            if day<'20221201':continue
            try:op,hi,lo,cl,vol=(D(v.decode('ascii')) for v in (x[4],x[5],x[6],x[7],x[8]))
            except Exception:continue
            if D(0)<lo<=min(op,cl)<=max(op,cl)<=hi and vol>0:result[day]=(cl,vol)
    return result

def main():
    sources=json.loads((LOCAL/'us-complete-market-data-20261107/nyse-reference-receipts.json').read_bytes())
    sources.update(json.loads((LOCAL/'us-complete-market-data-20261107/master-joins-receipts.json').read_bytes()))
    snapshots={};counts={}
    for stamp in sorted({x[2] for x in PERIODS.values()}):snapshots[stamp],counts[stamp]=read_master(stamp,sources)
    previous=json.loads((ROOT/'RESULTS/us-c2-etf-stock-opportunity-continue-20261113/SOURCES.json').read_bytes())
    archive_sha=digest(ARCHIVE)
    if archive_sha!=previous['frozen']['archive_sha256']:raise ValueError('archive hash mismatch')
    symbol_union=set().union(*(set(x) for x in snapshots.values()));period_results={k:[] for k in PERIODS};filters={k:Counter() for k in PERIODS};tsm={}
    with ZipFile(ARCHIVE) as z:
        members=defaultdict(list)
        for name in z.namelist():members[Path(name).name.lower()].append(name)
        spy=members['spy.us.txt']
        if len(spy)!=1:raise ValueError('SPY archive ambiguous')
        calendar=sorted(read_bars(z,spy[0]))
        spans={}
        for period,(cutoff,decision,stamp) in PERIODS.items():
            if stamp>cutoff.replace('-',''):raise ValueError('post-cutoff snapshot')
            key=cutoff.replace('-','')
            if key not in calendar:raise ValueError('cutoff not in frozen SPY calendar')
            i=calendar.index(key)
            if i<252:raise ValueError('insufficient calendar warmup')
            spans[period]={'cutoff':cutoff,'decision':decision,'stamp':stamp,'days127':calendar[i-126:i+1],
                'days20':calendar[i-19:i+1],'day63':calendar[i-63],'day126':calendar[i-126],'day252':calendar[i-252],'day':key}
        for j,symbol in enumerate(sorted(symbol_union)):
            matches=members.get(symbol.lower()+'.us.txt',[])
            bars=read_bars(z,matches[0]) if len(matches)==1 else {}
            for period,v in spans.items():
                r=snapshots[v['stamp']].get(symbol)
                if not r:continue
                reason=None
                if len(matches)!=1:reason='ARCHIVE_MISSING_OR_AMBIGUOUS'
                elif r['ipo_date'] and r['ipo_date']>v['cutoff']:reason='IPO_AFTER_CUTOFF'
                elif any(d not in bars for d in v['days127']):reason='MISSING_OR_INVALID_127_SESSIONS'
                else:
                    close=bars[v['day']][0];avg=sum((bars[d][0]*bars[d][1] for d in v['days20']),D(0))/20
                    if close<D(5):reason='ADJUSTED_PRICE_BELOW_5'
                    elif avg<D('10000000'):reason='ADJUSTED_TURNOVER_BELOW_10M'
                if reason:
                    filters[period][r['kind']+'/'+reason]+=1
                    if symbol=='TSM':tsm[period]={'status':'EXCLUDED','reason':reason,'snapshot':v['stamp'],'name':r['name'],'venue':r['venue'],'security_class':r['security_class']}
                    continue
                score=close/bars[v['day126']][0]-1
                row={**r,'period':period,'cutoff':v['cutoff'],'decision_day':v['decision'],'return126':score,
                     'return63':close/bars[v['day63']][0]-1 if v['day63'] in bars else None,
                     'return252':close/bars[v['day252']][0]-1 if v['day252'] in bars else None,
                     'avg20_dollar_volume_proxy':avg,'adjusted_price_proxy':close}
                period_results[period].append(row);filters[period][r['kind']+'/QUALIFIED']+=1
                if symbol=='TSM':tsm[period]={'status':'QUALIFIED','snapshot':v['stamp'],'name':r['name'],'venue':r['venue'],'security_class':r['security_class']}
            if (j+1)%1000==0:print('read',j+1,'of',len(symbol_union),flush=True)
    candidates=[];suggestions=[];summary={}
    for period,(cutoff,decision,stamp) in PERIODS.items():
        bytype={}
        for kind in ('ETF','STOCK'):
            ranked=sorted((r for r in period_results[period] if r['kind']==kind),key=lambda x:(-x['return126'],x['ticker']))
            for rank,r in enumerate(ranked,1):r['rank']=rank
            bytype[kind]=ranked[:20];candidates.extend(ranked[:20])
            if kind=='STOCK' and tsm.get(period,{}).get('status')=='QUALIFIED':
                tsm[period]['rank']=next((r['rank'] for r in ranked if r['ticker']=='TSM'),None)
        picked=recommend(bytype['ETF'],bytype['STOCK'])
        for n,r in enumerate(picked,1):suggestions.append({**r,'recommendation_rank':n,'rationale':f"{'ETF優先' if r['kind']=='ETF' else '個股跨產業'}；126日排名第{r['rank']}；主題 {r['bucket']}；穿透重疊未驗"})
        summary[period]={'cutoff':cutoff,'decision_day':decision,'snapshot':stamp,'source_candidates':len(snapshots[stamp]),'qualified_etf':len([x for x in period_results[period] if x['kind']=='ETF']),'qualified_stock':len([x for x in period_results[period] if x['kind']=='STOCK']),'recommendations':len(picked),'filters':dict(filters[period]),'TSM':tsm.get(period,{'status':'NOT_IN_SNAPSHOT'})}
    fields=['period','cutoff','decision_day','kind','rank','ticker','name_zh','name','venue','security_class','sector','sector_zh','industry','bucket','return126','return63','return252','avg20_dollar_volume_proxy','adjusted_price_proxy','snapshot','source_id','cusip','ipo_date','source_asset_class','etf_scope_basis','data_limit']
    for filename,rows,cols in [('CANDIDATES.csv',candidates,fields),('SUGGESTIONS.csv',suggestions,['recommendation_rank',*fields,'rationale'])]:
        with (OUT/filename).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,cols,extrasaction='ignore');w.writeheader();w.writerows(rows)
    with (OUT/'USER_SELECTION_TEMPLATE.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['period','user_theme','user_fixed_candidates','user_notes']);w.writerows([[p,'','',''] for p in PERIODS])
    manifest={'asof_rules':PERIODS,'summary':summary,'snapshot_counts':counts,'archive_sha256':archive_sha,'source_receipts':{source_file(k).name:sources[source_file(k).name] for k in snapshots},'only_prices_through':'2025-06-30','universe':'DATED_SNAPSHOT_AND_ADJUSTED_PRICE_SURVIVOR_BIASED_PROXY','no_future_prices':True,'no_real_user_selections':True}
    (OUT/'SOURCES.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
