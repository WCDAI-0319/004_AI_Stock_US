"""Render quarter-specific selection and outcome evidence, no market reads."""
import csv,json,hashlib
from decimal import Decimal as D
from tools.quarterly_selection import OUT,ROOT

def load(n):
    with (OUT/n).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def percent(x):return f'{D(x)*100:.2f}%' if x not in ('',None) else 'UNKNOWN'
def number(x):return f'{D(x):.4f}' if x not in ('',None) else 'UNKNOWN'
def main():
    top=load('TOP20.csv');rec=load('TOP10.csv');effects=load('EFFECTS.csv');source=json.loads((OUT/'SOURCES.json').read_text(encoding='utf-8'))
    indexed={(r['period'],r['method'],r['label'],r['commission_bps']):r for r in effects}
    relative=[]
    for r in effects:
        if r['method'] in ('SPY','QQQ','SMH'):continue
        for b in ('SPY','QQQ','SMH'):
            other=indexed[(r['period'],b,r['label'],r['commission_bps'])]
            value=D(r['complete_net_proxy'])-D(other['complete_net_proxy']) if r['complete_net_proxy'] and other['complete_net_proxy'] else None
            relative.append({'period':r['period'],'method':r['method'],'label':r['label'],'commission_bps':r['commission_bps'],'benchmark':b,'net_difference_proxy':value})
    with (OUT/'RELATIVE.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(relative[0]));w.writeheader();w.writerows(relative)
    old=ROOT/'RESULTS/us-halfyear-expanded-candidate-menu-20261114/CANDIDATES_REVIEWED.csv'
    with old.open(encoding='utf-8-sig',newline='') as f:prior=list(csv.DictReader(f))
    diff=[]
    for r in top:
        half=r['period'][:4]+'-H'+('1' if r['period'][-1] in ('1','2') else '2')
        same=[a for a in prior if a['period']==half and a['ticker']==r['ticker']]
        diff.append({'period':r['period'],'ticker':r['ticker'],'prior_halfyear':half,'in_prior_asset_top20':bool(same),'cutoff_comparable':r['period'][-1] in ('1','3'),'comparison_limit':'舊兩類各20與新合計20不同；Q2/Q4另有不同截止'})
    with (OUT/'PREVIOUS_MENU_COMPARISON.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(diff[0]));w.writeheader();w.writerows(diff)
    lines=['# 2024–2025 八自然季 Top20→Top10 與固定持有選股比較','','**已完成八季合計Top20、研究Top10與同季持有的價格代理計算。未驗證績優、歷史事前能力或可交易完整帳戶績效。** 2026行情未讀。研究結果僅八個反覆曝光的自然季，跨類百分位不是可比未來報酬預測。','','## 如何形成名單','','ETF與股票各自在當季合格母體按126日報酬標準化百分位，再合併前20，同分ETF優先，無5/5配額。研究Top10僅從合計20挑選：ETF優先，同主題去重，再依可觀察財務混合分優先選股，缺財務者明示僅動能代理；產業及已知ETF曝險去重。Top20入選理由均為類別內動能百分位，**不是已做基本面品質篩查**。品質覆蓋優先、母體改動及去重效果不能混稱品質alpha。完整事前規則見 [PROTOCOL](PROTOCOL.md)。','','本單沿前案較寬歷史主檔代理，不退回105股／17ETF；但財務映射仍限舊有98檔來源池，可用者比全部股票少得多。ETF不套公司財報，未知不填零；負FCF仍可觀察。詳見每季分母、CSV成分分數與filed。現有財務覆蓋只支持有條件診斷，不能把其餘新產業叫績優。','','主檔較舊、ticker延續／退市／停牌及ETF歷史穿透未認證，調整價的5美元與成交額門檻可能失真；原價與拆併股／分派鏈未知。ARKW與2025 ARKF資格隔離，SOXX及已知不合格資產排除，Closed End Investments類別獨立計數；RGC有資料可在附榜，但不列研究建議。極端動能標待核而非普遍刪除。前案11份SEC HTTP403保持原件未取，不重試。源身份與全部排除分母見 SOURCES.json。','','## 主成本季末估值比較','','單邊25bps佣金、10bps滑價、既有Section31；每名同10000美元名目、分數股固定持有。下表為季初開盤至季末收盤的**假設清算成本後代理**，費用不是實際成交；下一季首開盤退出另表。缺價完整等權結果UNKNOWN，另附可計子集均值，不將缺價填0。不得把各季平均相乘成全帳戶CAGR；股息稅／FX／富邦實收未知。','','|季|Top20等權|單純前10|研究Top10|研究−單純前10|SPY|QQQ|SMH|研究可計/選中|','|---|---:|---:|---:|---:|---:|---:|---:|---|']
    paired=[];quality=[]
    for p in source['summary']:
        rs=[indexed[(p,m,'MARK_CLOSE','25')] for m in ('ALL_TOP20','ALL_MOM_TOP10','ALL_RESEARCH_TOP10','SPY','QQQ','SMH')]
        delta=D(rs[2]['complete_net_proxy'])-D(rs[1]['complete_net_proxy']) if rs[2]['complete_net_proxy'] and rs[1]['complete_net_proxy'] else None
        if delta is not None:paired.append(delta)
        lines.append('|'+p+'|'+'|'.join([percent(rs[0]['complete_net_proxy']),percent(rs[1]['complete_net_proxy']),percent(rs[2]['complete_net_proxy']),percent(delta),*[percent(r['complete_net_proxy']) for r in rs[3:]],rs[2]['n_calculable']+'/'+rs[2]['n_total']])+'|')
    lines+=['','## 同財務覆蓋排序比較','','ETF加當季可觀察財務股票為共同子池；兩臂完全同母體，以動能或原70/15/15混合分排序，各類標準化再合併。以下**不去重**，隔離排序；去重版本亦保存，不能用主推薦同時改池的差當純品質。','','|季|全池股票|有財務股票|共同子池動能前10|混合前10|混合−動能|','|---|---:|---:|---:|---:|---:|']
    for p,s in source['summary'].items():
        a=indexed[(p,'COVERED_MOM_TOP10','MARK_CLOSE','25')]['complete_net_proxy'];b=indexed[(p,'COVERED_BLEND_TOP10','MARK_CLOSE','25')]['complete_net_proxy'];d=D(b)-D(a) if a and b else None
        if d is not None:quality.append(d)
        lines.append(f"|{p}|{s['qualified_stock']}|{s['financial_stock_observed']}|{percent(a)}|{percent(b)}|{percent(d)}|")
    lines+=['','## 實算結論與採用／拒絕','']
    if paired:lines.append(f"研究去重前10相對單純前10，完整季末價格代理可配對 {len(paired)} 季，其中 {sum(x>0 for x in paired)} 季正增量；算術平均差 {percent(sum(paired,D(0))/len(paired))}。這個差同時含ETF優先、財務覆蓋優先和去重，不能單稱選股品質因果。")
    if quality:lines.append(f"共同財務子池混合排序相對動能，完整季末價格代理可配對 {len(quality)} 季，其中 {sum(x>0 for x in quality)} 季正增量；平均差 {percent(sum(quality,D(0))/len(quality))}。只判本設定的探索結果，不換權重挑勝者；資料偏差與八季樣本不足以認證泛化。")
    lines+=['','保留這套已固定、可重算的季度菜單作人工研究介面；拒絕把排行榜叫績優認證或將價格代理結果升為正式策略。品質排序與去重若有正值亦只留候選結論，尚不採納為定版；沒有正增量的季與負結果全部列明。原始公司行動驗證不足，對材料疑點標籤不能當正確訓練真值。','','### 兩標籤與成本壓力','','|口徑|佣金/單邊滑價bps|研究−單純前10 平均差／正增量季|同財務混合−動能 平均差／正增量季|','|---|---|---|---|']
    for lab in ('MARK_CLOSE','NEXT_OPEN_EXIT'):
        for cost in ('25','50'):
            values=[]
            for a,b in [('ALL_RESEARCH_TOP10','ALL_MOM_TOP10'),('COVERED_BLEND_TOP10','COVERED_MOM_TOP10')]:
                diffs=[]
                for p in source['summary']:
                    av=indexed[(p,a,lab,cost)]['complete_net_proxy'];bv=indexed[(p,b,lab,cost)]['complete_net_proxy']
                    if av and bv:diffs.append(D(av)-D(bv))
                values.append(f"{percent(sum(diffs,D(0))/len(diffs))}／{sum(d>0 for d in diffs)}/{len(diffs)}" if diffs else 'UNKNOWN')
            lines.append(f"|{lab}|{cost}/10|{values[0]}|{values[1]}|")
    lines+=['','下一季開盤退出、50bps壓力、逐檔分布／正比例／最小最大及對三基準差見 [EFFECTS.csv](EFFECTS.csv)、[LABELS.csv](LABELS.csv)、[RELATIVE.csv](RELATIVE.csv)；2025Q4跨2026退出全部未成熟。季末估值標籤與退出標籤不得混成一條連續策略。','']
    for p,s in source['summary'].items():
        d=s['dates'];group=[r for r in top if r['period']==p];picks=[r for r in rec if r['period']==p]
        lines+=['## '+p,'',f"截止 {d['cutoff']}；季初開盤 {d['entry']}；季末收盤 {d['mark']}；下一季開盤 {d['exit'] or 'UNKNOWN（2026封存）'}；主檔 {d['snapshot']}。合格ETF {s['qualified_etf']}、股票 {s['qualified_stock']}、財務可觀察股票 {s['financial_stock_observed']}；合計Top20中的ETF {s['etf_in_top20']}。TSM：{s['TSM']['status']}，個股榜第{s['TSM'].get('asset_rank','UNKNOWN')}名，{s['TSM'].get('source','身分待核')}。",'','### 合計Top20（一列一檔）','','|排名|代號|類型|名稱|主題／產業|126日漲幅|動能百分位|財務混合分|20日成交額代理 百萬USD|入／未入Top10原因|','|---:|---|---|---|---|---:|---:|---:|---:|---|']
        for r in group:
            lines.append(f"|{r['rank']}|{r['ticker']}|{r['kind']}|{(r['name_zh']+' '+r['name']).strip().replace('|','/')}|{r['review_theme']} / {r['industry']}|{percent(r['return126'])}|{number(r['momentum_pct'])}|{number(r['blend_score'])}|{D(r['avg20_dollar_proxy'])/1000000:.2f}|{r['top10_reason']}|")
        lines+=['','### 研究Top10及限制','', '|序|代號|類型|原合併排名|理由／待核|','|---:|---|---|---:|---|']
        for r in picks:lines.append(f"|{r['recommendation_rank']}|{r['ticker']}|{r['kind']}|{r['rank']}|{r['top10_reason']}；{r['risk_note']}；財務{r['financial_status']}|")
        lines+=['',f"本期列 {len(picks)} 檔，不足10依固定去重／資格原因留空；替代順序依Top20榜及已登記的財務／主題順序，並非使用者配置。",'','使用者當季重心：________　最終固定名單：________','']
    lines+=['## 檔案與限制','','[TOP20](TOP20.csv)、[TOP10](TOP10.csv)同schema，含分數組成與申報時點；[各類前20附表](ASSET_TOP20.csv)、[全部比較方法名單](METHOD_SELECTIONS.csv)、[舊半年表對照](PREVIOUS_MENU_COMPARISON.csv)。舊表兩類各20、新表合計20；Q2/Q4截止不同，不將差異全稱方法效果。','','2017–2023不擴充研究，2024–2025也是多次曝光歷史；事後回選名單不是歷史事前選股。原則、資料／代碼hash與排除計數見 [SOURCES](SOURCES.json)及 [PROTOCOL](PROTOCOL.md)。完整每日PIT、原價、退市生命週期、權益、ETF穿透和實收成本不足，所有數字只為研究代理。']
    (OUT/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    files=['TOP20.csv','TOP10.csv','ASSET_TOP20.csv','METHOD_SELECTIONS.csv','EFFECTS.csv','LABELS.csv','RELATIVE.csv','PREVIOUS_MENU_COMPARISON.csv','USER_CHOICES.csv','REPORT.md','SOURCES.json','PROTOCOL.md']
    hashes={n:hashlib.sha256((OUT/n).read_bytes()).hexdigest() for n in files}
    hashes['predecessor_menu']=hashlib.sha256(old.read_bytes()).hexdigest()
    for n in ['tools/quarterly_selection.py','tools/report_quarterly_selection.py','tools/audit_quarterly_selection.py','tests/test_quarterly_menu.py','CODE/cash_ledger.py','CODE/gim_satellite_inputs.py','DATA/SEC_SECTION31_2017_2025.csv']:hashes[n]=hashlib.sha256((ROOT/n).read_bytes()).hexdigest()
    (OUT/'HASHES.json').write_text(json.dumps(hashes,indent=2)+'\n',encoding='utf-8');print('report',len(top),'top20 rows',len(rec),'recommendations',len(paired),'full pairs')
if __name__=='__main__':main()
