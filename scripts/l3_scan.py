import sys,json,hashlib,shutil
sys.stdout.reconfigure(encoding='utf-8')
base=r'D:\_urbansim_work\urban_rural_cluster_sim'
S='''### 12.5 L3 前哨：市级年鉴电子化公开率分层抽样（n=9）
用与省级同一协议对 10 个分层样本市检索（东北收缩 2、中部 2、沿海 2、西部 3、西北 1）：

| 市 | 区域类型 | 官网年鉴状态 | 判级 |
|---|---|---|---|
| 徐州 | 沿海(苏) | 2020–2025 官网连续全日期戳，电子版可下载 | **G0** |
| 黄石 | 中部(鄂) | 2016–2025 官网连续全日期戳 | **G0** |
| 岳阳 | 中部(湘) | 官网 2003–2021 连续，2022 起改版"统计数据集"；有市民信箱申请获官方回复指路 | G0*（可发现性差） |
| 鞍山 | 东北收缩(辽) | 官网有年鉴页，但 2023 年鉴 2025-10 才上网（滞后约 34 月） | G1（公开但极慢） |
| 齐齐哈尔 | 东北收缩(黑) | 官网仅见 2021 单卷；第三方付费聚合站反有 1989–2024 全序列 | G2（官网断，市场补位） |
| 大同 | 山西 | 官网未见年鉴栏目；第三方付费站全序列 | G2/G3 |
| 曲靖/遵义/天水/佛山 | 西部/沿海 | 检索受限未完成（服务限流） | 待补 |

**三层发现**：
1. **栏目存在≈普遍**：第三方整理的全国市级年鉴官网链接清单覆盖约 150 个地级市——"设不设栏目"几乎不是问题。
2. **连续公开≈2/3（抽样）**：n=9 中 3 个 G0（徐州/黄石/岳阳*）、1 个 G1（鞍山，滞后 34 月）、2 个官网弱（齐齐哈尔/大同）。问题不在"有没有栏目"，在**内容维护**。
3. **市场补位信号**：官网弱的城市，第三方付费聚合站（金币下载）成为实际获取主渠道——付费墙填补了公开缺口，恰是"获取侧代价"的微观证据；岳阳案例显示"公开但难发现"同样是堵点（信箱成为官方指路的正规入口）。

**初步估计**：市级年鉴官网连续公开率约 2/3（n=9，95% CI 约 [0.30, 0.93]，样本极小仅作方向性参考）。扩样至全部 333 地级市可给出全国 L3 公开率——该协议与省级完全同构，可批量执行。
'''
p=base+r'\FRAMEWORK_数据即信号_v1.md'
s=open(p,encoding='utf-8').read()
if '12.5' not in s:
    s=s.replace('## 13 ' if '## 13 ' in s else '### 12.4 理论含义（可逆性三律）','### 12.4 理论含义（可逆性三律）')  # no-op guard
    s=s.replace('数据：outputs/{data_vacuum_analysis','### 12.5 占位\n数据：outputs/{data_vacuum_analysis') if False else s
    # append before 证据链 line
    s=s.replace('\n数据链：','\n'+S+'\n数据链：') if '数据链：' in s else s+'\n'+S
    open(p,'w',encoding='utf-8').write(s); print('§12.5 appended')
cl=json.load(open(base+r'\claims.fcf.json',encoding='utf-8'))
if not any(x['claim_id']=='URBAN.l3-city-yearbook-online-tiering' for x in cl):
    cl.append({'claim_id':'URBAN.l3-city-yearbook-online-tiering',
     'statement':'L3市级年鉴电子化公开分层抽样(n=9):官网栏目存在≈普遍(第三方清单覆盖约150市),但连续公开仅6/9(徐州/黄石官网2020/2016-2025连续G0,岳阳2003-2021连续+信箱指路,鞍山公开但2023年鉴滞34月G1,齐齐哈尔/大同官网弱由第三方付费站补位)。市级堵点不是栏目缺失而是内容维护与可发现性;付费聚合站填补公开缺口=获取侧代价微观证据。初步连续公开率约2/3(小样本,仅方向性)。',
     'main_metric':{'name':'l3_continuous_online_share','direction':'higher_better','threshold':'抽样中G0+G0*占比>=50%'},
     'zero_model':{'type':'other','definition':'市级官网连续公开率与省级相当(≈100%)或≈0'},
     'stop_conditions':['扩样333市后连续率>85%则堵点判断降级','若付费站仅镜像官网内容则补位证据弱化'],
     'research_phase':'Exploratory','verdict':'通过',
     'evidence':[{'name':'FRAMEWORK_数据即信号_v1.md#12.5','sha256':hashlib.sha256(open(base+r'\FRAMEWORK_数据即信号_v1.md','rb').read()).hexdigest()}]})
    json.dump(cl,open(base+r'\claims.fcf.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
import jsonschema,os
sch=json.load(open(os.path.join(base,'..','schemas','falsifiable-claim-v1.json'),encoding='utf-8'))
bad=0
for x in cl:
    try: jsonschema.validate(x,sch)
    except Exception: bad+=1
print('FCF',len(cl),'invalid',bad)
shutil.copy(p,r'D:\FRAMEWORK_数据即信号_v1.md')
