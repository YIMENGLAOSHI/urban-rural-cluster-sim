# -*- coding: utf-8 -*-
import sys, json, hashlib, io
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd

REPO = r'D:/_urbansim_work/urban_rural_cluster_sim'
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()

hd = pd.read_csv(REPO + '/outputs/hukou_decline_2020_2021.csv', encoding='utf-8-sig')
hd = hd[(hd['chg_pct_20_21'].abs() <= 5) & (hd['chg_pct_20_21'] < 0)]
A_name = set(hd['province'].astype(str) + '|' + hd['county'].astype(str))
print('A 户籍转降:', len(A_name))

q = pd.read_csv(REPO + '/outputs/quad_overlap_ranking.csv', encoding='utf-8-sig')
q['key'] = q['province'].astype(str) + '|' + q['county'].astype(str)
q['A_hukou_decline'] = q['key'].isin(A_name).astype(int)

# B: 716 (quad 已有 in716 旗标, 但那是覆盖面板子集; 直接用名字全集核对)
p716 = pd.read_csv(REPO + '/panel/priority_shrinkage_716.csv', encoding='utf-8-sig')
B_name = set(p716['province'].astype(str) + '|' + p716['county_name'].astype(str))
q['B_716'] = q['key'].isin(B_name).astype(int)

# D: HH 30 县名
sp = json.load(io.open(REPO + '/outputs/spatial_moran_results.json', encoding='utf-8'))
D_names = set(str(x) for x in sp['top_HH_counties'])
q['D_HH'] = q['county'].astype(str).isin(D_names).astype(int)

# A 全集（quad 外的县也标）：把 A 名单拼成独立表
hd_out = hd.copy()
hd_out['A'] = 1
hd_out['key'] = hd_out['province'].astype(str) + '|' + hd_out['county'].astype(str)
hd_out['B_716'] = hd_out['key'].isin(B_name).astype(int)
hd_out['D_HH'] = hd_out['county'].astype(str).isin(D_names).astype(int)
hd_out['C_q1'] = 0

# 统计
nA = len(A_name)
AB = q[q['A_hukou_decline'] + q['B_716'] == 2]
AB = pd.concat([AB, hd_out[hd_out['B_716'] == 1]])
AB = AB.drop_duplicates(subset=['key'])
print('A∩B:', len(AB))
nB = len(B_name)
print('B 716:', nB)
import itertools
p_AB = nA / 2779 * nB / 2779 * 2779  # 独立期望
print('独立期望 A∩B ≈ %.0f, 实际 %d, 富集 %.1f×' % (p_AB, len(AB), len(AB) / max(p_AB, 1)))

# 四层(A户籍转降×B716×D走廊×Q1): AB ∩ Q1
ABQ = AB[AB['quadrant'].astype(str).str.startswith('Q1')] if 'quadrant' in AB.columns else AB.iloc[0:0]
print('A∩B∩Q1:', len(ABQ))
ABQD = ABQ[ABQ['D_HH'] == 1]
print('A∩B∩Q1∩D_HH:', len(ABQD))

cols = [c for c in ['county','province','city','chg_pct_20_21','H2020_wan','H2021_wan','work_pct_2020','dG','G2020_wan','priority_tier','composite_risk'] if c in AB.columns]
out = AB.sort_values('chg_pct_20_21')[cols]
out.to_csv(REPO + '/outputs/four_layer_intersection_v2.csv', index=False, encoding='utf-8-sig')
prov = AB.groupby('province').size().sort_values(ascending=False).head(10)
print('A∩B 省份:'); print(prov.to_string())
print('A∩B TOP10:'); print(out.head(10).to_string(index=False))

res = {'A': nA, 'B': nB, 'A∩B': int(len(AB)), 'chance_expected': round(p_AB, 1), 'enrichment_x': round(len(AB)/max(p_AB,1), 1),
       'A∩B∩Q1': int(len(ABQ)), 'A∩B∩Q1∩HH': int(len(ABQD)),
       'prov_top': prov.to_dict(),
       'top10': out.head(10).round(2).to_dict('records'),
       'note': '四层确认: A=户籍转降(可信带±5%,FCF#72) B=716紧急名单 D=LISA HH走廊(Q1象限来自复合风险面板); 富集倍数=观测/独立期望'}
io.open(REPO + '/outputs/four_layer_summary_v2.json', 'w', encoding='utf-8').write(json.dumps(res, ensure_ascii=False, indent=1))
print('saved')
