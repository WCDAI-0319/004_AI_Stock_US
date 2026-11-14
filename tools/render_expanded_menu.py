"""Render the fixed historical candidate menu; never load market prices."""
import csv, hashlib, json
from pathlib import Path
from tools.attribute_nine_stock import ROOT

OUT = ROOT/'RESULTS/us-halfyear-expanded-candidate-menu-20261114'
OLD = ROOT/'RESULTS/us-four-halfyear-ranking-extract-20261113/RANKINGS.csv'
OLD_POOL = ROOT/'RESULTS/us-c2-etf-stock-opportunity-continue-20261113/SOURCES.json'

def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def safe(s):
    return str(s or '未知').replace('|', '/').replace('\n', ' ')

def main():
    cand=rows(OUT/'CANDIDATES.csv'); suggestions=rows(OUT/'SUGGESTIONS.csv')
    manifest=json.loads((OUT/'SOURCES.json').read_text(encoding='utf-8'))
    old=rows(OLD); old_stock=set(json.loads(OLD_POOL.read_text(encoding='utf-8'))['historical_pool']['groups'])
    old_etf={p:{r['ticker'] for r in old if r['period']==p and r['model']=='ETF_6M_SUPPLEMENT'} for p in manifest['summary']}
    comp=[]
    for r in cand:
        present=r['ticker'] in (old_etf[r['period']] if r['kind']=='ETF' else old_stock)
        comp.append({'period':r['period'],'kind':r['kind'],'rank':r['rank'],'ticker':r['ticker'],'old_pool_member':str(present).lower(),'new_to_old_pool':str(not present).lower()})
    with (OUT/'POOL_COMPARISON.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(comp[0]));w.writeheader();w.writerows(comp)
    new={(r['period'],r['kind'],r['ticker']):r['new_to_old_pool']=='true' for r in comp}
    txt=['# 2024–2025 四期擴充候選菜單', '',
      '**定位：歷史動能候選清單與機械式研究建議，並非已驗證基本面良好、原模型實選、使用者選股或投資建議。** 2026 行情封存；此單沒有新回測。', '',
      '來源是截止日前 NYSE 主檔快照與 Stooq 調整價量代理，不是完整當日全市場，也不是已證實可成交的無存活偏差資料。快照後上市、退市、改碼、停牌及證券權益均可能不完整；ETF 持股穿透與真實分散度未知。調整價×調整量是流動性代理；126 日漲幅不能稱經認證的含息淨報酬。個股財務品質、獲利能力、規模與藥品研發風險未作基本面審核，波動可能很大。', '',
      '每期 ETF 與股票分開依截止日前 126 個交易日漲幅排序，價格至少 5 美元、20 日平均成交金額代理至少 1,000 萬美元；前十名加粗。ETF 及個股類別、主題為歷史主檔或名稱推定；名稱代理不代表已驗證 ETF 實際持股。建議先選最多 5 檔不同名稱主題 ETF，再選最多 5 檔不同主檔產業個股，避開可辨識的同主題集中，未能穿透持股，仍可能高度重疊。空位不硬補；替代名額依同榜後順位及相同規則考量。', '',
      '舊池對照是前案 17 檔 ETF 與約 105 檔半導體／工業／公用事業個股，故舊池會漏掉許多 AI、醫療與其他產業；「新增」僅指不在舊池，不代表新上市。舊模型排名與實際選入仍見 [前案排名](../us-four-halfyear-ranking-extract-20261113/RANKINGS.csv)，不可與本單建議混同。', '',
      '明確排除 SOXX、槓桿／反向 ETF、債券、商品及其他規則命中項；不明 ETF 分類、無法唯一對應代碼、資料不足 127 個交易日、低於流動性或價格門檻者不列。礦業股票 ETF 可能入列，但承受商品價格相關風險。各排除數與來源哈希見 [SOURCES.json](SOURCES.json)；來源與細則見 [PROTOCOL.md](PROTOCOL.md)。', '',
      'TSM 為 NYSE 掛牌 ADR/ADS，四期皆合格但未進股票 Top20；各期名次見下。其身分亦見 [台積電 2024 年報](https://investor.tsmc.com/sites/ir/sec-filings/2024%2020-F.pdf)。', '']
    for period,info in manifest['summary'].items():
        txt += [f'## {period}', '', f"截止 {info['cutoff']}；決策日 {info['decision_day']}；主檔快照 {info['snapshot']}。合格 ETF {info['qualified_etf']}、股票 {info['qualified_stock']}；TSM 股票排名 {info['TSM'].get('rank','未知')}。", '']
        for kind,label in [('ETF','ETF Top20'),('STOCK','個股 Top20')]:
            txt += [f'### {label}', '', '| 排名 | 代號 | 名稱 | 類別／主題 | 126日漲幅 | 日均成交額代理（百萬美元） | 舊池新增 |', '|---:|---|---|---|---:|---:|---|']
            for r in [x for x in cand if x['period']==period and x['kind']==kind]:
                rank=int(r['rank']); display=f'**{rank}**' if rank<=10 else str(rank)
                name=' / '.join(x for x in [r['name_zh'],r['name']] if x)
                scope=(r['bucket']+'；'+('主檔股票類' if r['etf_scope_basis']=='MASTER_EQUITY' else '名稱代理')) if kind=='ETF' else f"{r['sector_zh'] or r['sector']} / {r['industry']} / {r['venue']} / {r['security_class']}"
                txt.append(f"| {display} | {safe(r['ticker'])} | {safe(name)} | {safe(scope)} | {float(r['return126'])*100:.2f}% | {float(r['avg20_dollar_volume_proxy'])/1e6:.2f} | {'是' if new[(period,kind,r['ticker'])] else '否'} |")
            txt.append('')
        txt += [f"### 研究端建議（{info['recommendations']} 檔）", '', '| 順位 | 類型 | 代號 | 名稱 | 理由 |', '|---:|---|---|---|---|']
        for r in [x for x in suggestions if x['period']==period]:
            name=' / '.join(x for x in [r['name_zh'],r['name']] if x)
            txt.append(f"| {r['recommendation_rank']} | {r['kind']} | {safe(r['ticker'])} | {safe(name)} | {safe(r['rationale'])} |")
        txt += ['', '使用者重心：________　固定候選：________　備註：________', '']
    txt += ['## 使用方式與限制', '', '四期空格及 [可填 CSV](USER_SELECTION_TEMPLATE.csv) 保持空白。現在回頭選擇 2024–2025 名單是事後情境，不能宣稱當時已事前選到；半年內名單固定不等於股數或權重固定。未經使用者決定，不啟動依所選名單的新回測。', '', '數據明細：[候選 CSV](CANDIDATES.csv)、[建議 CSV](SUGGESTIONS.csv)、[舊池對照 CSV](POOL_COMPARISON.csv)。原件封存 SHA 與來源日期見 SOURCES.json。']
    (OUT/'REPORT.md').write_text('\n'.join(txt)+'\n',encoding='utf-8')
    manifest['comparison_inputs']={str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in (OLD,OLD_POOL)}
    (OUT/'SOURCES.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('rendered',len(cand),'candidates,',len(suggestions),'suggestions')

if __name__=='__main__':main()
