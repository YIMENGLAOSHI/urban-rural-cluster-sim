import sys,json,hashlib,shutil
sys.stdout.reconfigure(encoding='utf-8')
base=r'D:\_urbansim_work\urban_rural_cluster_sim'
S='''### 12.5c 扩样至 15 市（补省会样本）
| 市 | 判级 | 要点 |
|---|---|---|
| 沈阳 | **G0** | 官网 2015–2024 连续 11 卷全日期戳，明标"数据年份"，滞后约 11 月 |
| 武汉 | G1 | 栏目在；2024 卷 2025-11 上网（约 23 月）；2021/2024 两起信箱问答承诺节奏 |

**n=15 汇总**：严格 G0 **5/15≈33%**（徐/黄/岳*/佛*/沈）；公开可得（G0+G1）**10/15≈67%**；官网弱 2/15。信箱互动案例增至 5 起（岳阳/佛山/武汉×2/大同同型）——"申请-指路"在东北/华中/华南均出现，是跨区域常态而非个案。省会市（沈阳 G0、武汉 G1）与普通地级市无系统性差异；滞后谱系 11–34 月连续分布，"慢而不断"在市级同样成立，与省级 L1 图景同构。
'''
p=base+r'\FRAMEWORK_数据即信号_v1.md'
s=open(p,encoding='utf-8').read()
if '12.5c' not in s:
    anchor='比"断更"更普遍也更温和。'
    s=s.replace(anchor,anchor+'\n'+S) if anchor in s else s+'\n'+S
    open(p,'w',encoding='utf-8').write(s); print('§12.5c appended')
cl=json.load(open(base+r'\claims.fcf.json',encoding='utf-8'))
for x in cl:
    if x['claim_id']=='URBAN.l3-city-yearbook-online-tiering':
        x['statement']=x['statement'].replace('抽样扩至13市:严格G0(官网连续可下载)4/13≈31%','抽样扩至15市(补沈阳G0/武汉G1):严格G0 5/15≈33%')
        x['statement']=x['statement'].replace('公开可得(G0+G1)8/13≈62%','公开可得(G0+G1)10/15≈67%;信箱互动案例5起(岳阳/佛山/武汉×2等)跨区域常态;滞后谱系11-34月连续分布"慢而不断"与省级同构')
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
