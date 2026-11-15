"""Bounded materiality closure; preserve previous menus and all price ranks."""
import csv,hashlib,json,urllib.request,urllib.error
from datetime import datetime,timezone
from itertools import combinations
from tools.review_expanded_menu import OUT,load,write,select
from tools.build_expanded_menu import LOCAL,PERIODS

SOURCES={
 'CLSK':('2023-12-01','https://www.sec.gov/Archives/edgar/data/827876/000095017023067339/clsk-20230930.htm','替補CLSK為比特幣礦業普通股，非低加密風險標的'),
 'ARKW23':('2023-10-31','https://www.sec.gov/Archives/edgar/data/1579982/000175272423294343/538549_ARK__10.31.23.htm','ARKW歷史持有GBTC；非純股票曝險'),
 'ARKW24':('2024-10-31','https://www.sec.gov/Archives/edgar/data/1579982/000175272424296183/538549_ARK10.31.2024.htm','ARKW持有Bitcoin/Ether基金及Coinbase/Robinhood'),
 'ARKF24':('2024-10-31','https://www.sec.gov/Archives/edgar/data/1579982/000175272424296184/478390_ARK10.31.2024.htm','ARKF持有Bitcoin/Ether基金及Coinbase/Robinhood'),
 'NXL':('2024-06-21','https://www.sec.gov/Archives/edgar/data/1527352/000182912624004393/nexalintech_s1a2.htm','只有反向拆股授權不能認定已實施'),
 'AEVA':('2024-03-18','https://www.sec.gov/Archives/edgar/data/1789029/000119312524070371/d797793dex991.htm','1:5反向拆股，2024-03-19拆後交易'),
 'PDYN':('2024-04-08','https://www.sec.gov/Archives/edgar/data/1826681/000095017024042643/pdyn-20240408.htm','STRC改PDYN，CUSIP不變'),
 'ASST':('2024-06-28','https://www.sec.gov/Archives/edgar/data/1920406/000121390024056845/ea0208555-8k_asset.htm','2024-07-01開始1:5反向拆股'),
 'SEZL':('2025-05-08','https://www.sec.gov/Archives/edgar/data/1662991/000166299125000085/szl-20250331.htm','2025-03-28 6:1拆股'),
 'RGC':('2025-06-02','https://www.sec.gov/Archives/edgar/data/1829667/000121390025049674/ea024418601ex99-1_regencell.htm','公告38:1拆股，預計2025-06-16拆後交易'),
 'SIL':('2024-10-31','https://www.sec.gov/Archives/edgar/data/1432353/000093041325000029/c110655_ncsr-ixbrl.htm','歷史銀礦ETF持股有跨金銀礦業曝險；非純銀價格'),
}

def quarantine(period,ticker):
    # Evidence establishes mixed historical exposure, not exact cutoff holdings.
    if ticker=='ARKW':return '歷史加密基金持倉；截止日純股票資格未證'
    if ticker=='ARKF' and period in ('2025-H1','2025-H2'):return '歷史加密基金持倉；截止日純股票資格未證'
    return ''

