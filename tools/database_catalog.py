"""Versioned historical name-based tags, identity mappings and action observations."""
import json,re
from tools.historical_research_db import connect,ingest,CACHE,OUT,ROOT
from tools.quality_first import bucket
def tags(name,industry,kind):
    t=' '+re.sub('[^A-Z0-9]+',' ',(name+' '+industry).upper())+' ';labels=[]
    for words,label in [((' SEMICONDUCTOR',' MICROCHIP'),'SEMICONDUCTOR'),((' SOFTWARE',' CLOUD',' CYBER',' ARTIFICIAL INTELLIGENCE'),'AI_SOFTWARE'),((' GOLD ',' SILVER ',' MINING ',' MINERS ',' URANIUM ',' METALS '),'RESOURCE'),((' UTILIT',' NUCLEAR',' ELECTRIC',' POWER ',' GRID '),'POWER'),((' TECH',' SEMICONDUCTOR',' COMPUTER',' SOFTWARE',' NASDAQ',' QQQ'),'TECH')]:
        if any(w in t for w in words):labels.append(label)
    fine='SILVER_MINERS' if ' SILVER ' in t and kind=='ETF' else 'GOLD_MINERS' if ' GOLD ' in t and kind=='ETF' else 'URANIUM' if ' URANIUM ' in t else 'SEMICONDUCTOR' if 'SEMICONDUCTOR' in labels else 'AI_SOFTWARE' if 'AI_SOFTWARE' in labels else 'POWER' if 'POWER' in labels else 'TECH' if 'TECH' in labels else 'OTHER_UNKNOWN'
    coarse='RESOURCE' if 'RESOURCE' in labels else 'TECH' if 'TECH' in labels else 'POWER' if 'POWER' in labels else 'OTHER_UNKNOWN'
    return fine,coarse,labels
