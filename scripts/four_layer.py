# -*- coding: utf-8 -*-
import sys, json, hashlib, io
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd

REPO = r'D:/_urbansim_work/urban_rural_cluster_sim'
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()

# Layer A: 户籍转降 (可信带下降县)
hd = pd.read_csv(REPO + '/outputs/hukou_decline_2020_2021.csv', encoding='utf-8-sig')
hd = hd[(hd['chg_pct_20_21'].abs() <= 5) & (hd['chg_pct_20_21'] < 0)]
A = set(hd['county_code'].astype(str).str.zfill(6))
print('Layer A 户籍转降:', len(A))

# Layer B: 716 紧急名单
try:
    p716 = pd.read_csv(REPO + '/panel/priority_shrinkage_716.csv', encoding='utf-8-sig')
    codecol = [c for c in p716.columns if 'code' in c.lower() or '代码' in c][0]
    B = set(p716[codecol].astype(str).str.zfill(6))
except Exception as e:
    print('716 code col issue:', e); B = set()
print('Layer B 716名单:', len(B))

# Layer C: 治理靶心 226 (Q1∩716∩财政弱) —— 用 quad 文件的县
q = pd.read_csv(REPO + '/outputs/quad_overlap_ranking.csv', encoding='utf-8-sig')
qcol = [c for c in q.columns if 'code' in c.lower() or '代码' in c]
if qcol:
    C = set(q[qcol[0]].astype(str).str.zfill(6))
else:
    C = set()  # 按名匹配兜底
print('Layer C 靶心:', len(C))

# Layer D: HH 流出走廊
try:
    sp = json.load(io.open(REPO + '/outputs/spatial_moran_results.json', encoding='utf-8'))
    hh = sp.get('lisa', {}).get('HH_counties') or sp.get('HH_counties') or []
    D = set(str(x).zfill(6) for x in hh) if hh else set()
except Exception as e:
    D = set()
print('Layer D HH走廊:', len(D))

# 匹配键: 优先 code; C/D 若无 code 用 (省,县) 名
namekey = lambda df: set(df.get('province','').astype(str)+'|'+df.get('county_name', df.get('county','')).astype(str))
A_names = set(hd['province'].astype(str)+'|'+hd['county'].astype(str))

res = {}
# A∩B
inter_AB = A & B if B else set()
# A∩C: C 无 code 时按名
if C:
    AC = A & C
else:
    qc = set(q['province'].astype(str)+'|'+q.iloc[:,0].astype(str)) if len(q.columns)>0 else set()
    AC = A_names & qc
# A∩D
AD = A & D if D else set()
res['A'] = len(A); res['B'] = len(B); res['C'] = len(C); res['D'] = len(D)
res['A∩B'] = len(inter_AB); res['A∩C'] = len(AC); res['A∩D'] = len(AD)

# 四层全中: A ∩ (B∪C 若C按名→混合难) —— 简化: A∩B∩(C∪D按可得)
if C:
    quad = A & B & C
elif D:
    quad = A & B & D
else:
    quad = inter_AB
res['A∩B∩(C或D)'] = len(quad)
print(json.dumps(res, ensure_ascii=False, indent=1))

# 输出 A∩B 明细榜(户籍转降 且 在716紧急名单 = 双重确认最高优先)
if B:
    det = hd[hd['county_code'].astype(str).str.zfill(6).isin(inter_AB)].copy()
    det = det.sort_values('chg_pct_20_21')
    cols = [c for c in ['county','province','city','county_code','H2020_wan','H2021_wan','chg_pct_20_21'] if c in det.columns]
    det[cols].to_csv(REPO + '/outputs/four_layer_intersection.csv', index=False, encoding='utf-8-sig')
    print('A∩B 明细 saved:', len(det))
    print(det[cols].head(10).to_string(index=False))
    prov = det.groupby('province').size().sort_values(ascending=False)
    res['A∩B_prov'] = prov.to_dict()
io.open(REPO + '/outputs/four_layer_intersection_summary.json','w',encoding='utf-8').write(json.dumps(res,ensure_ascii=False,indent=1))
print('summary saved')
