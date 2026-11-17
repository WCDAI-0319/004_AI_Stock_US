"""Local versioned observation database. No network, no 2026 price parsing."""
import argparse,csv,hashlib,json,sqlite3
from datetime import datetime,timezone
from pathlib import Path
from zipfile import ZipFile
from tools.quarterly_selection import ROOT,LOCAL,ARCHIVE

TASK='us-historical-database-leadership-selection-longrun-20261117';OUT=ROOT/'RESULTS'/TASK;CACHE=LOCAL/TASK;DB=CACHE/'historical.sqlite'
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for part in iter(lambda:f.read(1048576),b''):h.update(part)
    return h.hexdigest()
def connect(path=DB):
    path.parent.mkdir(parents=True,exist_ok=True);c=sqlite3.connect(path);c.execute('PRAGMA synchronous=NORMAL')
    c.executescript('''CREATE TABLE IF NOT EXISTS sources(id INTEGER PRIMARY KEY,sha TEXT,kind TEXT,uri TEXT,imported_utc TEXT,rights TEXT,UNIQUE(sha,kind));
CREATE TABLE IF NOT EXISTS observations(source_id INTEGER,kind TEXT,logical_key TEXT,observed_day TEXT,payload TEXT,PRIMARY KEY(source_id,kind,logical_key));
CREATE INDEX IF NOT EXISTS obs_date ON observations(kind,observed_day);
CREATE TABLE IF NOT EXISTS receipts(id INTEGER PRIMARY KEY,uri TEXT,kind TEXT,outcome TEXT,detail TEXT,at_utc TEXT);
CREATE TABLE IF NOT EXISTS schema_version(version INTEGER PRIMARY KEY);INSERT OR IGNORE INTO schema_version VALUES(1);''');c.commit();return c
def ingest(c,path,kind,producer,expected_sha=None):
    """producer yields logical key, observation date, JSON payload; source-atomic."""
    try:
        checksum=digest(path)
        if expected_sha is not None and checksum!=expected_sha:raise ValueError('Pinned source SHA256 mismatch')
        old=c.execute('SELECT id FROM sources WHERE sha=? AND kind=?',(checksum,kind)).fetchone()
        if old:return {'status':'NOOP','kind':kind,'sha256':checksum,'rows':0}
        c.execute('BEGIN');cur=c.execute('INSERT INTO sources(sha,kind,uri,imported_utc,rights) VALUES(?,?,?,?,?)',(checksum,kind,str(path),datetime.now(timezone.utc).isoformat(),'existing authorized free personal research; original license boundaries retained'))
        sid=cur.lastrowid;batch=[];count=0
        for key,day,value in producer(path):
            batch.append((sid,kind,key,day,json.dumps(value,ensure_ascii=True,separators=(',',':'))))
            if len(batch)>=5000:c.executemany('INSERT INTO observations VALUES(?,?,?,?,?)',batch);count+=len(batch);batch=[]
        if batch:c.executemany('INSERT INTO observations VALUES(?,?,?,?,?)',batch);count+=len(batch)
        c.commit();return {'status':'IMPORTED','kind':kind,'sha256':checksum,'rows':count}
    except Exception as error:
        c.rollback();c.execute('INSERT INTO receipts(uri,kind,outcome,detail,at_utc) VALUES(?,?,?,?,?)',(str(path),kind,'FAILED_RETAIN_PREVIOUS',str(error),datetime.now(timezone.utc).isoformat()));c.commit()
        return {'status':'FAILED_RETAIN_PREVIOUS','kind':kind,'error':str(error),'rows':0}

def master(path):
    stamp=path.stem.rsplit('-',1)[-1]
    with path.open(encoding='latin-1',newline='') as f:
        for r in csv.reader(f,delimiter='|'):
            if len(r)<121:raise ValueError('short master row')
            yield stamp+':'+r[0],stamp,{'security_id':r[0],'ticker':r[2],'cusip':r[3],'issuer':r[5],'security_name':r[6],'type':r[8],'test':r[9],'venue':r[11],'leverage':r[86],'asset':r[95],'sector':r[101],'industry':r[104],'snapshot':stamp,'effective_from':None,'effective_to':None,'lifecycle':'OBSERVATION_ONLY_UNKNOWN_LIFECYCLE','source_fields':r}

