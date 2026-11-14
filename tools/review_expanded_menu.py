"""Apply documented, conservative review corrections to the saved menu only."""
import csv, json, hashlib
from pathlib import Path
from tools.build_expanded_menu import OUT, PERIODS, ARCHIVE, read_bars
from zipfile import ZipFile

# Economic exposure, not issuer name, generic 'global', or historical holdings.
THEMES={
 'URANIUM':'URNM URA', 'GOLD_MINERS':'GDXJ RING GDX', 'SILVER_MINERS':'SIL SILJ',
 'DEFENSE':'SHLD XAR', 'AIRLINES':'JETS', 'SEMICONDUCTOR':'SMH SOXQ',
 'FINTECH':'ARKF', 'FINANCIAL':'KRE KBE IAT KCE FXO IYF EUFN',
 'TECH':'ARKW ARKK QTEC CIBR IGV IGM IYW IXN SKYY FDN',
 'HEALTH':'MSOS', 'CONSUMER':'XLY FDIS VCR IYC XHB', 'MATERIALS':'XME',
 'ENERGY':'MLPX',
 'REGIONAL':'SMIN EPI DXJ ARGT FXI EPOL EWP EWY EWI EWG IDV EWZ ECH EZU EWW',
 'US_BROAD':'AVUV SDVY SPMO XMMO MTUM SPYG IVW VOOG JGRO IWY XLG SCHG MGK IOO VONG VUG',
}
THEME={s:k for k,v in THEMES.items() for s in v.split()}
def theme(ticker):return THEME.get(ticker,'UNKNOWN')

def select(rows, decisions=None):
    decisions={} if decisions is None else decisions
    chosen=[];used=set();industries=set()
    for r in rows:
        if r['kind']!='ETF':continue
        t=theme(r['ticker'])
        if len(chosen)>=5:decisions[r['ticker']]='ETF名額已滿';continue
        if t=='UNKNOWN':decisions[r['ticker']]='主題未知';continue
        if t in used:decisions[r['ticker']]='ETF同主題已選：'+t;continue
        chosen.append(r);used.add(t)
        decisions[r['ticker']]='依順位入選，ETF主題：'+t
    stock_n=0
    for r in rows:
        if r['kind']!='STOCK':continue
        if stock_n>=5:decisions[r['ticker']]='個股名額已滿';continue
        if r['ticker']=='DXYZ':decisions[r['ticker']]='封閉式投資公司';continue
        if r['ticker']=='RGC':decisions[r['ticker']]='拆股調整與原始價量待核';continue
        industry=r['industry'].upper()
        if r['ticker'] in ('AFRM','SEZL'):industry='PAYMENTS CREDIT'
        if r['ticker']=='NUTX':industry='HEALTHCARE PROVIDERS'
        if industry in ('UNKNOWN','', 'CLOSED END INVESTMENTS'):decisions[r['ticker']]='產業未知或封閉式基金';continue
        if industry in industries:decisions[r['ticker']]='個股產業重複：'+industry;continue
        bucket=r['bucket']
        if r['ticker'] in ('AFRM','SEZL'):bucket='FINTECH'
        if r['ticker']=='NUTX':bucket='HEALTH'
        if bucket in used and bucket not in ('OTHER_UNKNOWN','UNKNOWN'):decisions[r['ticker']]='與ETF主題重疊：'+bucket;continue
        chosen.append(r);industries.add(industry);stock_n+=1
        decisions[r['ticker']]='依順位入選；產業：'+industry
    return chosen

