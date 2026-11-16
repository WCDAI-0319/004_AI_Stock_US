"""Report both finite rounds without promoting proxy labels to account returns."""
import csv,json,hashlib
from decimal import Decimal as D
from statistics import median
from collections import Counter
from tools.quality_first import OUT,ROOT,write
def load(n):
    with (OUT/n).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def pct(v):return f'{D(v)*100:.2f}%' if v not in ('',None) else 'UNKNOWN'
def index(rs):return {(r['period'],r['method'],r['label'],r['commission_bps']):r for r in rs}
def diffs(ix,a,b,lab='MARK_CLOSE',cost='25',prefix=''):
    values=[]
    for p in sorted({k[0] for k in ix if k[0].startswith(prefix)}):
        x=ix.get((p,a,lab,cost),{}).get('net_proxy');y=ix.get((p,b,lab,cost),{}).get('net_proxy')
        if x and y:values.append(D(x)-D(y))
    return values
def summary(v):return f"中位差 {pct(median(v))}；正增量 {sum(x>0 for x in v)}/{len(v)}；最差差 {pct(min(v))}" if v else 'UNKNOWN'
def main():
    effect=load('PAIRED_EFFECTS.csv');long=load('LONGRUN_EFFECTS.csv');ix=index(effect);lx=index(long);counts=load('COUNTS.csv');top=load('TOP20.csv');rec=load('TOP10.csv');source=json.loads((OUT/'SOURCES.json').read_text())
    concentration=[]
    for c in counts:
        p=c['period'];g=[r for r in top if r['period']==p];selected={r['ticker'] for r in rec if r['period']==p};themes=set();industries=set();n=0
        for r in [r for r in g if r['kind']=='ETF']+[r for r in g if r['kind']=='STOCK']:
            t=r['review_theme'];ind=r['industry']
            if r['ticker'] in selected:
                r['recommendation_reason']='入選：ETF獨立資格、順位及主題去重' if r['kind']=='ETF' else '入選：正FCF資格、順位及產業去重';n+=1
                if r['kind']=='ETF':themes.add(t)
                else:industries.add(ind)
            else:r['recommendation_reason']='未入：10名額已滿' if n>=10 else '未入：ETF主題未知' if r['kind']=='ETF' and t=='UNKNOWN' else '未入：ETF主題重複' if r['kind']=='ETF' and t in themes else '未入：產業未知' if ind=='UNKNOWN' else '未入：個股產業重複' if ind in industries else '未入：與已選ETF同主題' if t in themes else '未入：待核資格'
        picked=[r for r in rec if r['period']==p];buckets=Counter(r['review_theme'] for r in picked)
        concentration.append({'period':p,'selected_count':len(picked),'largest_single_name_weight':1/len(picked) if picked else None,'largest_recorded_theme_weight':max(buckets.values())/len(picked) if picked else None,'ETF_count':sum(r['kind']=='ETF' for r in picked),'UNKNOWN_theme_count':buckets['UNKNOWN']+buckets['OTHER_UNKNOWN'],'lookthrough':'UNKNOWN; recorded theme concentration is not verified ETF holdings concentration'})
    write('TOP20.csv',top,list(top[0]));write('CONCENTRATION.csv',concentration,list(concentration[0]))
    robustness=[]
    for year in range(2017,2026):
        part={k:v for k,v in lx.items() if k[0].startswith(str(year))}
        for bench in ('QQQ','SMH'):
            for lab in ('MARK_CLOSE','NEXT_OPEN_EXIT'):
                for cost in ('25','50'):
                    v=diffs(part,'Q1_M1_DEDUP',bench,lab,cost);robustness.append({'year':year,'benchmark':bench,'label':lab,'commission_bps':cost,'paired_quarters':len(v),'median_difference':median(v) if v else None,'positive_quarters':sum(x>0 for x in v),'worst_difference':min(v) if v else None})
    write('TIME_ROBUSTNESS.csv',robustness,list(robustness[0]))
    paired=[];interactions=[]
    comparisons=[('Q1_M1_PLAIN','OBS_M1_PLAIN','品質入口'),('Q1_M2_PLAIN','Q1_M1_PLAIN','同品質池排序'),('Q1_M1_DEDUP','Q1_M1_PLAIN','同形成法去重'),('Q2_M1_DEDUP','Q1_M1_DEDUP','成長資格敏感度')]
    for p in sorted({r['period'] for r in effect}):
        for lab in ('MARK_CLOSE','NEXT_OPEN_EXIT'):
            for cost in ('25','50'):
                for a,b,why in comparisons:
                    av=ix[(p,a,lab,cost)]['net_proxy'];bv=ix[(p,b,lab,cost)]['net_proxy'];paired.append({'period':p,'label':lab,'commission_bps':cost,'comparison':why,'a':a,'b':b,'delta_proxy':D(av)-D(bv) if av and bv else None})
                names=['Q1_M2_PLAIN','Q1_M1_PLAIN','OBS_M2_PLAIN','OBS_M1_PLAIN'];vals=[ix[(p,n,lab,cost)]['net_proxy'] for n in names]
                interactions.append({'period':p,'label':lab,'commission_bps':cost,'interaction':'quality_x_risk_ranking','difference_in_differences':D(vals[0])-D(vals[1])-D(vals[2])+D(vals[3]) if all(vals) else None})
    write('CONTRASTS.csv',paired,list(paired[0]));write('INTERACTIONS.csv',interactions,list(interactions[0]))
    lines=['# 品質先行季度選股：兩輪研究結果','','**已完成兩輪：新版寬池八季、歷史受限母體36季，以及同母體資格／排序／去重交叉。所有數字為固定持有價格代理，不是已認證績優或連續帳戶CAGR。** 主方法事前固定Q1（正FCF）→原126日同尺度動能→合計Top20→去重Top10，未用結果改權重。','','## 入口改變與採用判斷','','財務hash與歷史CIK映射由98檔擴至105檔，新增ADP、AVGO、BR、FTV、LDOS、PAYX、XRX；來源均復用既有原件及2020身分，不重試403。原55個候選檔名中只有上述7檔完成映射，其餘48檔未准入。新版每季先入品質池，未知財務股票不再用動能補滿。ETF沿獨立股票型資格，無公司財務不扣分。主排序改共同126日報酬，不再由兩類分母百分位決定約3個ETF名額；沒有5/5或半導體保送配額。','','「品質」限本單事前固定的正FCF及增長敏感度，並非全面基本面評鑑。申報嚴格早於截止且150日內，同accession可比營收／現金流；期間是原解析器最新可比報告期（可能為YTD），沒有偷稱TTM。金融業或幣別／CAPEX不明不猜值。原件與歷史身分仍屬有限代理，不可推廣至全市場。','','|季|價量股票|財務可觀察|正FCF|正FCF且成長|ETF|主Top10數|','|---|---:|---:|---:|---:|---:|---:|']
    for r in counts:lines.append(f"|{r['period']}|{r['price_qualified_stock']}|{r['observed_stock']}|{r['Q1_stock']}|{r['Q2_stock']}|{r['price_qualified_etf']}|{sum(a['period']==r['period'] for a in rec)}|")
    lines+=['','## 相對QQQ與SMH：是否改善','','主成本單邊佣金25bps、滑價10bps及原Section31。下列為季初開盤至季末假設清算的成本後代理，非實際交易；未知權益不能因有數值便當已驗標籤。','','|季|新版主Top10|舊版Top10|QQQ|SMH|ETF-only|','|---|---:|---:|---:|---:|---:|']
    with (ROOT/'RESULTS/us-quarterly-top20-top10-selection-20261116/EFFECTS.csv').open(encoding='utf-8-sig') as f:old=list(csv.DictReader(f))
    for r in counts:
        p=r['period'];vals=[ix[(p,n,'MARK_CLOSE','25')]['net_proxy'] for n in ('Q1_M1_DEDUP','QQQ','SMH','ETF_M1_DEDUP')];ov=next(x['complete_net_proxy'] for x in old if x['period']==p and x['method']=='ALL_RESEARCH_TOP10' and x['label']=='MARK_CLOSE' and x['commission_bps']=='25')
        lines.append(f'|{p}|{pct(vals[0])}|{pct(ov)}|{pct(vals[1])}|{pct(vals[2])}|{pct(vals[3])}|')
    for b in ('QQQ','SMH','ETF_M1_DEDUP'):lines+=['',f"主方法相對{b}：{summary(diffs(ix,'Q1_M1_DEDUP',b))}。"]
    lines+=['','新版相對舊版同時改品質入口、共同排序尺度、覆蓋與名單，不能把全部差額稱品質alpha。以中位差、正增量季與最差差衡量，八季不足以認證穩定勝QQQ／SMH；保留研究介面與資料資格，但本包不採納任何候選為正式策略。ETF-only同樣如實列，不假設較低風險。','','## 母體×排序×去重及成本','', '|比較|季末25/10|下季開盤25/10|季末50/10|','|---|---|---|---|']
    for a,b,why in comparisons:lines.append(f"|{why}|{summary(diffs(ix,a,b))}|{summary(diffs(ix,a,b,'NEXT_OPEN_EXIT'))}|{summary(diffs(ix,a,b,'MARK_CLOSE','50'))}|")
    lines+=['','數值交叉見 [CONTRASTS](CONTRASTS.csv)、[INTERACTIONS](INTERACTIONS.csv)；方法全部名單見METHOD_SELECTIONS。品質篩選改變可投資集合，本配對隔離的是已觀察財務集合內的門檻效果，不消除財務覆蓋偏誤。未挑全期最佳改主表，10個假說全部保留；第二輪無新增參數。','','## 第二輪：2017–2025歷史共同子池','', '只用原105股歷史啟用時鐘加SPY/QQQ/SMH，2016暖機、2020新增不提前入池；此母體含舊完整行情覆蓋篩選的事後偏誤，ETF只有三基準，非新版寬池的九年績效，不與八季合成。財務資格、信號參數、成本和兩退出口徑一致；舊池產業只保留三產業群代理，去重比新版細產業粗，因此不是完整相同分類規則的外推。','','|期間|相對QQQ|相對SMH|','|---|---|---|']
    for name,years in [('2017–2021',set(str(y) for y in range(2017,2022))),('2022–2025',set(str(y) for y in range(2022,2026))),('2017–2025',set(str(y) for y in range(2017,2026)))]:
        subset={k:v for k,v in lx.items() if k[0][:4] in years};lines.append(f"|{name}|{summary(diffs(subset,'Q1_M1_DEDUP','QQQ'))}|{summary(diffs(subset,'Q1_M1_DEDUP','SMH'))}|")
    lines+=['','逐年中位數／正增量／最差差見TIME_ROBUSTNESS，名義標的與主題集中度見CONCENTRATION（未穿透ETF，不能當真實經濟曝險）；下一季開盤／成本結果見LONGRUN_EFFECTS，分母見LONGRUN_COUNTS，逐季名單見LONGRUN_SELECTIONS。所有期間已曝光，時間診斷不是新OOS。長期原始股份口徑仍不足，EXC/CEG、GE/GEHC/GEV及NVDA拆股未完成法定股數與現金權益核帳；無法誠實建立本方案整股USD100000連續帳。故拒絕將每名10000美元分數股標籤拼成CAGR；具體阻塞另存LONGRUN_SOURCES。','','## 八季使用者研究菜單','']
    for c in counts:
        p=c['period'];lines+=['### '+p,'',f"截止{c['cutoff']}、入場{c['entry']}、季末{c['mark']}、下一季退出{c['exit'] or 'UNKNOWN（2026封存）'}。",'', '|排名|代號|類型|名稱|產業／主題|126日分數|FCF率|品質理由／推薦狀態|','|---:|---|---|---|---|---:|---:|---|']
        for r in [r for r in top if r['period']==p]:lines.append(f"|{r['rank']}|{r['ticker']}|{r['kind']}|{r['name'].replace('|','/')}|{r['industry']}／{r['review_theme']}|{pct(r['score'])}|{pct(r['fcf_margin'])}|{r['quality_reason']}；{r['recommendation_reason']}|")
        lines+=['','研究Top10：','', '|序|代號|類型|理由|','|---:|---|---|---|']
        for r in [r for r in rec if r['period']==p]:lines.append(f"|{r['rank']}|{r['ticker']}|{r['kind']}|{r['quality_reason']}；{r['recommendation_reason']}|")
        lines+=['','不足10不以未知股票補滿。未入Top10：依Top20及固定ETF優先、主題／產業去重順序；不是使用者權重。主題不同仍不等於歷史持股不重疊。使用者重心：________　最終名單：________','']
    lines+=['## 資料限制與驗收','','[ELIGIBILITY](ELIGIBILITY.csv)列每季價量合格者的可觀察／品質／UNKNOWN；價量前的主檔及排除分母在SOURCES。AI/半導體含TSM與SOXX逐季理由見AI_SEMICONDUCTOR_REASONS；無資料不強迫納入已知贏家。ARKW、2025 ARKF、RGC及其他極端拆股原限制承接；不因漲幅高而普遍剔除。申報／名錄／調整價仍不能代替完整當日證券生命週期或原始權益。','','主方法各季固定初始等權、不季中重平衡的每日收盤價格路徑回撤見HOLDING_DRAWDOWN；此為未含完整權益與實收成本的調整價路徑，不是全帳回撤。\n\n本包已完成預定兩輪、十方法、八季主表及36季受限診斷；拒絕穩定績效或績優認證，保留可核研究結果與所有負值。不自動下一輪掃參。2026未輸入，2025Q4跨年退出UNKNOWN；正式策略／排程／LIVE未變。']
    (OUT/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.suffix in ('.csv','.json','.md') and p.name not in ('HASHES.json','TASK.md','STATE.md','AUDIT.json')}
    for n in ('tools/quality_first.py','tools/quality_first_long.py','tools/report_quality_first.py','tests/test_quality_first.py','tools/audit_quality_first.py'):hashes[n]=hashlib.sha256((ROOT/n).read_bytes()).hexdigest()
    (OUT/'HASHES.json').write_text(json.dumps(hashes,indent=2)+'\n',encoding='utf-8');print('rendered',len(top),len(rec),'hypotheses',len(source['methods']))
if __name__=='__main__':main()