def catalog():
    c=connect();rows=[]
    for payload, in c.execute("SELECT payload FROM observations WHERE kind='security_master'"):
        r=json.loads(payload);fine,group,multi=tags(r['issuer']+' '+r['security_name'],r['industry'],r['type']);rows.append({'key':r['snapshot']+':'+r['security_id'],'day':r['snapshot'],'security_id':r['security_id'],'ticker':r['ticker'],'fine':fine,'coarse':group,'tags':multi,'basis':'HISTORICAL_NAME_AND_MASTER_INDUSTRY_PROXY','version':1,'lookthrough':'UNKNOWN'})
    p=CACHE/'theme-catalog.json';p.write_text(json.dumps(rows,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8');a=ingest(c,p,'theme',lambda p:((r['key'],r['day'],r) for r in json.loads(p.read_bytes())))
    mappings=json.loads((ROOT/'RESULTS/us-quarterly-quality-first-longrun-20261117/SOURCES.json').read_bytes())['financial_files'];new=json.loads((CACHE/'new-financial-receipts.json').read_bytes())
    for s,r in new.items():
        if r['status']==200:mappings[s]={'cik':r['cik'],'sha256':r['sha256'],'mapping':'Historical master issuer-name plus SEC entity CIK diagnostic mapping; proxy identity'}
    mp=CACHE/'issuer-mappings.json';mp.write_text(json.dumps(mappings,sort_keys=True)+'\n',encoding='utf-8');b=ingest(c,mp,'issuer_mapping',lambda p:((s,'20220927',dict(v,ticker=s,mapping_effective_date=None,scope='SOURCE_OBSERVATION_NOT_ACTUAL_LISTING_CLOCK')) for s,v in json.loads(p.read_bytes()).items()))
    event=[{'ticker':'RGC','event':'ANNOUNCED_FORWARD_SPLIT','ratio_new':38,'ratio_old':1,'notice':'2025-06-02','expected_effective':'2025-06-16','effective_verified':False,'price_factor':None,'source_url':'https://www.sec.gov/Archives/edgar/data/1829667/000121390025049674/ea024418601ex99-1_regencell.htm','evidence':'PREVIOUS_WEB_PRIMARY_REVIEW_RAW_HASH_UNKNOWN'}]
    ap=CACHE/'actions-observations.json';ap.write_text(json.dumps(event,sort_keys=True)+'\n',encoding='utf-8');d=ingest(c,ap,'corporate_action',lambda p:((r['ticker']+':'+r['notice'],r['notice'].replace('-',''),r) for r in json.loads(p.read_bytes())))
    c.execute("CREATE INDEX IF NOT EXISTS price_ticker_date ON observations(json_extract(payload,'$.ticker'), observed_day) WHERE kind='price'");c.execute("CREATE INDEX IF NOT EXISTS finance_cik_v2 ON observations(json_extract(payload,'$.cik')) WHERE kind='financial_context_v2'");c.commit()
    extra=historical_catalog(c);c.close()
    (OUT/'CATALOG_RECEIPT.json').write_text(json.dumps({'updates':[a,b,d]+extra,'identity_mapping_count':len(mappings),'theme_rows':len(rows),'limits':'Stable source stock IDs and CUSIP retained; true ticker intervals/delistings unknown; no complete actions or lookthrough claim'},indent=2)+'\n',encoding='utf-8');print(a['status'],b['status'],d['status'])

def historical_catalog(c):
    """Keep early failed/exited names without promoting cohorts to a whole-market universe."""
    import csv
    from CODE.gim_satellite_inputs import HISTORY
    from tools.replay_second_pit import verified,MIGRATION,HISTORICAL_END
    results=[];p=ROOT/HISTORY/'q1-2017/PROXY_2017Q1_CANDIDATE_AUDIT.csv'
    def early(path):
        with path.open(encoding='utf-8-sig',newline='') as f:
            for i,r in enumerate(csv.DictReader(f)):
                yield str(i),'20161230',dict(r,basis='RETAINED_2017_COHORT_AUDIT_NOT_FULL_MARKET')
    results.append(ingest(c,p,'historical_cohort',early))
    relative=f'DATA/local/{MIGRATION}/migration.json';verified(relative)
    def migration(path):
        for fund,data in json.loads(path.read_bytes())['dates']['2020-01-30'].items():
            for i,r in enumerate(data['dynamic']['rows']):
                yield fund+':'+str(i),'20200130',dict(r,fund=fund,basis='RETAINED_HISTORICAL_COHORT_INCLUDING_FAILED_AND_CHANGED_IDS')
    results.append(ingest(c,ROOT/relative,'historical_cohort',migration))
    events=[{'ticker':t,'recorded_end':str(day),'actual_exchange_delisting':None,'successor_id':None,'basis':'EXISTING_HISTORICAL_END_RESEARCH_BOUNDARY_NOT_OFFICIAL_TERMINAL_CASHFLOW','reference':'tools/replay_second_pit.py'} for t,day in sorted(HISTORICAL_END.items())]
    p=CACHE/'lifecycle-observations.json';p.write_text(json.dumps(events,sort_keys=True)+'\n',encoding='utf-8')
    results.append(ingest(c,p,'lifecycle',lambda path:((r['ticker']+':'+r['recorded_end'],r['recorded_end'].replace('-',''),r) for r in json.loads(path.read_bytes()))))
    days=[r[0] for r in c.execute("SELECT observed_day FROM observations WHERE kind='price' AND json_extract(payload,'$.ticker')='SPY' AND observed_day IS NOT NULL ORDER BY observed_day")]
    p=CACHE/'observed-calendar.json';p.write_text(json.dumps(sorted(set(days)))+'\n',encoding='utf-8')
    results.append(ingest(c,p,'calendar',lambda path:((day,day,{'day':day,'basis':'SPY_VALIDATION_REQUIRED_OBSERVED_PRICE_CALENDAR','official_exchange_calendar':None,'carry':False}) for day in json.loads(path.read_bytes()))))
    return results
if __name__=='__main__':catalog()