def load(name):
    with (OUT/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(name, data, fields):
    with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(data)
def main():
    candidates=load('CANDIDATES.csv');old=load('SUGGESTIONS.csv'); revised=[];classified=[];changes=[]
    extreme=[]
    with ZipFile(ARCHIVE) as z:
        names={Path(x).name.lower():x for x in z.namelist()}
        calendar=sorted(read_bars(z,names['spy.us.txt']))
        for r in candidates:
            if float(r['return126'])<3:continue
            end=r['cutoff'].replace('-','');index=calendar.index(end);start=calendar[index-126]
            bars=read_bars(z,names[r['ticker'].lower()+'.us.txt'])
            extreme.append({'period':r['period'],'ticker':r['ticker'],'rank':r['rank'],'start':start,'start_adjusted':bars[start][0],'end':end,'end_adjusted':bars[end][0],'return126':r['return126'],'average20_dollar_proxy':r['avg20_dollar_volume_proxy'],'corporate_action':'2025-06-16 38:1 forward split, SEC notice' if r['ticker']=='RGC' else 'UNKNOWN','validation':'原始價量與調整因子未獨立核實'})
    write('EXTREME_PRICE_REVIEW.csv',extreme,['period','ticker','rank','start','start_adjusted','end','end_adjusted','return126','average20_dollar_proxy','corporate_action','validation'])
    for r in candidates:
        r=r.copy();r['review_theme']=theme(r['ticker']) if r['kind']=='ETF' else r['bucket']
        if r['ticker'] in ('AFRM','SEZL'):r['review_theme']='FINTECH'
        if r['ticker']=='NUTX':r['review_theme']='HEALTH'
        r['review_security_class']='封閉式投資公司（股票形式）' if r['ticker']=='DXYZ' else r['security_class']
        r['review_business']='醫療服務（歷史來源可核）' if r['ticker']=='NUTX' else '分期付款與消費信貸（歷史來源可核）' if r['ticker'] in ('AFRM','SEZL') else '未獨立核實；保留主檔產業'
        r['review_limit']='極端報酬；38:1拆股調整與原始價量未獨立核實' if r['ticker']=='RGC' else '封閉式基金；不得當普通營運公司' if r['ticker']=='DXYZ' else '未核ETF歷史穿透' if r['kind']=='ETF' else '未做基本面品質審核'
        if float(r['return126'])>=3 and r['ticker']!='RGC':r['review_limit']+='；極端漲幅，原價與公司行動待核'
        classified.append(r)
    for p in PERIODS:
        g=[r for r in classified if r['period']==p];decisions={};pick=select(g,decisions)
        for i,r in enumerate(pick,1):
            revised.append({**r,'recommendation_rank':i,'review_reason':f"{r['kind']} 排名{r['rank']}；主題 {r['review_theme']}；{r['review_limit']}"})
        before={x['ticker'] for x in old if x['period']==p};after={x['ticker'] for x in pick}
        for t in sorted(before|after):
            if (t in before)!=(t in after):changes.append({'period':p,'ticker':t,'change':'移出' if t in before else '替入','reason':decisions[t]})
    fields=list(classified[0]);write('CANDIDATES_REVIEWED.csv',classified,fields)
    write('SUGGESTIONS_REVIEWED.csv',revised,['recommendation_rank',*fields,'review_reason'])
    write('REVIEW_CHANGES.csv',changes,['period','ticker','change','reason'])
    lines=['# 四期候選審查修正版', '', '**原始排行榜保留，以下是同一名單的分類修正與研究建議；不是績優股認證或實盤指令。** 排名與報酬未重算，資料非完整 PIT、基本面未審查、ETF 歷史持股穿透未確認。2026 價量未讀。', '',
    'ETF 以名稱或歷史發行人文件可辨的經濟主題分類；相同主題最多一檔，UNKNOWN 不當作分散證據。寬基／海外分組從嚴；不同組仍可能重疊。建議先最多5 ETF、再最多5股，產業去重並依榜單順序遞補；不足不補。此數量是研究程序，不是配置比例。這次分組及異常處置是在看過原榜之後修正，屬事後審查，不能宣稱已事前固定或驗證選股能力。', '',
    'DXYZ 原主檔標普通股，但其發行人文件顯示是封閉式投資公司，以原始榜保留並標記，修正建議不納入；原始股票榜未重排，避免把事後修正冒充事前名單。NUTX 是醫療服務；AFRM、SEZL 為付款／消費信貸相關業務，保留主檔原欄並新增業務欄。', '',
    'RGC：2024-12-24 調整收盤 0.136132、2025-06-30 17.04，126日代理報酬約 12,417%；2025-06-13 15.6605、06-16 60，期間發生 38:1 拆股。20日成交額代理約 5,699.69 萬美元。以上為同一封存來源，不能由此證明調整因子或原始成交額正確；原榜保留、標異常待核，修正建議暫不納入，並不宣稱其數值錯誤或公司品質差。其他漲幅至少300%的樣本起訖價及流動性代理列於 [極端樣本明細](EXTREME_PRICE_REVIEW.csv)；除RGC外公司行動及全部樣本的原價和調整因子均未知，並未認證其正確。', '',
    '來源：[DXYZ 2024 發行人文件](https://www.sec.gov/Archives/edgar/data/1843974/000157587224000228/es095_497ad.htm)、[NUTX 2024 文件](https://www.sec.gov/Archives/edgar/data/1479681/000155837024000199/nutx-20240111xex99d1.htm)、[SEZL 2024 年報](https://www.sec.gov/Archives/edgar/data/1662991/000166299125000041/szl-20241231.htm)、[AFRM 2023 年報](https://www.sec.gov/Archives/edgar/data/1820953/000182095323000016/afrm-20230630.htm)、[RGC 2025 拆股公告](https://www.sec.gov/Archives/edgar/data/1829667/000121390025049674/ea024418601ex99-1_regencell.htm)、[SHLD 2024 文件](https://www.globalxetfs.com/content/files/SHLD-factsheet.pdf)、[JETS 2024 招募書](https://www.sec.gov/Archives/edgar/data/1540305/000089418924003017/usglobaljetssummaryprospec.htm)、[RING 2025-06-30 資料](https://www.ishares.com/us/literature/fact-sheet/ring-ishares-msci-global-gold-miners-etf-fund-fact-sheet-en-us.pdf)。2025-06-30 RING 月末文件僅確認主題，不主張當日收盤前可取得。GDXJ／RING 同屬黃金礦業，非持股相同之證明；URNM／URA 均有鈾礦相關曝險。', '']
    for p in PERIODS:
        lines += ['## '+p, '', '### ETF 與股票候選（維持原始排名）','', '| 類別 | 原排名 | 代號 | 名稱 | 修正主題／業務 | 126日代理漲幅 | 限制 |','|---|---:|---|---|---|---:|---|']
        for r in [x for x in classified if x['period']==p]:
            d=r['review_theme'] if r['kind']=='ETF' else r['review_business']; n=r['name'].replace('|','/')
            lines.append(f"| {r['kind']} | {r['rank']} | {r['ticker']} | {n} | {d} | {float(r['return126'])*100:.2f}% | {r['review_limit']} |")
        picks=[x for x in revised if x['period']==p]
        lines+=['',f'### 修正研究建議（{len(picks)} 檔）','','| 順位 | 類別 | 代號 | 原排名 | 主題／原產業 | 限制 |','|---:|---|---|---:|---|---|']
        for r in picks:lines.append(f"| {r['recommendation_rank']} | {r['kind']} | {r['ticker']} | {r['rank']} | {r['review_theme'] if r['kind']=='ETF' else r['industry']} | {r['review_limit']} |")
        lines+=['','新增／移出與替補次序見 [差異表](REVIEW_CHANGES.csv)；依原榜順位跳過主題重複、未知或證券類別待核的候選。使用者重心：________ 固定候選：________','']
    lines+=['原版：[REPORT.md](REPORT.md)、[CANDIDATES.csv](CANDIDATES.csv)、[SUGGESTIONS.csv](SUGGESTIONS.csv)。修正版：[候選](CANDIDATES_REVIEWED.csv)、[建議](SUGGESTIONS_REVIEWED.csv)、[差異](REVIEW_CHANGES.csv)。未完成原始未調整價格／公司行動和ETF歷史持股穿透驗證。']
    (OUT/'REVIEWED_REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    files=['CANDIDATES.csv','SUGGESTIONS.csv','SOURCES.json','CANDIDATES_REVIEWED.csv','SUGGESTIONS_REVIEWED.csv','REVIEW_CHANGES.csv','EXTREME_PRICE_REVIEW.csv','REVIEWED_REPORT.md']
    (OUT/'REVIEW_HASHES.json').write_text(json.dumps({n:hashlib.sha256((OUT/n).read_bytes()).hexdigest() for n in files},indent=2)+'\n',encoding='utf-8')
    print('reviewed',len(classified),'recommendations',len(revised),'changes',len(changes))
if __name__=='__main__':main()
