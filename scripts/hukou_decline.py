# -*- coding: utf-8 -*-
import sys, json, hashlib, io
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd

REPO = r'D:/_urbansim_work/urban_rural_cluster_sim'
h21 = pd.read_csv(REPO + '/panel/H_panel_2021_xjuan.csv', encoding='utf-8-sig')
h20 = pd.read_csv(REPO + '/panel/H_panel_raw_2010_2020.csv', encoding='utf-8-sig')

# H2020 rows: year=2020, by code
print('H20 cols:', list(h20.columns)[:12])
ycol = [c for c in h20.columns if '年' in c][0]
h20v = h20[h20[ycol] == 2020].copy()
print('H2020 rows', len(h20v))

h21['code'] = h21['code'].astype(str).str.zfill(6)
codecol = [c for c in h20v.columns if '代码' in c][0]
h20v[codecol] = h20v[codecol].astype(str).str.zfill(6)
hcol = [c for c in h20v.columns if '户籍' in c][0]
h20v['_h20'] = pd.to_numeric(h20v[hcol], errors='coerce')

m = h21.merge(h20v[[codecol, '_h20']], left_on='code', right_on=codecol, how='inner')
print('merged (code match, H2021 vs H2020):', len(m))
m = m.dropna(subset=['H_wan','_h20'])
m = m[(m['H_wan']>0) & (m['_h20']>0)]
print('valid both:', len(m))
# 口径核对: H2020 数研面板单位万人? 检查量级
ratio = m['H_wan']/m['_h20']
print('ratio H21/H20 median %.3f  p05 %.3f  p95 %.3f' % (ratio.median(), ratio.quantile(.05), ratio.quantile(.95)))
# 若中位≈1 则同单位; 否则×10换算
k = 1.0
if 0.5 < ratio.median() < 2: k = 1.0
elif 5 < ratio.median() < 20: k = 10.0   # H_wan 是万人, H20 是...试探
m['H2020_wan'] = m['_h20'] * (1.0 if 0.5 < ratio.median() < 2 else 0.1 if 0.05 < ratio.median() < 0.2 else 1.0)
# 用中位比归一: H2020_adj = _h20 * (median ratio). 直接算变化率更稳:
m['chg_pct'] = (m['H_wan'] - m['_h20']) / m['_h20'] * 100
m = m[m['chg_pct'].abs() < 40]  # 护栏: 年度变化>40%视为口径异常
m['chg_pct'] = (m['H_wan'] - m['_h20'])/m['_h20']*100
decl = m[m['chg_pct'] < 0]
print('FINAL n=%d | 户籍下降县: %d (%.1f%%) | median chg %.2f%%' % (len(m), len(decl), 100*len(decl)/len(m), m['chg_pct'].median()))
top = m.nsmallest(15,'chg_pct')[['county','province','city','_h20','H_wan','chg_pct']]
print(top.to_string(index=False))
# 按 G 分级/象限交叉
out = m.sort_values('chg_pct')[['county','province','city','code','_h20','H_wan','chg_pct']].round(3)
out.columns = ['county','province','city','county_code','H2020_wan','H2021_wan','chg_pct_20_21']
out.to_csv(REPO + '/outputs/hukou_decline_2020_2021.csv', index=False, encoding='utf-8-sig')
res = {'n_compared': int(len(m)), 'n_declining': int(len(decl)), 'declining_pct': round(100*len(decl)/len(m),1),
       'median_chg_pct': round(float(m['chg_pct'].median()),2),
       'decl_median': round(float(decl['chg_pct'].median()),2) if len(decl) else None,
       'top10': out.head(10).to_dict('records'),
       'source': 'H2021=县域统计年鉴县市卷2022(GitHub data889镜像,纸质口径2021年末); H2020=数研Lab原始sheet 2020年末; code匹配+|chg|<40%护栏'}
io.open(REPO + '/outputs/hukou_decline_analysis.json','w',encoding='utf-8').write(json.dumps(res,ensure_ascii=False,indent=1))
print('saved')
