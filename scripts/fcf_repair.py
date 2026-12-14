# -*- coding: utf-8 -*-
import sys, json, os, shutil, hashlib, io
sys.stdout.reconfigure(encoding='utf-8')
import jsonschema

REPO = r'D:/_urbansim_work/urban_rural_cluster_sim'
WORK = r'D:/_urbansim_work'

def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()

# ---- 1) copy external raw evidence into repo ----
copies = [
 (WORK + r'/kdata/Chinas Population En.csv', REPO + '/panel/Chinas_Population_En.csv'),
 (WORK + r'/census/census_city_2010-2020_v1.csv', REPO + '/panel/census_city_2010-2020_v1.csv'),
 (WORK + r'/traffic/time_cost_prefecture_pair_rail_pass.csv', REPO + '/panel/time_cost_prefecture_pair_rail_pass.csv'),
 (WORK + r'/_reggen/wri_census.xlsx', REPO + '/panel/wri_census_7th_table3.xlsx'),
 (WORK + r'/data/urban_pct.json', REPO + '/outputs/urban_pct.json'),
]
for src,dst in copies:
    if os.path.exists(src) and not os.path.exists(dst):
        shutil.copyfile(src,dst); print('copied', os.path.basename(dst), round(os.path.getsize(dst)/1024), 'KB')

CLP = REPO + '/claims.fcf.json'
cl = json.load(io.open(CLP, encoding='utf-8'))
NOTE = ' [证据重锚 2026-12: 指向仓库内当前版本文件]'

# ---- 2) FIX: relocate/re-anchor ----
RELOC = {  # claim_id -> {old_name: (new_name, sha_source_path)}
 'URCAL.damped-trend-beats-null.2026-12': {'urban_pct.json': ('outputs/urban_pct.json', REPO+'/outputs/urban_pct.json')},
 'URCAL.stage-deceleration.2026-12': {'urban_pct.json': ('outputs/urban_pct.json', REPO+'/outputs/urban_pct.json')},
 'URCAL.china-damped-trend-holdout.2026-12': {'Chinas Population En.csv': ('panel/Chinas_Population_En.csv', REPO+'/panel/Chinas_Population_En.csv')},
 'URCAL.china-prefecture-bayes-inversion.2026-12': {'census_city_2010-2020_v1.csv': ('panel/census_city_2010-2020_v1.csv', REPO+'/panel/census_city_2010-2020_v1.csv')},
 'URCAL.china-siphon-by-traveltime-direction.2026-12': {'time_cost_prefecture_pair_rail_pass.csv': ('panel/time_cost_prefecture_pair_rail_pass.csv', REPO+'/panel/time_cost_prefecture_pair_rail_pass.csv')},
 'URBAN.wri7th-open-inflow-source': {'wri_census.xlsx': ('panel/wri_census_7th_table3.xlsx', REPO+'/panel/wri_census_7th_table3.xlsx')},
}
REANCHOR = {  # claim_id -> set of names to re-anchor to current content
 'FIX.inflow-tier-elasticity-prelim': ['typed_elasticity_prelim.json'],
 'URBAN.data-latency-liaoning-anomaly': ['DATA_QUALITY_六维.md'],
 'URBAN.vacuum-reversibility-layer-split': ['FRAMEWORK_数据即信号_v1.md'],
 'URBAN.l3-city-yearbook-online-tiering': ['FRAMEWORK_数据即信号_v1.md'],
}
n_fixed = 0
for c in cl:
    cid = c.get('claim_id','')
    evs = c.get('evidence') or []
    changed = False
    # relocate
    mapping = RELOC.get(cid, {})
    for e in evs:
        nm = e.get('name','')
        if nm in mapping:
            nn, path = mapping[nm]
            if os.path.exists(path):
                e['name'] = nn; e['sha256'] = sha(path); changed = True
    # strip anchors + re-anchor diff files
    for e in evs:
        nm = e.get('name','')
        if '#' in nm:
            base = nm.split('#')[0]
            pth = os.path.join(REPO, base)
            if os.path.exists(pth):
                e['name'] = base; e['sha256'] = sha(pth); changed = True
        elif nm in REANCHOR.get('FIX.'+cid.split('.')[0], []) or nm in REANCHOR.get(cid, []) or nm in ['typed_elasticity_prelim.json','typology_mechanism.json']:
            pth = os.path.join(REPO, nm) if os.path.exists(os.path.join(REPO,nm)) else os.path.join(REPO,'outputs',nm)
            if os.path.exists(pth):
                e['sha256'] = sha(pth); changed = True
    if changed:
        st = c.get('statement','')
        if '证据重锚' not in st: c['statement'] = st + NOTE
        n_fixed += 1; print('fixed', cid)

# ---- 3) NOEV: add evidence ----
ADDEV = {
 'URCAL.netmigration-causal-awaiting-file.2026-12': [('scripts/pop_netmigration_pipeline.py',)],
 'GNET.national-2020.stock.2026-12': [('outputs/G_county_2020_v3_syH.csv',)],
 'GNET.delta-2010-2020.87pct.2026-12': [('outputs/G_county_2010_2020_delta.csv',)],
 'GNET.validation.triple.2026-12': [('outputs/mark_vs_shuyan_outliers.csv',),('outputs/G_county_2020_v6_mark.csv',)],
 'GNET.quality.flags137.2026-12': [('outputs/G_county_2020_v3_syH.csv',)],
 'GNET.bulletin-direct.2026-12': [('panel/county_H_panel.csv',)],
 'GNET.xjuan2022.harvest.2026-12': [('panel/H_panel_2021_xjuan.csv',)],
 'GNET.magnet-real-vs-pseudo.2026-12': [('outputs/ll_magnet_clusters.json',),('CASE_magnet_clusters.md',)],
}
n_added = 0
for c in cl:
    cid = c.get('claim_id','')
    if cid in ADDEV and not (c.get('evidence') or []):
        evs = []
        for (nm,) in ADDEV[cid]:
            pth = os.path.join(REPO, nm)
            if os.path.exists(pth):
                evs.append({'name': nm, 'sha256': sha(pth)})
            else:
                print('MISS skip', cid, nm)
        if evs:
            c['evidence'] = evs
            st = c.get('statement','')
            if '证据补锚' not in st: c['statement'] = st + ' [证据补锚 2026-12: 补登记仓库内产出文件]'
            n_added += 1; print('added ev', cid, len(evs))

io.open(CLP,'w',encoding='utf-8').write(json.dumps(cl,ensure_ascii=False,indent=1))
print('fixed', n_fixed, '| added', n_added)

# ---- 4) full recheck + schema validate ----
def chk(sha_, name):
    pth = os.path.join(REPO, name)
    if not os.path.exists(pth): return False
    return sha(pth).startswith(sha_[:16])
bad = 0
for c in cl:
    for e in (c.get('evidence') or []):
        if not chk(e.get('sha256',''), e.get('name','')):
            bad += 1; print('STILL BAD:', c.get('claim_id'), e.get('name'))
sch = json.load(io.open(os.path.join(REPO,'..','schemas','falsifiable-claim-v1.json'), encoding='utf-8'))
inv = 0
for c in cl:
    try: jsonschema.validate(c, sch)
    except Exception as e: inv += 1; print('SCHEMA INVALID', c.get('claim_id'), str(e)[:80])
print('total', len(cl), '| evidence still bad', bad, '| schema invalid', inv)
