"""Summarize saved account-specific ETF core and stock alert ledgers."""
from collections import defaultdict
import csv
from decimal import Decimal as D
import hashlib
import json
import shutil
from statistics import correlation, mean

from tools.evaluate_watchlist_timing import LOCAL, ROOT
from tools.replay_etf_opportunity_defense import TASK, ARMS, COMMON_COSTS, prepare, serialize, risk_cash_partition
from tools.validate_us_core import restore


def pct(x):return 'UNKNOWN' if x is None else f'{float(x)*100:.2f}%'
def number(x):return 'UNKNOWN' if x is None else f'{float(x):,.2f}'


def main():
    work=LOCAL/TASK;out=ROOT/'RESULTS'/TASK
    m=json.loads((work/'METRICS.json').read_bytes());receipt=json.loads((work/'RECEIPT.json').read_bytes());audit=json.loads((work/'AUDIT.json').read_bytes())
    sensitivity=json.loads((work/'sensitivity/METRICS.json').read_bytes())
    sensitivity_receipt=json.loads((work/'sensitivity/RECEIPT.json').read_bytes())
    sensitivity_audit=json.loads((work/'sensitivity/AUDIT.json').read_bytes())
    if audit['status']!='PASS' or audit.get('signal_and_cash_reconstruction')!='PASS':raise ValueError('full audit incomplete')
    if sensitivity_audit['status']!='PASS' or sensitivity_audit.get('causal_risk')!='PASS':raise ValueError('sensitivity audit incomplete')
    args,_,_,_=prepare();sessions,panel,_,_,_,_,context,groups,_=args
    index={d:i for i,d in enumerate(sessions)}
    risk_cash=defaultdict(lambda:{'preopen':defaultdict(lambda:D(0)),'at_submission':defaultdict(lambda:D(0)),
        'buying_power_amount_days':D(0),'sessions':0})
    def add_risk_cash(cost,name,row,previous):
        trace=row.get('policy_trace',{});risk=trace.get('risk_control')
        if risk is None:return
        info=context[row['day']];scale=risk['risk_multiplier'] if risk['source_asof'] is not None else D(0)
        base_cap=D('.60') if trace['active_defense'] else D(1)
        demands=sum((max(0,q-previous.get(s,0))*info['marks'][s] for s,q in row['effective_target_shares'].items()),D(0))
        reserve=sum((t['reserve'] for t in row['tickets']),D(0))
        buckets=risk_cash_partition(row['prior_nav'],row['opening_buying_power'],base_cap,scale,row['targets'],demands,reserve)
        target=risk_cash[cost+'/'+name]
        for clock,values in buckets.items():
            if abs(sum(values.values(),D(0))-row['opening_buying_power'])>D('1e-16'):raise ValueError('risk cash reclassification failed')
            for k,v in values.items():target[clock][k]+=v
        target['buying_power_amount_days']+=row['opening_buying_power'];target['sessions']+=1
    events=defaultdict(lambda:{'alerts':[],'stock_entries':[],'sector_pnl':defaultdict(lambda:D(0)),
        'sector_exposure_days':defaultdict(lambda:D(0)),'past_correlations':[],
        'past_correlation_increases':0,'past_correlations_comparable':0,'prior_close_codown_days':0,'codown_observed_days':0,
        'etf_exposure_days':D(0),'stock_exposure_days':D(0),'cost_by_type':defaultdict(lambda:D(0))})
    navfile=work/'USD_NAV_EXPORT.csv';export_count=0
    with (work/'LEDGERS.jsonl').open('rb') as stream,navfile.open('w',encoding='utf-8',newline='') as nav:
        writer=csv.writer(nav);writer.writerow(('scenario','account','day','currency','nav','net_return','commission','section31','slippage'))
        for line in stream:
            a=json.loads(line);rows=restore(a['daily']);name=a['name'];cost=a['scenario']
            last=None;fees_check=[D(0)]*3;previous={}
            for row in rows:
                if last and row['day']<=last:raise ValueError('USD export date order')
                last=row['day']
                fees=[sum((f[k] for f in row['executions'] if f['shares']),D(0)) for k in ('commission','section31','slippage')]
                fees_check=[a+b for a,b in zip(fees_check,fees,strict=True)]
                add_risk_cash(cost,name,row,previous);previous=row['positions']
                writer.writerow((cost,name,row['day'],'USD',row['nav'],row['nav']/row['prior_nav']-1,*fees));export_count+=1
            expected=m['accounts'][cost][name]
            if len(rows)!=2262 or rows[-1]['nav']!=D(expected['end_nav']) or any(v!=D(expected[k]) for v,k in zip(fees_check,('commission','section31','slippage'),strict=True)):
                raise ValueError('USD export NAV or fees mismatch')
            if cost!='25c_10s' or not name.endswith('_raw') or name[:-4] not in ARMS:continue
            target=events[name[:-4]];prior={};prior_alert=False
            for j,row in enumerate(rows):
                day=row['day'];i=index[day];trace=row['policy_trace']
                for s,q in row['positions'].items():
                    if q and s in groups:target['sector_exposure_days'][groups[s]]+=q*panel[s][i].close/row['nav']
                    if q:target['stock_exposure_days' if s in groups else 'etf_exposure_days']+=q*panel[s][i].close/row['nav']
                for s,pnl in row['pnl'].items():
                    target['sector_pnl'][groups.get(s,'ETF')]+=pnl
                held=[s for s,q in prior.items() if q and s in groups]
                held_core=next((s for s in ('QQQ','SPY') if prior.get(s,0)),None)
                if held and held_core:
                    def daily(s,k):return float(panel[s][k].close/panel[s][k-1].close-1)
                    target['codown_observed_days']+=1
                    target['prior_close_codown_days']+=daily(held_core,i-1)<0 and sum(daily(s,i-1) for s in held)<0
                    for s in held:
                        try:
                            now=correlation([daily(s,k) for k in range(i-20,i)],[daily(held_core,k) for k in range(i-20,i)])
                            before=correlation([daily(s,k) for k in range(i-40,i-20)],[daily(held_core,k) for k in range(i-40,i-20)])
                            target['past_correlations'].append(now)
                            target['past_correlations_comparable']+=1
                            target['past_correlation_increases']+=now-before>=.20
                        except ValueError:
                            pass
                for fill in row['executions']:
                    s=fill['symbol']
                    if fill['shares']:
                        kind='stock' if s in groups else 'ETF'
                        for k in ('commission','section31','slippage'):target['cost_by_type'][kind+'_'+k]+=fill[k]
                    if s in groups and fill['shares']>0 and not prior.get(s,0):
                        core=trace['core']
                        windows={}
                        for h in (5,10,20,60):
                            windows[h]=(panel[s][i+h].close/panel[s][i].close-panel[core][i+h].close/panel[core][i].close-D('.007')) if core and i+h<len(sessions) else None
                        target['stock_entries'].append({'day':day,'symbol':s,'core':core,'relative_net_proxy':windows})
                if trace['active_defense'] and not prior_alert:
                    basket=tuple(trace['fixed_recovery_basket']);amounts={s:prior.get(s,0)*panel[s][i].close for s in basket if prior.get(s,0)}
                    windows={}
                    for h in (5,10,20,60):
                        windows[h]=(sum((amounts[s]*(panel[s][i+h].close/panel[s][i].close-1) for s in amounts),D(0))/sum(amounts.values(),D(0))) if amounts and i+h<len(sessions) else None
                    exit_index=next((k for k in range(j,len(rows)) if all(not rows[k]['positions'].get(s,0) for s in amounts)),None) if amounts else None
                    reentry_index=next((k for k in range(j+1,len(rows)) if not rows[k]['policy_trace']['active_defense'] and any(f['shares']>0 and f['symbol'] in amounts for f in rows[k]['executions'])),None) if amounts else None
                    any_stock_index=next((k for k in range(j+1,len(rows)) if not rows[k]['policy_trace']['active_defense'] and any(f['shares']>0 and f['symbol'] in groups for f in rows[k]['executions'])),None)
                    target['alerts'].append({'day':day,'basket':basket,'basket_return':windows,
                        'basket_fully_sold_day':rows[exit_index]['day'] if exit_index is not None else None,
                        'full_exit_delay_sessions':exit_index-j if exit_index is not None else None,
                        'first_reentry_day':rows[reentry_index]['day'] if reentry_index is not None else None,
                        'first_reentry_delay_sessions':reentry_index-j if reentry_index is not None else None,
                        'first_any_stock_entry_day':rows[any_stock_index]['day'] if any_stock_index is not None else None,
                        'first_any_stock_entry_delay_sessions':any_stock_index-j if any_stock_index is not None else None})
                prior=row['positions'];prior_alert=trace['active_defense']
            target['sector_exposure_days']={k:v/len(rows) for k,v in target['sector_exposure_days'].items()}
            target['etf_exposure_days']/=len(rows);target['stock_exposure_days']/=len(rows)
    if export_count!=audit['account_days']:raise ValueError('incomplete USD export')
    sensitivity_export=work/'sensitivity/USD_NAV_EXPORT.csv';sensitivity_count=0
    with (work/'sensitivity/LEDGERS.jsonl').open('rb') as stream,sensitivity_export.open('w',encoding='utf-8',newline='') as nav:
        writer=csv.writer(nav);writer.writerow(('scenario','account','day','currency','nav','net_return','commission','section31','slippage'))
        for line in stream:
            a=json.loads(line);rows=restore(a['daily']);cost,name=a['scenario'],a['name'];last=None;fees_check=[D(0)]*3;previous={}
            for row in rows:
                if last and row['day']<=last:raise ValueError('sensitivity USD export date order')
                last=row['day'];fees=[sum((f[k] for f in row['executions'] if f['shares']),D(0)) for k in ('commission','section31','slippage')]
                fees_check=[a+b for a,b in zip(fees_check,fees,strict=True)]
                add_risk_cash(cost,name,row,previous);previous=row['positions']
                writer.writerow((cost,name,row['day'],'USD',row['nav'],row['nav']/row['prior_nav']-1,*fees));sensitivity_count+=1
            expected=sensitivity['accounts'][cost][name]
            if len(rows)!=2262 or rows[-1]['nav']!=D(expected['end_nav']) or any(v!=D(expected[k]) for v,k in zip(fees_check,('commission','section31','slippage'),strict=True)):
                raise ValueError('sensitivity USD export NAV or fees mismatch')
    if sensitivity_count!=sensitivity_audit['account_days']:raise ValueError('incomplete sensitivity USD export')
    for n,values in events.items():
        alerts=values['alerts'];values['summary']={'alert_episodes':len(alerts),'basket_unknown':sum(not x['basket'] for x in alerts),
            'observed_20day_basket':sum(x['basket_return'][20] is not None for x in alerts),
            'positive_20day_basket':sum(x['basket_return'][20] is not None and x['basket_return'][20]>0 for x in alerts),
            'entries':len(values['stock_entries']),'entries_20day_observed':sum(x['relative_net_proxy'][20] is not None for x in values['stock_entries']),
            'entries_20day_beat_etf_after_proxy_cost':sum(x['relative_net_proxy'][20] is not None and x['relative_net_proxy'][20]>0 for x in values['stock_entries']),
            'mean_reentry_delay_sessions':mean(x['first_reentry_delay_sessions'] for x in alerts if x['first_reentry_delay_sessions'] is not None) if any(x['first_reentry_delay_sessions'] is not None for x in alerts) else None,
            'mean_past_20day_stock_etf_correlation':mean(values['past_correlations']) if values['past_correlations'] else None}
        del values['past_correlations']
    (out/'EVENT_DIAGNOSTICS.json').write_bytes(serialize(events))
    a=m['accounts']['25c_10s']
    def readiness(name,table):
        cases=[]
        for cost in ('25c_10s','50c_10s'):
            values=table[cost];bench=m['accounts'][cost];raw=values[name+'_raw'];risk=values[name+'_12v']
            raw_pass=D(raw['mdd'])>=D('-.25') and all(D(raw['cagr'])>D(bench[s+'_raw']['cagr']) for s in ('SPY','QQQ','SMH'))
            time=all(all(D(risk['periods'][p]['cagr'])>D(bench[s+'_12v']['periods'][p]['cagr']) for s in ('SPY','QQQ','SMH')) for p in ('2019-2021','2022-2025'))
            risk_pass=D(risk['mdd'])>=D('-.25') and time and all(D(risk['cagr'])>D(bench[s+'_12v']['cagr']) for s in ('SPY','QQQ','SMH'))
            cases.append((raw_pass,risk_pass))
        return {'raw':all(x[0] for x in cases),'risk':all(x[1] for x in cases)}
    qualification={n:readiness(n,m['accounts']) for n in ARMS}
    sensitivity_names=('gap08','gap12','monthly_core_etf','monthly_core_opportunity','quality_unfiltered','quality_opportunity')
    sensitivity_qualification={n:readiness(n,sensitivity['accounts']) for n in sensitivity_names}
    lines=['# ETF 基底、個股機會與惡化防禦','',
        '以歷史可得資料建立 ETF 基底與個股相對強弱代理；逐組用各自實際模型持倉產生警報。有限代理資料研究，不是正式個人淨績效。2016暖機，2017–2025，2026封存。','',
        '|方案|原始CAGR|最大回撤|12%目標波動CAGR|12%目標波動回撤|','|---|---:|---:|---:|---:|']
    for n in (*ARMS,'SPY','QQQ','SMH','ON'):
        raw,risk=a[n+'_raw'],a[n+'_12v']
        lines.append(f'|{n}|{pct(raw["cagr"])}|{pct(raw["mdd"])}|{pct(risk["cagr"])}|{pct(risk["mdd"])}|')
    if not any(any(v.values()) for v in (*qualification.values(),*sensitivity_qualification.values())):
        lines.insert(2,'**本輪六組主要方案及六項追加敏感度均未通過兩路升階資格。ETF 基底方向保留，未證明個股與警報帶來穩健增量。**')
    lines+=['','機會門檻以個股過去126日報酬高於當時ETF至少10個百分點為代理，超過模型的往返摩擦，但不是經校準的預期報酬。QQQ／SPY基底須通過過去200MA與63日波動條件，目標ETF至少60%；股票最多兩檔合計40%，無股票機會時可全持ETF，無合格ETF留現金。以[發行商ETF資料](https://www.invesco.com/qqq-etf/en/about.html)核基金身份，不以2026表現選參。',
        '', '市場警報：SPY過去3日跌至少2%，且相對此前3日惡化至少1個百分點。持倉警報：各帳戶前收持股市值加權5日跌至少5%，且至少一半持股下跌；少於兩檔為UNKNOWN。觸發後股票目標降至0、ETF目標60%，其餘現金；使用觸發時固定籃及市場20MA判定恢復，避免因已賣出弱股虛構恢復。防禦組同時改變個股與總曝險，不能把帳戶差距單稱為選股能力；下方分開揭露實際ETF與個股曝險及成本。',
        '', '這些是各自連續帳戶的已實際模擬委託與持倉；成交、買力與交割都影響下一次警報。60%是目標而非成交保證。風險帳戶以對應未縮放原始帳過去63日波動計算12%目標倍率，選股與警報仍使用風險帳自己的實際持倉；實際波動可能不同於12%，且ETF基準沿用前案影子持倉重播，訊號到成交時序存在差異。',
        '', '## 事件與帳戶歸因','','|方案|警報次數|固定籃UNKNOWN|20日可觀察|籃子20日上漲次數|個股進場|20日相對ETF扣摩擦勝出／可觀察|',
        '|---|---:|---:|---:|---:|---:|---:|']
    for n in ARMS:
        e=events[n]['summary'];lines.append(f'|{n}|{e["alert_episodes"]}|{e["basket_unknown"]}|{e["observed_20day_basket"]}|{e["positive_20day_basket"]}|{e["entries"]}|{e["entries_20day_beat_etf_after_proxy_cost"]}/{e["entries_20day_observed"]}|')
    lines+=['','|方案|平均ETF曝險|平均個股曝險|ETF佣金|個股佣金|ETF滑價|個股滑價|','|---|---:|---:|---:|---:|---:|---:|']
    for n in ARMS:
        e=events[n];c=e['cost_by_type']
        lines.append(f'|{n}|{pct(e["etf_exposure_days"])}|{pct(e["stock_exposure_days"])}|{number(c.get("ETF_commission",0))}|{number(c.get("stock_commission",0))}|{number(c.get("ETF_slippage",0))}|{number(c.get("stock_slippage",0))}|')
    lines+=['','正報酬籃只是一個事後可能錯過反彈的診斷，不是可直接加總的損益，也不單獨證明警報錯誤。事件可能重疊；缺籃及尾端不足保留UNKNOWN。5／10／20／60日、完全賣出、原籃首次再入及任意個股首次重新買進的日期與交易日延遲、個股/ETF/產業損益在EVENT_DIAGNOSTICS；額外成本及資金占用已反映在完整帳戶。平均原籃再入延遲僅含有實際再入者，未再入不填零。該檔亦記前收股票／持有ETF共跌及過去20日相關相對前20日上升至少0.20的次數；相關是觀察指標，未冒稱警報觸發器。',
        '', '## 資格與限制','',f'兩路資格（原始報酬勝三ETF且回撤≤25%，或12v全期及兩時段勝三ETF且回撤≤25%；主成本及50bps均須成立）：`{qualification}`。25%沿用前案已登錄的研究預算，本單初始協定未另立新預算；實際回撤並列，使用者尚未指定正式硬值。全部期間已反覆研究，不稱全新樣本外。',
        '', '資料母體是歷史快照形成的84股加2020年後21股，存在已知退出／身份及全期資料可得性排除，不能代表完整美股。調整價、股息／扣稅、歷史券商實收、完整停牌及ETF歷史穿透權重未正式認證。公開[富邦費率](https://www.fbs.com.tw/OverseasStocks/OverseasStocks)只作明確成本情境，個人與歷史實收另核；2026費率與行情未用於歷史調參。',
        '', 'ETF-only、無優勢門檻、門檻、單一及合併警報的完整帳戶、逐年／12與36月滾動／費用／現金留METRICS；終值對數配對歸因留paired_bridges。風險帳原METRICS現金分類的防禦欄同時含機會空缺，故依實際目標與風險倍率另重建RISK_CASH_RECLASSIFICATION；不得將混合欄位當成純防禦。原始及12v三固定基準均同引擎同費用；ON僅歷史條件對照。原生帳本、逐日持股、委託及USD匯出留DATA/local；不得把代理結果視為實盤配置。']
    lines+=['','## 追加的有限敏感度','','這些配對在主矩陣結果曝光後登錄，非盲測。財務配對只保留當時申報且150日內可辨識的非負營收成長和正自由現金流率；資料未知／過期不是零。quality兩組共用可觀察子池，隔離相對ETF門檻；與原全池相比另含資料覆蓋差異。', '',
        '|敏感度|原始CAGR|原始回撤|12v CAGR|12v回撤|','|---|---:|---:|---:|---:|']
    for n in sensitivity_names:
        raw=sensitivity['accounts']['25c_10s'][n+'_raw'];risk=sensitivity['accounts']['25c_10s'][n+'_12v']
        lines.append(f'|{n}|{pct(raw["cagr"])}|{pct(raw["mdd"])}|{pct(risk["cagr"])}|{pct(risk["mdd"])}|')
    lines+=['',f'追加敏感度相同資格檢查：`{sensitivity_qualification}`。08/12為相對ETF過去126日優勢門檻；monthly_core為月初選ETF，資格失效可立即退出，月中不重新入場。']
    (out/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
    annual=['# 逐年、成本與風險','','|成本|帳戶|年|報酬|期末USD|最大回撤|曝險|佣金|滑價|','|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for cost,accounts in m['accounts'].items():
        for name,v in accounts.items():
            for year,x in v['annual'].items():
                annual.append(f'|{cost}|{name}|{year}|{pct(x["net_return"])}|{number(x["end_nav"])}|{pct(x["mdd"])}|{pct(x["avg_exposure"])}|{number(x["commission"])}|{number(x["slippage"])}|')
    for cost,accounts in sensitivity['accounts'].items():
        for name,v in accounts.items():
            for year,x in v['annual'].items():
                annual.append(f'|{cost}|{name}|{year}|{pct(x["net_return"])}|{number(x["end_nav"])}|{pct(x["mdd"])}|{pct(x["avg_exposure"])}|{number(x["commission"])}|{number(x["slippage"])}|')
    (out/'ANNUAL.md').write_text('\n'.join(annual)+'\n',encoding='utf-8',newline='\n')
    shutil.copy2(work/'METRICS.json',out/'METRICS.json');shutil.copy2(work/'sensitivity/METRICS.json',out/'SENSITIVITY_METRICS.json')
    if len(risk_cash)!=60 or any(v['sessions']!=2262 for v in risk_cash.values()):raise ValueError('risk cash classification coverage')
    (out/'RISK_CASH_RECLASSIFICATION.json').write_bytes(serialize(risk_cash))
    (out/'AUDIT.json').write_bytes(serialize({'main':audit,'sensitivity':sensitivity_audit,
        'accounts':audit['accounts']+sensitivity_audit['accounts'],'account_days':audit['account_days']+sensitivity_audit['account_days'],
        'usd_exports':'PASS_NAV_FEES_DATES','usd_export_rows':export_count+sensitivity_count}))
    receipt['usd_export_sha256']=hashlib.sha256(navfile.read_bytes()).hexdigest();receipt['event_diagnostics_sha256']=hashlib.sha256((out/'EVENT_DIAGNOSTICS.json').read_bytes()).hexdigest()
    receipt['usd_export_rows']=export_count;receipt['qualification']=qualification
    receipt['sensitivity']=sensitivity_receipt;receipt['sensitivity_qualification']=sensitivity_qualification
    receipt['risk_cash_reclassification_sha256']=hashlib.sha256((out/'RISK_CASH_RECLASSIFICATION.json').read_bytes()).hexdigest()
    receipt['report_sha256']=hashlib.sha256((out/'REPORT.md').read_bytes()).hexdigest()
    receipt['annual_sha256']=hashlib.sha256((out/'ANNUAL.md').read_bytes()).hexdigest()
    receipt['sensitivity_usd_export_rows']=sensitivity_count;receipt['sensitivity_usd_export_sha256']=hashlib.sha256(sensitivity_export.read_bytes()).hexdigest()
    (out/'SOURCES.json').write_bytes(serialize(receipt))
    print(json.dumps({'accounts':audit['accounts']+sensitivity_audit['accounts'],'account_days':audit['account_days']+sensitivity_audit['account_days'],
        'export_rows':export_count+sensitivity_count,'qualification':qualification,'sensitivity_qualification':sensitivity_qualification},sort_keys=True))


if __name__=='__main__':main()
