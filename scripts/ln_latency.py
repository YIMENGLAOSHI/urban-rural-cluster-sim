import sys,json,csv
from datetime import date
sys.stdout.reconfigure(encoding='utf-8')
base=r'D:\_urbansim_work\urban_rural_cluster_sim'
# 辽宁省政府官网 ln.gov.cn 统计年鉴发布索引 日期戳（2026-12-14 检索）
# (年鉴标题年T, 数据年=T-1, 官网发布日期)
ed=[
 ('2025','2026-05-20'),('2024','2025-07-16'),('2023','2024-05-27'),('2022','2023-02-18'),
 ('2021','2022-02-28'),('2020','2021-02-08'),('2019','2020-03-19'),('2018','2019-02-27'),
 ('2017','2018-04-09'),('2016','2017-02-16'),('2015','2016-05-09'),
 ('2014','2014-12-29'),('2013','2014-12-29'),('2012','2014-12-29'),
]
rows=[]
for T,pd_ in ed:
    py,pm,pdy=map(int,pd_.split('-'))
    dataY=int(T)-1
    # lag in months from end of data year (Dec dataY) to publish
    lag= (py-dataY)*12 + pm - 12  # from end of data year (Dec) to publish
    rows.append({'年鉴标题年':T,'所含数据年':str(dataY),'官网发布日期':pd_,'数据年末→发布滞后_月':lag,
                 '异常':'批量补发(2012-2014同年)' if pd_=='2014-12-29' else ''})
# indicator-level anomaly (官方信箱 2026-03-19): 2024年鉴(数据年2023) 能源表7-5 实为2022数据,经普年推迟一年
anomaly={'indicator':'7-5 按行业分主要能源品种消费量','在年鉴':'2024(应含2023)','实为数据年':'2022',
 '指标级滞后_年':3,'来源':'辽宁省统计局局长信箱回复 2026-03-19',
 '官方解释':'经济普查年,能源数据推迟一年发布;2025年鉴将于近期发布'}
import statistics
recent=[r['数据年末→发布滞后_月'] for r in rows if int(r['年鉴标题年'])>=2015]
summary={'样本':len(rows),'2015后中位滞后_月':statistics.median(recent),
 '最小':min(recent),'最大':max(recent),
 '结论':f'辽宁年鉴按自身口径(数据年T-1)准时发布,近年中位滞后{statistics.median(recent):.0f}个月,无省级断更;'+
        '但指标级存在真实滞后:2024年鉴能源表沿用2022(经普推迟),该指标滞后达3年。'}
with open(base+r'\outputs\liaoning_yearbook_latency.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); [w.writerow(r) for r in rows]
json.dump({'editions':rows,'indicator_anomaly':anomaly,'summary':summary,
 'source':'https://www.ln.gov.cn/web/zfsj/tjnj/ ; 局长信箱 2026-03-19；检索于2026-12-14'},
 open(base+r'\outputs\liaoning_yearbook_latency.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(summary['结论'])
print('\n滞后(月) by 年鉴:',[ (r['年鉴标题年'],r['数据年末→发布滞后_月']) for r in rows[:8]])
print('\n指标级异常:',anomaly['indicator'],anomaly['在年鉴'],'→实为',anomaly['实为数据年'])
