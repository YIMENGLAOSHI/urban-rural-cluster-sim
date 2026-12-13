import sys,pandas as pd,json
sys.stdout.reconfigure(encoding='utf-8')
base=r'D:\_urbansim_work\urban_rural_cluster_sim'
nd=pd.read_csv(base+r'\outputs\need_H_missing_list.csv',encoding='utf-8-sig')
mc=set(str(x).strip().replace('市','').replace('地区','') for x in nd['city'].dropna())
# 14 documented resource-depleted shrink cities (from 发改委/媒体) + 东北收缩市
shrink14=['鹤岗','双鸭山','七台河','伊春','白山','辽源','阜新','抚顺','吕梁','白银','铜川','淮北','萍乡','个旧']
print('== 数据真空城市 ∩ 14座资源枯竭收缩城市 ==')
hit=[c for c in shrink14 if any(c in x for x in mc)]
print('命中:',hit,' (共%d/14)'%len(hit))
# 黑龙江 share
hlj=nd[nd.province.astype(str).str.contains('黑龙江')]
print('\n黑龙江缺H数:',len(hlj),'覆盖地级市:',sorted(set(hlj.city.astype(str).str.replace("市",""))))
# cross with census decline of those cities' counties
cen=pd.read_csv(r'D:\_urbansim_work\census\census_county_2010-2020_v1.csv',encoding='utf-8-sig')
cen['cityn']=cen['city'].astype(str).str.replace('市','').str.strip()
cen['chg']=(cen['popu_2020']-cen['popu_2010'])/cen['popu_2010']*100
mset={x.replace('市','').replace('地区','').strip() for x in mc}
cen['is_vac']=cen['cityn'].isin(mset)
g=cen.groupby('is_vac')['chg'].agg(['count','median',lambda s:(s<-15).mean()])
g.columns=['n','median_chg_pct','share_decline_gt15pct']
print('\n== 数据真空城市辖县 vs 其余：常住变化 ==')
print(g.to_string())
# save analysis json
res={'vacuum_cities_n_distinct_cities':len(mset),
 'overlap_14_resource_cities':hit,
 'heilongjiang_missing':len(hlj),
 'counties_in_vacuum_cities':int(g.loc[True,'n']),
 'vacuum_median_decline_pct':round(float(g.loc[True,'median_chg_pct']),2),
 'nonvacuum_median_decline_pct':round(float(g.loc[False,'median_chg_pct']),2),
 'vacuum_share_decline_gt15pct':round(float(g.loc[True,'share_decline_gt15pct'])*100,1),
 'nonvacuum_share_decline_gt15pct':round(float(g.loc[False,'share_decline_gt15pct'])*100,1)}
json.dump(res,open(base+r'\outputs\data_vacuum_analysis.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('\nsaved outputs/data_vacuum_analysis.json')
