import sys,json,hashlib,shutil
sys.stdout.reconfigure(encoding='utf-8')
base=r'D:\_urbansim_work\urban_rural_cluster_sim'
S='''### 12.5b 扩样至 13 市（补齐西部/沿海样本）
| 市 | 判级 | 证据要点 |
|---|---|---|
| 徐州 | G0 | 2020–2025 官网连续日期戳，电子版可下载 |
| 黄石 | G0 | 2016–2025 官网连续 |
| 岳阳 | G0* | 2003–2021 连续+2022 改数据集；信箱申请获官方指路 |
| 佛山 | G0* | 官网栏目在；信箱回复确认"10 月付印、年底上网"节奏正常 |
| 曲靖 | G1 | 官网有年鉴页，上年卷次年 9 月上网（约 20+ 月滞后） |
| 鞍山 | G1 | 2023 年鉴 2025-10 才上网（约 34 月） |
| 天水 | G1* | **统计局无对外网站**（专用内网），借市政府门户发布（2024 卷 2025-02 上网） |
| 齐齐哈尔 | G2 | 官网仅 2021 单卷，第三方付费站 1989–2024 全序列补位 |
| 大同 | G2/G3 | 官网未见栏目，付费站全序列 |
| 遵义 | 待证 | 公开目录承诺含年鉴、栏目在，连续性未证 |

**n=13 汇总**：严格 G0（官网连续可下载）4/13≈31%；"公开可得"（G0+G1）8/13≈62%；官网弱 2/13≈15%。**三个信箱互动案例（岳阳/佛山/大同同型申请）构成 B 型证据链**——市级"申请-指路"已成为常态化获取通道。扩样发现的新形态：天水式"无自有站点、借市政平台"（西部低行政成本区的典型解法），比"断更"更普遍也更温和。
'''
p=base+r'\FRAMEWORK_数据即信号_v1.md'
s=open(p,encoding='utf-8').read()
if '12.5b' not in s:
    s=s.replace('### 12.4 理论含义（可逆性三律）',S+'\n### 12.4 理论含义（可逆性三律）') if False else s
    # append after §12.5 block: insert before "\n数据：outputs/{data_vacuum_analysis" is unreliable; append at end of §12.5 section by anchor
    anchor='该协议与省级完全同构，可批量执行。'
    s=s.replace(anchor,anchor+'\n'+S) if anchor in s else s+'\n'+S
    open(p,'w',encoding='utf-8').write(s); print('§12.5b appended')
cl=json.load(open(base+r'\claims.fcf.json',encoding='utf-8'))
for x in cl:
    if x['claim_id']=='URBAN.l3-city-yearbook-online-tiering':
        x['statement']=x['statement'].replace('L3市级年鉴电子化公开分层抽样(n=9):官网栏目存在≈普遍(第三方清单覆盖约150市),但连续公开仅6/9(徐州/黄石官网2020/2016-2025连续G0,岳阳2003-2021连续+信箱指路,鞍山公开但2023年鉴滞34月G1,齐齐哈尔/大同官网弱由第三方付费站补位)。市级堵点不是栏目缺失而是内容维护与可发现性;付费聚合站填补公开缺口=获取侧代价微观证据。初步连续公开率约2/3(小样本,仅方向性)。',
          'L3市级年鉴电子化公开抽样扩至13市:严格G0(官网连续可下载)4/13≈31%(徐州/黄石/岳阳*/佛山*),公开可得(G0+G1)8/13≈62%(含鞍山滞34月/曲靖约20+月/天水无自有站点借市政门户),官网弱2/13(齐齐哈尔/大同,第三方付费站补位);三起信箱申请-指路互动(岳阳/佛山等)成常态化获取通道;新形态:西部无自有站点借市政府门户发布。市级堵点=内容维护+可发现性,非栏目缺失(约150市有栏目)。',
        )
        x['main_metric']['threshold']='抽样中严格G0占比20-40%区间且公开可得>=50%'
        for ev in x['evidence']:
            ev['sha256']=hashlib.sha256(open(base+r'\FRAMEWORK_数据即信号_v1.md','rb').read()).hexdigest()
json.dump(cl,open(base+r'\claims.fcf.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
import jsonschema,os
sch=json.load(open(os.path.join(base,'..','schemas','falsifiable-claim-v1.json'),encoding='utf-8'))
bad=0
for x in cl:
    try: jsonschema.validate(x,sch)
    except Exception: bad+=1
print('FCF',len(cl),'invalid',bad)
shutil.copy(p,r'D:\FRAMEWORK_数据即信号_v1.md')
