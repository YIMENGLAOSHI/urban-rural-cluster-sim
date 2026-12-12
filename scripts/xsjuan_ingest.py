# -*- coding: utf-8 -*-
"""县市卷2022 户籍人口 -> 补H2020代理 + H2021面板 + G重算"""
import sys, os, json, re
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd
import warnings
warnings.filterwarnings('ignore')

REPO = r'D:\_urbansim_work\urban_rural_cluster_sim'
rows = json.load(open(r'D:\_urbansim_work\_reggen\xs2022_hukou.json', encoding='utf-8'))
df = pd.DataFrame(rows)
print('原始', len(df))
# 去重
df = df.drop_duplicates(['county', 'H_wan', 'src_file'])
# 省份上下文: src_file 第一个省名
def prov_of(fn):
    m = re.match(r'([\u4e00-\u9fa5]{2,10}?(?:省|自治区|市))', fn)
    return m.group(1) if m else None
df['prov_hint'] = df.src_file.map(prov_of)
print('省份提示缺失行', int(df.prov_hint.isna().sum()))

cen = pd.read_csv(r'D:\_urbansim_work\census\census_county_2010-2020_v1.csv', encoding='utf-8-sig',
                  usecols=['county', 'county_code', 'city', 'province', 'popu_2020']).drop_duplicates('county_code')
cen['P7'] = (cen.popu_2020 / 10000).round(2)

def normp(x):
    if not isinstance(x, str): return ''
    return x.replace('省', '').replace('自治区', '').replace('壮族', '').replace('回族', '').replace('维吾尔', '')
cen['pn'] = cen.province.map(normp)

# 匹配: 全国唯一名 或 (省,名)
matched = []
for r in df.itertuples():
    cands = cen[cen.county == r.county]
    if len(cands) == 0:
        continue
    if len(cands) > 1 and r.prov_hint:
        cands = cands[cens_pn_check := cands.pn == normp(r.prov_hint)]
    if len(cands) != 1:
        continue
    c = cands.iloc[0]
    matched.append({'county': c.county, 'province': c.province, 'city': c.city, 'code': str(c.county_code).zfill(6),
                    'H_wan': r.H_wan, 'P7': c.P7, 'src': r.src_file})
m = pd.DataFrame(matched).drop_duplicates('county')
print('匹配成功', len(m))
m['dev'] = ((m.H_wan - m.P7).abs() / m.P7 * 100).round(2)
print('H vs 七普常住 偏差分布: 中位', m.dev.median(), '| >50%', int((m.dev > 50).sum()))

H = pd.read_csv(os.path.join(REPO, 'panel/H_panel_raw_2010_2020.csv'), encoding='utf-8-sig')
h20 = H[H['年份'] == 2020].dropna(subset=['户籍人口数_万人'])
have20 = set(h20['地区'])
g = pd.read_csv(os.path.join(REPO, 'outputs/G_county_2020_v3_syH.csv'), encoding='utf-8-sig')
okset = set(g[g.flag.astype(str).str.startswith('ok')].county_name)
mig = pd.read_csv(os.path.join(REPO, 'panel/census_migration_2020_2010.csv'), encoding='utf-8-sig')
inf = pd.read_csv(os.path.join(REPO, 'panel/inflow_2020_clean.csv'), encoding='utf-8-sig')
PROVS = {'北京市','天津市','上海市','重庆市','河北省','山西省','内蒙古自治区','辽宁省','吉林省','黑龙江省','江苏省','浙江省','安徽省','福建省','江西省','山东省','河南省','湖北省','湖南省','广东省','广西壮族自治区','海南省','四川省','贵州省','云南省','西藏自治区','陕西省','甘肃省','青海省','宁夏回族自治区','新疆维吾尔自治区'}
prov_cur = None; rows2 = []
for r in inf.itertuples():
    if r.name in PROVS: prov_cur = r.name
    rows2.append({'name': r.name, 'prov': prov_cur, 'I': r.inprov + r.outprov})
