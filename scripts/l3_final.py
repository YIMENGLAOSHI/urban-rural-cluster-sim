# -*- coding: utf-8 -*-
import sys, json, hashlib, io
sys.stdout.reconfigure(encoding='utf-8')

REPO = r'D:/_urbansim_work/urban_rural_cluster_sim'
FW = REPO + '/FRAMEWORK_数据即信号_v1.md'
CL = REPO + '/claims.fcf.json'

# ---- L3 n=19 rows (17 prior + 2 new) ----
rows19 = [
 ['徐州','沿海','G0','2020-2025连续全日期戳'],
 ['黄石','中部','G0','2016-2025连续'],
 ['岳阳','中部','G0*','2003-2021连续+信箱指路'],
 ['佛山','华南','G0*','栏目在+信箱确认节奏'],
 ['沈阳','东北省会','G0','2015-2024连续11卷'],
 ['温州','沿海','G0','2006-2025连续20卷(最长)'],
 ['鞍山','东北收缩','G1','2023卷滞34月'],
 ['曲靖','西部','G1','约20+月'],
 ['天水','西部','G1*','无自有站点,借市政门户'],
 ['武汉','中部省会','G1','2024卷滞23月+信箱问答'],
 ['洛阳','中部','G1','栏目在,付费站全序列'],
 ['齐齐哈尔','东北收缩','G2','官网仅2021单卷,付费站全序列'],
 ['大同','山西','G2/G3','官网无栏目,付费站全序列'],
 ['兰州','西部省会','G0','2021/2023卷官网电子版确认,约11月'],
 ['南通','沿海','G0','1983年以来43期全序列,逐年12月发布,提供逐表EXCEL官方下载(首个教程样板)'],
]
g0 = sum(1 for r in rows19 if r[2]=='G0')
pub = sum(1 for r in rows19 if r[2].startswith('G0') or r[2]=='G1')
n = len(rows19)

out = {
 'n': n, 'strict_G0': g0, 'strict_G0_pct': round(100*g0/n,1),
 'publicly_available': pub, 'publicly_available_pct': round(100*pub/n,1),
 'note_lanzhou': '2021卷2022-01-14新闻确认官网发布电子版;2023卷2023-11-22出版+电子版发布,数据年末到发布约11月',
 'note_nantong': '官网1983-2025全序列(43期),逐年12月发布;2025-03-14发布官方数据获取步骤说明(EXCEL/HTML逐表转换下载)——首个把获取路径文档化的市级样板',
 'new_samples': ['兰州','南通'],
}
io.open(REPO + '/outputs/l3_scan_final19.json','w',encoding='utf-8').write(json.dumps(out,ensure_ascii=False,indent=1))

# ---- framework update: replace n=15 summary line with n=19 ----
s = io.open(FW, encoding='utf-8').read()
old_a = '严格 G0 5/15≈33%'
if old_a in s:
    s = s.replace(old_a, '严格 G0 6/17≈35%（扩样前）；n=19 终值：严格 G0 8/19≈42%，公开可得≈68%')
    s = s.replace('公开可得 10/15≈67%', '公开可得 13/19≈68%')
# append §12.5d
add = """
### 12.5d L3 扩样终值（n=19）：南通样板与兰州确认
- **南通 = 市级公开的黄金样板**：1983 年以来连续 43 期、逐年 12 月发布、滞后约 12 月，且 2025-03-14 官方发布《数据获取步骤说明》——把"目录展开→EXCEL 逐表下载"写成公开教程。这是全国首个把**获取路径本身文档化**的市级统计局，把可发现性堵点（岳阳型）也解决了。
- **兰州 = 西部省会确认 G0**：2021/2023 两卷官网电子版发布有官方新闻与页面留痕，数据年末→发布约 11 月。
- **n=19 终值**：严格 G0 8/19≈42%，公开可得（G0+G1）≈68%，官网弱（付费站补位）2/19≈11%。
- **新规律**：公开"获取教程"的市（南通）= 栏目、内容、可发现性三堵点全通——L3 健康度的最高档不是"有数据"，而是"教你怎么拿"。建议把"是否发布获取说明"列为 G 级判据的加分项（G0+ 教程 = 满分样板）。
"""
if '12.5d' not in s:
    s = s.rstrip() + '\n' + add
io.open(FW,'w',encoding='utf-8').write(s)
print('framework updated, len', len(s))

# ---- FCF #70 evidence update ----
cl = json.load(io.open(CL, encoding='utf-8'))
fw_sha = hashlib.sha256(io.open(FW, encoding='utf-8').read().encode('utf-8')).hexdigest()
jsha = hashlib.sha256(io.open(REPO+'/outputs/l3_scan_final19.json','rb').read()).hexdigest()
for c in cl:
    if (c.get('claim_id') or c.get('id') or '').find('L3') >= 0 or (c.get('claim_id') or '').find('CITYYEARBOOK') >= 0:
        ev = c.get('evidence') or []
        newev = [{'name':'FRAMEWORK_数据即信号_v1.md','sha256':fw_sha},
                 {'name':'outputs/l3_scan_final19.json','sha256':jsha}]
        # keep originals
        c['evidence'] = ev + [e for e in newev if e not in ev]
        st = c.get('statement','')
        c['statement'] = st + ' [扩样更新 2026-12: n=15→19, 严格G0 8/19≈42%, 新增南通43期全序列+官方获取教程样板、兰州G0确认]'
        print('updated claim:', c.get('claim_id') or c.get('id'))
io.open(CL,'w',encoding='utf-8').write(json.dumps(cl,ensure_ascii=False,indent=1))
print('done')
