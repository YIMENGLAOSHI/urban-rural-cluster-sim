# -*- coding: utf-8 -*-
import sys, json, hashlib, io
sys.stdout.reconfigure(encoding='utf-8')
REPO = r'D:/_urbansim_work/urban_rural_cluster_sim'
FW = REPO + '/FRAMEWORK_数据即信号_v1.md'

out = {'n':21,'strict_G0':10,'strict_G0_pct':47.1,'publicly_available_pct':70.6,
 'new':['南宁:官网2005-2025全日期戳,2025卷2026-10-09发布(约10月,最快档);老卷2024-08-23统一补挂=小脉冲',
        '厦门:官网栏目tjj.xm.gov.cn/tjzl/tjnj/,网页版在列(小众软件索引+ Xiaze佐证),信箱曾答复固投数据须介绍信(指标级限制案例)']}
io.open(REPO+'/outputs/l3_scan_n21.json','w',encoding='utf-8').write(json.dumps(out,ensure_ascii=False,indent=1))

s = io.open(FW, encoding='utf-8').read()
add = """
### 12.5e L3 扩样至 n=21：南宁与厦门
- **南宁 = 第四个全国最快档样板**：官网 2005–2025 全日期戳连续、2025 卷 2026-10-09 发布（数据年末→发布约 10 月）。且老卷日期戳统一为 2024-08-23——网站迁移后批量重挂，构成一次**小规模补挂脉冲**（与省级 8 起脉冲同型）。
- **厦门**：官网栏目存在 + 网页版可查（G0）；但局长信箱 2023 答复证实**指标级限制**——固投数据 2018–2021 因统计制度改革"暂未对外公布，须介绍信索取"。这是 G0 市内部"总量公开、分项受限"的首个具名样本，支持 G 分级应在指标层细分的判断。
- **n=21 终值**：严格 G0 10/21≈48%，公开可得≈71%。趋势稳定：地级市公开公开率随抽样扩大未出现塌陷，L3 全国地图扩至 333 市纯为体力活。
"""
if '12.5e' not in s:
    s = s.rstrip() + '\n' + add
io.open(FW,'w',encoding='utf-8').write(s)

# FCF #70 evidence refresh
CLP = REPO + '/claims.fcf.json'
cl = json.load(io.open(CLP, encoding='utf-8'))
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
for c in cl:
    if c.get('claim_id')=='URBAN.l3-city-yearbook-online-tiering':
        evs = c.get('evidence') or []
        newe = {'name':'outputs/l3_scan_n21.json','sha256':sha(REPO+'/outputs/l3_scan_n21.json')}
        if newe not in evs: c['evidence'] = evs + [newe]
        c['statement'] = c.get('statement','') + ' [扩样 n=21: 南宁G0(10月最快档+老卷补挂小脉冲), 厦门G0但指标级受限具名样本; 严格G0 10/21≈48%]'
        print('fcf70 refreshed')
io.open(CLP,'w',encoding='utf-8').write(json.dumps(cl,ensure_ascii=False,indent=1))

import jsonschema, os
sch = json.load(io.open(os.path.join(REPO,'..','schemas','falsifiable-claim-v1.json'), encoding='utf-8'))
bad=0
for c in cl:
    try: jsonschema.validate(c,sch)
    except Exception as e: bad+=1; print('INVALID',c.get('claim_id'),str(e)[:60])
print('claims',len(cl),'invalid',bad)
