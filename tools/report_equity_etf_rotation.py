"""Save public summaries for the equity-only ETF matrix and paired G study."""
import hashlib
import json
from pathlib import Path
import shutil
from tools.replay_equity_etf_rotation import TASK, ETFS, DESIGNS, COMMON_COSTS, LOCAL, ROOT, serialize


def pct(x): return f'{float(x)*100:.2f}%'
def main():
    work=LOCAL/TASK;out=ROOT/'RESULTS'/TASK
    m=json.loads((work/'METRICS.json').read_bytes())
    g=json.loads((work/'g_pairs/METRICS.json').read_bytes())
    source=json.loads((work/'RECEIPT.json').read_bytes())
    gs=json.loads((work/'g_pairs/RECEIPT.json').read_bytes())
    audits=[json.loads((work/'AUDIT.json').read_bytes()),json.loads((work/'g_pairs/AUDIT.json').read_bytes())]
    if any(x['status']!='PASS' for x in audits):raise ValueError('account audit incomplete')
    a=m['accounts']['25c_10s'];b=g['accounts']['25c_10s']
    lines=['# 股票型 ETF 篩選與輪動研究','',
      '本輪使用17檔股票型ETF，2016暖機、2017–2025、USD100000連續帳戶；排除債券、國庫券、黃金、SOXX、槓桿及反向ETF。資料為有限、可能存活偏誤的調整價代理，非正式個人實收。2026封存。','',
      '9個篩選×持有主要方案及其成本、容量與12%波動匹配帳戶；另有同池等權、歷史ON及三固定ETF對照，以及有／無G與較慢換倉配對。', '',
      '|方案|CAGR|最大回撤|12%目標波動 CAGR|12%目標波動最大回撤|','|---|---:|---:|---:|---:|']
    for name in (*DESIGNS,'equal_annual','equal_G','walkforward','SPY','QQQ','SMH','ON'):
        x,y=a[name+'_raw'],a[name+'_12v']
        lines.append(f'|{name}|{pct(x["cagr"])}|{pct(x["mdd"])}|{pct(y["cagr"])}|{pct(y["mdd"])}|')
    lines+=['','## 同規則防禦與持有期配對','','|選擇／持有|有G CAGR／回撤|無G CAGR／回撤|有G 12v CAGR|無G 12v CAGR|','|---|---:|---:|---:|---:|']
    for selector in ('L','P'):
      for h,freq in (('Q','quarter'),('Q','halfyear'),('B','month')):
        x=f'{selector}_{h}_{freq}'
        v=b[x+'_G_raw'];u=b[x+'_noG_raw']
        lines.append(f'|{x}|{pct(v["cagr"])} / {pct(v["mdd"])}|{pct(u["cagr"])} / {pct(u["mdd"])}|{pct(b[x+"_G_12v"]["cagr"])}|{pct(b[x+"_noG_12v"]["cagr"])}|')
    lines+=['','L為126日動能，P為動能乘過去持續性；Q季／半年檢查，B月度排名緩衝。有G依SPY200日均線把總目標曝險設為100%或50%；無G的目標為100%，無合格候選時保留現金。實際曝險、回撤與風險目標仍須分開比較。','',
      '原始及12v帳戶、逐年、12／36月滾動、費用、持倉、周轉及額外成本情境保留在METRICS.json與G_PAIRS_METRICS.json。輪動事件採實際首筆買入日，5／10／20／60日重疊診斷不能加總為策略收益；見ROTATIONS.json。精確每票成本、未成交、已交割買力與進出場反映在帳本；模擬滑價及個人費率仍未知。','',
      '本輪最強策略應和同期SPY／QQQ／SMH、同池等權及分段與成本壓力同時判定；不得因單一全期年化較高而宣稱勝出或正式定版。完整歷史退市、分配扣稅、ETF穿透及券商帳務未獲正式認證。','',
      '核帳證據：主矩陣176帳戶、398112帳戶日；G配對120帳戶、271440帳戶日。每日最高15票，銀行買力不預支未交割賣款。原ON只作歷史對照，不以九股回填本輪候選池。']
    (out/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    for src,dst in ((work/'METRICS.json','METRICS.json'),(work/'g_pairs/METRICS.json','G_PAIRS_METRICS.json'),
                    (work/'ROTATIONS.json','ROTATIONS.json'),(work/'FRICTION_BREAKEVEN.json','FRICTION_BREAKEVEN.json')):
        shutil.copy2(src,out/dst)
    (out/'SOURCES.json').write_bytes(serialize({'main':source,'g_pairs':gs,'equity_etfs':ETFS,
      'excluded':['BIL','IEF','TLT','GLD','SOXX'],'caveat':'finite proxy universe, delisting and dividends not certified',
      'public_file_sha256':{n:hashlib.sha256((out/n).read_bytes()).hexdigest() for n in ('METRICS.json','G_PAIRS_METRICS.json','ROTATIONS.json','FRICTION_BREAKEVEN.json')}}))
    (out/'AUDIT.json').write_bytes(serialize({'main':audits[0],'g_pairs':audits[1],'accounts':296,'account_days':669552}))
    print('Saved 296-account report and source hashes')


if __name__=='__main__':main()