inf2 = pd.DataFrame(rows2)
def normp2(p): return normp(p) if isinstance(p, str) else ''
inf2['pn'] = inf2.prov.map(normp2)
kc = inf2.groupby(['pn', 'name']).size()
dupkeys = set(kc[kc > 1].index)
imap = {(r.pn, r.name): float(r.I) for r in inf2.itertuples() if (r.pn, r.name) not in dupkeys}
migmap = {}
for r in mig.itertuples():
    migmap.setdefault(r.name, (r.inprov, r.outprov, r.popu_2020))

filled, typed_fixed = [], []
t = pd.read_csv(os.path.join(REPO, 'panel/typology_514_assign.csv'), encoding='utf-8-sig')
def normc(x): return str(x).strip().replace('市', '').replace('区', '').replace('县', '').replace('旗', '')
t['norm'] = t.county.map(normc)
g_ok_norm = set(g[g.flag.astype(str).str.startswith('ok')].county_name.map(normc))
typed_missing = set(t[~t.norm.isin(g_ok_norm)].county.map(lambda x: str(x).split('+')[0].split('（')[0]))

for r in m.itertuples():
    if r.county in okset:
        continue
    if r.county in have20:
        # 已有H2020: 只记入H2021
        continue
    P = float(r.P7)
    I = None
    k = (normp2(r.province), r.county)
    if k in imap:
        I = imap[k] / 10000
    if I is None and r.county in migmap:
        pin, pout, pop = migmap[r.county]
        if pop and abs(float(pop) - P * 10000) < P * 10000 * 0.01 + 500:
            I = (pin + pout) / 10000
    if I is None or I > P:
        continue
    Gv = I - (P - float(r.H_wan))
    filled.append({'county_name': r.county, 'province': r.province, 'city': r.city,
                   'P2020_wan': round(P, 2), 'H2020': float(r.H_wan), 'NP_wan': round(P - float(r.H_wan), 2),
                   'I2020_wan': round(I, 2), 'G2020_wan': round(Gv, 2),
                   'flag': 'ok_manual(县市卷2022 H2021年代理)', '_old': r.county})
    if r.county in typed_missing:
        typed_fixed.append(r.county)

f = pd.DataFrame(filled)
print('可补G县', len(f), '| 分型命中', typed_fixed)
if len(f):
    # 替换非ok旧行
    for nr in f.itertuples():
        old = g[(g.county_name == nr._old if hasattr(nr, '_old') else nr.county_name) & (~g.flag.astype(str).str.startswith('ok'))]
        if len(old): g = g.drop(old.index)
    for c in g.columns:
        if c not in f.columns: f[c] = None
    f = f[[c for c in g.columns if c in f.columns] + [c for c in g.columns if c not in f.columns]]
    f = f[g.columns]
    g2 = pd.concat([g, f], ignore_index=True)
    # H≈P 复核
    okf = g2.flag.astype(str).str.startswith('ok')
    sus = okf & ((g2.H2020 - g2.P2020_wan).abs() / g2.P2020_wan < 0.01) & (g2.I2020_wan > g2.P2020_wan * 0.3)
    g2.loc[sus, 'flag'] = 'H_eq_P_suspect(疑似常住复制)'
    g2.to_csv(os.path.join(REPO, 'outputs/G_county_2020_v3_syH.csv'), index=False, encoding='utf-8-sig')
    okn = g2[g2.flag.astype(str).str.startswith('ok')]
    print('G面板', len(g2), '| 干净样本', len(okn))
    # H2021 面板独立存档
    m.to_csv(os.path.join(REPO, 'panel/H_panel_2021_xjuan.csv'), index=False, encoding='utf-8-sig')
    print('H2021县市卷面板', len(m), '县')
    json.dump({'batch': 'xjuan2022', 'records': len(df), 'matched': len(m), 'G_added': len(f),
               'typed_fixed': typed_fixed},
              open(os.path.join(REPO, 'outputs/xjuan2022_meta.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
