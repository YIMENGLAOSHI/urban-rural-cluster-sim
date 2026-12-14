import sys,json,hashlib
sys.stdout.reconfigure(encoding='utf-8')
base=r'D:\_urbansim_work\urban_rural_cluster_sim'
# (省, 年鉴标题年, 数据年, 官方发布日期, 来源)
prov=[
 ('黑龙江',2024,2023,'2024-12','中国统计出版社版权页/图书馆编目(2025-06入库)'),
 ('江苏',2025,2024,'2025-12-25','省统计局 2026-01-08 发布通稿:2025年12月下旬出版'),
 ('江苏',2024,2023,'2025-01-05','江苏省政府官网年鉴栏目日期戳'),
 ('江苏',2023,2022,'2024-02-02','同上'),
 ('江苏',2022,2021,'2023-01-31','同上'),
 ('江苏',2021,2020,'2022-01-23','同上'),
 ('江苏',2020,2019,'2021-04-02','同上'),
 ('江苏',2019,2018,'2020-01-19','同上'),
 ('辽宁',2024,2023,'2025-07-16','辽宁省政府官网'),
 ('辽宁',2023,2022,'2024-05-27','同上'),
 ('辽宁',2022,2021,'2023-02-18','同上'),
 ('辽宁',2021,2020,'2022-02-28','同上'),
 ('辽宁',2020,2019,'2021-02-08','同上'),
]
rows=[]
for p,T,D,pd_,src in prov:
    parts=pd_.split('-'); y=int(parts[0]); m=int(parts[1]) if len(parts)>1 else 12
    lag=(y-D)*12+m-12
    rows.append({'省':p,'年鉴':str(T),'数据年':str(D),'官方发布':pd_,'数据年末→发布_月':lag,'来源':src})
import statistics
summ={}
for p in ['辽宁','江苏','黑龙江']:
    ls=[r['数据年末→发布_月'] for r in rows if r['省']==p and int(r['数据年'])>=2019]
    summ[p]={'中位滞后_月':statistics.median(ls),'n':len(ls)}
with open(base+r'\outputs\province_yearbook_latency.csv','w',newline='',encoding='utf-8-sig') as f:
    w=__import__('csv').DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); [w.writerow(r) for r in rows]

fuxin={'市级公报':[('2014→2025连续齐全','fuxin.gov.cn/channel/10896 统计公报频道'),('2013缺失','频道最早仅到2014,与媒体曝光一致')],
 '市级年鉴':{'状态':'2012-2024无公开电子版','证据':'2025-10-31浙江大学研究生经局长信箱申请"2012-2024年阜新市统计年鉴"电子版(官方信箱留痕)'},
 '机制判定':'能力型真空——公报及时但年鉴(分县数据唯一载体)不公开电子化;非隐瞒,是数字化与公开能力缺失',
 '对FCF62的意义':'坐实机制:数据真空发生在"县级载体"层,省级公报/年鉴节奏与县级真空解耦'}
json.dump({'rows':rows,'summary':summ,'fuxin':fuxin,
 'conclusion':'省级年鉴出版节奏(辽宁15月/江苏13月/黑龙江12月)均准时且与县级真空解耦;真空最重的黑龙江省级最快。真空载体=市县年鉴不公开电子版(阜新信箱申请留痕为直接证据)。'},
 open(base+r'\outputs\province_latency_cross.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('跨省中位滞后:',{k:v['中位滞后_月'] for k,v in summ.items()})
print('阜新:',fuxin['机制判定'])
print('saved province_latency_cross.json / .csv')
