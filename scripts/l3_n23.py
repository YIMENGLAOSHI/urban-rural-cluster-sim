# -*- coding: utf-8 -*-
import sys, json, hashlib, io, os
sys.stdout.reconfigure(encoding='utf-8')
REPO = r'D:/_urbansim_work/urban_rural_cluster_sim'
FW = REPO + '/FRAMEWORK_数据即信号_v1.md'
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()

out = {'n':23,'strict_G0':12,'strict_G0_pct':52.2,'new':[
 '合肥:官网1998-2024全序列+日期戳,约11月',
 '福州:2003-2025全序列+官方数据查看步骤说明(EXCEL教程,2022-03-21)——第二个教程样板市']}
io.open(REPO+'/outputs/l3_scan_n23.json','w',encoding='utf-8').write(json.dumps(out,ensure_ascii=False,indent=1))

s = io.open(FW, encoding='utf-8').read()
add = """
### 12.5f L3 扩样至 n=23：教程样板翻倍
- **合肥**：官网 1998–2024 全序列 + 逐篇日期戳（2024 卷 2025-02-05 上网，约 11 月）——27 年跨度，严格 G0。
- **福州**：2003–2025 全序列 + 官方《数据查看步骤说明》（2022-03-21，EXCEL/HTML 逐表下载教程）——**第二个教程样板市**，与南通构成"教程模板"可复制对。
- **n=23 终值**：严格 G0 12/23≈52%，公开可得≈72%。"教程样板"由孤例变为可推广模式（南通+福州），L3 政策建议第一条行动由此获得两个可引用实施范本。
"""
if '12.5f' not in s:
    s = s.rstrip() + '\n' + add
io.open(FW,'w',encoding='utf-8').write(s)

CLP = REPO + '/claims.fcf.json'
cl = json.load(io.open(CLP, encoding='utf-8'))
for c in cl:
    if c.get('claim_id') == 'URBAN.l3-city-yearbook-online-tiering':
        evs = c.get('evidence') or []
        ne = {'name':'outputs/l3_scan_n23.json','sha256':sha(REPO+'/outputs/l3_scan_n23.json')}
        if ne not in evs: c['evidence'] = evs + [ne]
        c['statement'] = c.get('statement','') + ' [扩样 n=21→23: 合肥G0(27年), 福州G0+教程样板(第二个); 严格G0 12/23≈52%]'
io.open(CLP,'w',encoding='utf-8').write(json.dumps(cl,ensure_ascii=False,indent=1))

import jsonschema
sch = json.load(io.open(os.path.join(REPO,'..','schemas','falsifiable-claim-v1.json'), encoding='utf-8'))
bad = 0
for x in cl:
    try: jsonschema.validate(x, sch)
    except Exception as e: bad += 1; print('INVALID', x.get('claim_id'), str(e)[:60])
print('claims', len(cl), 'invalid', bad)