def main():
    cache=LOCAL/'us-halfyear-expanded-candidate-menu-20261114/materiality';cache.mkdir(parents=True,exist_ok=True)
    receipts={}
    previous=json.loads((OUT/'MATERIALITY_SOURCES.json').read_text(encoding='utf-8')) if (OUT/'MATERIALITY_SOURCES.json').exists() else {}
    for key,(date,url,finding) in SOURCES.items():
        target=cache/(key+'.html')
        rec={'url':url,'observation_or_event_reference':date,'finding':finding,'publication_availability':'UNKNOWN unless explicitly dated filing; holdings date is not release date','retrieved_utc':datetime.now(timezone.utc).isoformat(),'web_primary_source_reviewed':True}
        if target.exists():data=target.read_bytes();rec['download']='CACHED'
        elif previous.get(key,{}).get('download')=='UNAVAILABLE':
            data=None;rec=previous[key]
        else:
            try:
                req=urllib.request.Request(url,headers={'User-Agent':'004HistoricalResearch/1.0 (personal research)'})
                with urllib.request.urlopen(req,timeout=20) as response:data=response.read();rec['http']=response.status
                target.write_bytes(data);rec['download']='OK'
            except Exception as error:
                data=None;rec['download']='UNAVAILABLE';rec['error']=str(error)
        rec['raw_sha256']=hashlib.sha256(data).hexdigest() if data is not None else None
        receipts[key]=rec
    reviewed=load('CANDIDATES_REVIEWED.csv');before=load('SUGGESTIONS_REVIEWED.csv');final=[];matrix=[];diff=[]
    extreme={(r['period'],r['ticker']):r for r in load('EXTREME_PRICE_REVIEW.csv')}
    for p in PERIODS:
        rows=[dict(r) for r in reviewed if r['period']==p]
        for r in rows:
            r['evidence_disposition']=quarantine(p,r['ticker']) or '保留代理；原價與完整權益及穿透未驗'
            if r['ticker']=='CLSK':r['evidence_disposition']+='；比特幣礦業普通股，仍承受加密經濟曝險'
        eligible=[r for r in rows if not quarantine(p,r['ticker'])]
        picks=select(eligible)
        for i,r in enumerate(picks,1):final.append({**r,'recommendation_rank':i})
        a={r['ticker'] for r in before if r['period']==p};b={r['ticker'] for r in picks}
        for t in sorted(a^b):diff.append({'period':p,'ticker':t,'change':'移出' if t in a else '依原順位替入','reason':quarantine(p,t) or '依原ETF優先／產業去重順位遞補，並非新方法'})
        targets=[r for r in before if r['period']==p and r['kind']=='STOCK' and float(r['return126'])>=3]
        if p=='2025-H2':targets+=[r for r in rows if r['ticker']=='RGC']
        for r in targets:
            e=extreme[(p,r['ticker'])];src=r['ticker'] if r['ticker'] in SOURCES else ''
            matrix.append({'period':p,'subject':r['ticker'],'kind':'PRICE_RIGHTS','observed':SOURCES[src][2] if src else '沒有可核的完整公司行動鏈；保持UNKNOWN','source_ids':src or 'UNKNOWN','prior_date_evidence':SOURCES[src][0] if src else 'UNKNOWN','raw_endpoints':'UNKNOWN','adjustment_factor':'UNKNOWN','proxy_start':e['start_adjusted'],'proxy_end':e['end_adjusted'],'effect':'若錯誤可改變自身及後順位建議；原榜與保留代理均非認證','decision':'RGC暫不列建議' if r['ticker']=='RGC' else '保留並標待核'})
        etfs=[r for r in before if r['period']==p and r['kind']=='ETF']
        for x,y in combinations(etfs,2):
            pair={x['ticker'],y['ticker']};src='';finding='歷史共同持股及權重未核；不同名稱不代表分散'
            if pair=={'ARKF','ARKW'} and p=='2025-H1':src='ARKF24;ARKW24';finding='2024-10-31共同持有Coinbase及Robinhood；兩基金含加密基金曝險'
            if pair=={'GDXJ','SIL'}:src='SIL';finding='金銀礦業經濟風險相近；歷史共同持股未完整對齊'
            matrix.append({'period':p,'subject':x['ticker']+'/'+y['ticker'],'kind':'ETF_OVERLAP','observed':finding,'source_ids':src or 'UNKNOWN','prior_date_evidence':'2024-10-31' if src else 'UNKNOWN','raw_endpoints':'N/A','adjustment_factor':'N/A','proxy_start':'','proxy_end':'','effect':'已知重疊提醒；不以未驗權重計精確重疊率','decision':'保持UNKNOWN／有條件代理；混合曝險依原資格隔離'})
    write('MATERIALITY_MATRIX.csv',matrix,list(matrix[0]))
    write('FINAL_SUGGESTIONS.csv',final,['recommendation_rank',*list(reviewed[0]),'evidence_disposition'])
    write('MATERIALITY_CHANGES.csv',diff,['period','ticker','change','reason'])
    doc=['# 四期菜單：材料性證據收斂','','這是歷史動能與事後證據審查，使用者尚未選定半年重心。所有原榜、修正版與研究建議保留；本次只隔離有歷史混合資產證據而無法證實截止日純股票資格的ETF，不改126日分數、產業去重或新增基本面門檻。','','## 新證據與影響','','ARKW的2023歷史持倉有GBTC，2024歷史持倉有Bitcoin／Ether基金；ARKF的2024持倉也有Bitcoin／Ether基金。這些資料不能證明四個截止日的即時持倉，但足以推翻先前單憑名稱就確認純股票資格。ARKW四期、ARKF於2025兩期標為資格待核並隔離建議，依原Top20順序遞補。原排行榜仍可檢視，沒有刪除或重排。ARKF於2024-H1未由此推斷其當期也持加密基金。','','2024-10-31 ARKF／ARKW可確認共同股票名稱，不能將此推成其餘各期或精確重疊率。金銀礦、區域／寬基和科技ETF的全部歷史穿透仍不足；各期所有建議ETF配對均列入矩陣，不把UNKNOWN當無重疊。','','NXL找到的是反向拆股授權，不能作已實施證據；AEVA、ASST、SEZL及RGC找到相關拆股文件，PDYN找到改碼與CUSIP連續文件。事件文件不等於Stooq全歷史調整因子驗證。入選極端樣本及RGC逐列列原價／調整因子UNKNOWN：沒有獨立原始日線便不能認證代理報酬或流動性門檻。對其餘大漲股維持標待核，未全面剔除。','','## 四期研究建議（有條件代理）','']
    for p in PERIODS:
        group=[r for r in final if r['period']==p]
        doc += ['### '+p, '', f"截止 {PERIODS[p][0]}；{len(group)}筆建議。ETF優先最多5、股票最多5是方法上限，非配置比例。",'', '|序|類型|代號|名稱|原排名|限制|','|---:|---|---|---|---:|---|']
        for r in group:doc.append(f"|{r['recommendation_rank']}|{r['kind']}|{r['ticker']}|{r['name'].replace('|','/')}|{r['rank']}|{r['review_limit']}；{r['evidence_disposition']}|")
        doc+=['','使用者半年重心：________　固定名單：________','']
    doc+=['## 可核資料與可選處置','','[160筆原榜與分類修正](CANDIDATES_REVIEWED.csv)、[本批建議](FINAL_SUGGESTIONS.csv)、[證據矩陣](MATERIALITY_MATRIX.csv)、[本批名單差異](MATERIALITY_CHANGES.csv)、[前版可讀四期表](REVIEWED_REPORT.md)。本批未能取得可認證的起訖未調整行情與完整公司行動鏈，故研究菜單仍是有條件代理。可選：先用未標極端的候選／ETF人工選重心，或待價格權益補證再選極端個股；這兩者均不會自動改寫名單或啟動回測。','','來源URL、下載結果與SHA見 MATERIALITY_SOURCES.json。UNKNOWN SHA代表原件下載未成功，不能把網頁查閱當保存原件。持股觀察日不等於公開可得日；除已核首次申報時點外均不作歷史決策輸入。2026未讀入價量，未回測或代填使用者名單。']
    for key,(_,url,finding) in SOURCES.items():doc+=['',f'- [{key}]({url})：{finding}。']
    (OUT/'MATERIALITY_REPORT.md').write_text('\n'.join(doc)+'\n',encoding='utf-8')
    receipts['_inputs']={n:hashlib.sha256((OUT/n).read_bytes()).hexdigest() for n in ['CANDIDATES_REVIEWED.csv','SUGGESTIONS_REVIEWED.csv','EXTREME_PRICE_REVIEW.csv']}
    web_snapshot=cache/'WEB_SOURCE_REVIEW.json'
    receipts['_web_snapshot']={'sha256':hashlib.sha256(web_snapshot.read_bytes()).hexdigest() if web_snapshot.exists() else None,'kind':'WEB_RENDERED_EXCERPTS_NOT_RAW_ORIGINALS','local_path':str(web_snapshot.relative_to(LOCAL))}
    receipts['_outputs']={n:hashlib.sha256((OUT/n).read_bytes()).hexdigest() for n in ['FINAL_SUGGESTIONS.csv','MATERIALITY_MATRIX.csv','MATERIALITY_CHANGES.csv','MATERIALITY_REPORT.md']}
    (OUT/'MATERIALITY_SOURCES.json').write_text(json.dumps(receipts,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('final',len(final),'matrix',len(matrix),'changes',len(diff),'raw_saved',sum(r.get('raw_sha256') is not None for r in receipts.values()))
if __name__=='__main__':main()