def prices(path):
    historical=json.loads((ROOT/'RESULTS/us-c2-etf-stock-opportunity-continue-20261113/SOURCES.json').read_bytes())['historical_pool']['active_from'];early=set(historical)|{'SPY','QQQ','SMH'}
    symbols=set()
    for stamp in ('20220927','20240328','20241203'):
        for _,_,r in master(LOCAL/f'us-complete-market-data-20261107/raw/nyse-security-master-{stamp}.txt'):symbols.add(r['ticker'].strip())
    yield from price_members(path,symbols,early)

def price_members(path,symbols,early):
    from collections import Counter
    with ZipFile(path) as z:
        count=Counter(Path(n).name for n in z.namelist())
        for n,member in enumerate(z.namelist()):
            ticker=Path(member).name.removesuffix('.us.txt').upper()
            if ticker not in symbols|early or not member.endswith('.us.txt'):continue
            if count[Path(member).name]!=1:
                yield ticker+':SOURCE_ERROR',None,{'ticker':ticker,'issue':'AMBIGUOUS_ARCHIVE_MEMBER','raw_price':None};continue
            with z.open(member) as f:
                if not f.readline().startswith(b'<TICKER>,<PER>,<DATE>'):
                    yield ticker+':SOURCE_ERROR',None,{'ticker':ticker,'issue':'INVALID_PRICE_HEADER','raw_price':None};continue
                for line in f:
                    x=line.split(b',');day=x[2].decode('ascii')
                    if day>'20251231':break
                    if day<('20160101' if ticker in early else '20220101'):continue
                    yield ticker+':'+day,day,{'ticker':ticker,'day':day,'o':x[4].decode(),'h':x[5].decode(),'l':x[6].decode(),'c':x[7].decode(),'v':x[8].decode(),'basis':'STOOQ_ADJUSTED_PROXY','raw_price':None,'action_coverage':'UNKNOWN'}
            if n%1000==0:print('archive member',n,flush=True)

from CODE.gim_satellite_inputs import REVENUE,CFO,CAPEX,UTILITY_CAPEX,INCOME
FIN_TAGS=set((*REVENUE,*CFO,*CAPEX,*UTILITY_CAPEX,*INCOME,'Assets','EntityPublicFloat','RevenueFromContractWithCustomerIncludingAssessedTax','PaymentsToAcquireOtherPropertyPlantAndEquipment','Revenue','CashFlowsFromUsedInOperatingActivities','PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities'))
def financial(path):
    j=json.loads(path.read_bytes());cik=str(j['cik']).zfill(10)
    for taxonomy,tags in j['facts'].items():
        for tag,data in tags.items():
            if tag not in FIN_TAGS:continue
            for unit,values in data.get('units',{}).items():
                for r in values:
                    filed=r.get('filed','')
                    if not '2016-01-01'<=filed<='2025-12-31':continue
                    value={'cik':cik,'entity':j.get('entityName'),'taxonomy':taxonomy,'tag':tag,'unit':unit,'accepted':None,'first_available':'FILED_DAY_PROXY_ONLY','context':r}
                    key=hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()
                    yield key,filed.replace('-',''),value

def build():
    c=connect();receipts=[]
    reference=LOCAL/'us-complete-market-data-20261107';master_receipts=json.loads((reference/'nyse-reference-receipts.json').read_bytes());master_receipts.update(json.loads((reference/'master-joins-receipts.json').read_bytes()))
    for stamp in ('20220927','20240328','20241203'):
        name=f'nyse-security-master-{stamp}.txt';receipts.append(ingest(c,reference/'raw'/name,'security_master',master,master_receipts[name]['sha256']))
    archive_pin=json.loads((ROOT/'RESULTS/us-c2-etf-stock-opportunity-continue-20261113/SOURCES.json').read_bytes())['frozen']['archive_sha256']
    receipts.append(ingest(c,ARCHIVE,'price',prices,archive_pin))
    previous=json.loads((ROOT/'RESULTS/us-quarterly-quality-first-longrun-20261117/SOURCES.json').read_bytes())['financial_files']
    for symbol,m in previous.items():
        matched=False
        for folder in ('us-m-historical-universe-quality-migration-20261108','us-gim-satellite-defense-matched-20261108'):
            f=LOCAL/folder/f"CIK{m['cik']}.json"
            if f.exists() and digest(f)==m['sha256']:
                receipts.append(ingest(c,f,'financial_context_v2',financial,m['sha256']));matched=True;break
        if not matched:receipts.append(ingest(c,LOCAL/'us-m-historical-universe-quality-migration-20261108'/f"CIK{m['cik']}.json",'financial_context_v2',financial,m['sha256']))
    r=json.loads((CACHE/'new-financial-receipts.json').read_bytes())
    for meta in r.values():
        f=CACHE/f"CIK{meta['cik']}.json"
        if meta['status']==200:receipts.append(ingest(c,f,'financial_context_v2',financial,meta['sha256']))
    counts=dict(c.execute('SELECT kind,count(*) FROM observations GROUP BY kind'));source_count=c.execute('SELECT count(*) FROM sources').fetchone()[0];c.close()
    summary={'database':str(DB.relative_to(ROOT)),'schema_version':1,'counts':counts,'source_versions':source_count,'updates':receipts,'prices_max_day':'2025-12-31','price_coverage':'2022–2025 dated-master universe plus historical105/benchmarks2016–2025; earlier full market NOT_LOADED','unknowns':['actual lifecycle','original unadjusted prices','complete corporate actions','accepted timestamp','true first availability','historical ETF lookthrough']}
    (OUT/'DATABASE_RECEIPT.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8');print(json.dumps({'counts':counts,'source_versions':source_count,'outcomes':{s:sum(r['status']==s for r in receipts) for s in ('IMPORTED','NOOP','FAILED_RETAIN_PREVIOUS')}}))
def query(kind,limit=5,asof='20251231',source_limit=2147483647):
    c=connect();result=c.execute('SELECT source_id,logical_key,observed_day,payload FROM observations WHERE kind=? AND observed_day<=? AND source_id<=? ORDER BY observed_day DESC,source_id DESC LIMIT ?',(kind,asof,source_limit,limit)).fetchall();c.close();return result
def update_manifest(path):
    """Append explicitly pinned, already authorized local sources; retain old versions."""
    producers={'security_master':master,'price':prices,'financial_context_v2':financial}
    c=connect();results=[]
    for row in json.loads(path.read_bytes())['sources']:
        source=(ROOT/row['path']).resolve()
        if not source.is_relative_to(LOCAL.resolve()):raise ValueError('Update source must be inside DATA/local')
        if not row.get('rights_reference'):raise ValueError('Update requires existing source-rights evidence reference')
        results.append(ingest(c,source,row['kind'],producers[row['kind']],row['sha256']))
    c.close();receipt=CACHE/'last-update-manifest-receipt.json'
    receipt.write_text(json.dumps({'manifest_sha256':digest(path),'updates':results},indent=2)+'\n',encoding='utf-8');print(json.dumps(results))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--query');p.add_argument('--limit',type=int,default=5);p.add_argument('--asof',default='20251231');p.add_argument('--source-limit',type=int,default=2147483647);p.add_argument('--update-manifest',type=Path);a=p.parse_args()
    if a.update_manifest:update_manifest(a.update_manifest)
    elif a.query:print(json.dumps(query(a.query,a.limit,a.asof,a.source_limit)))
    else:build()
