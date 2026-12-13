import sys,pandas as pd,numpy as np,json,glob
sys.stdout.reconfigure(encoding='utf-8')
base=r'D:\_urbansim_work\urban_rural_cluster_sim'
P=glob.glob(r'C:\Users\一梦\Desktop\0337*\中国县域*\中国县域*.xlsx')[0]
d=pd.read_excel(P,sheet_name='原始数据')
d.columns=[str(c).strip() for c in d.columns]
d['code']=d['行政区划代码'].astype(str).str.strip()
inc='地方财政一般预算收入_万元'; exp='地方财政一般预算支出_万元'
d['ss']=pd.to_numeric(d[inc],errors='coerce')/pd.to_numeric(d[exp],errors='coerce')
ss=d.pivot_table(index='code',columns='年份',values='ss',aggfunc='first')
def col(y): return ss[y] if y in ss.columns else pd.Series(dtype=float)
ss20=col(2020); ss10=col(2010); ss13=col(2013)
ss13b=ss20 if ss13.empty else ss13

# census county: decline + work + aging + name + city + code
cen=pd.read_csv(r'D:\_urbansim_work\census\census_county_2010-2020_v1.csv',encoding='utf-8-sig')
cen['code']=cen['county_code'].astype(str).str.strip()
cen['decline']=(cen['popu_2020']-cen['popu_2010'])/cen['popu_2010']*100
base_cols=cen[['code','county','city','province','decline','work_pct_2020' if 'work_pct_2020' in cen else 'age_15_59_2020','age_65_2020']].copy()
workcol='work_pct_2020' if 'work_pct_2020' in cen else 'age_15_59_2020'
b=base_cols.rename(columns={workcol:'work_pct',})

# merge fiscal ss20/ss10 by code
b['ss20']=b['code'].map(ss20); b['ss10']=b['code'].map(ss10)
b['ss_drop_pp']=(b['ss10']-b['ss20'])*100

# merge G + dG
g=pd.read_csv(base+r'\outputs\G_county_2020_v8_recovered.csv',encoding='utf-8-sig')
g['code']=g['county_code'].astype(str).str.strip()
gok=g[g['flag'].astype(str).str.startswith('ok')][['code','G2020_wan']].rename(columns={'G2020_wan':'G2020'})
b=b.merge(gok,on='code',how='left')
try:
    dl=pd.read_csv(base+r'\outputs\G_county_2010_2020_delta.csv',encoding='utf-8-sig')
    dl['nm']=dl['county_name'].astype(str).str.strip()
    dl2=dl[['nm','dG']].drop_duplicates('nm')
    b['nm']=b['county'].astype(str).str.strip()
    b=b.merge(dl2,on='nm',how='left').drop(columns='nm')
except Exception as e: print('delta merge skip',str(e)[:40])

# vacuum flag by city
nd=pd.read_csv(base+r'\outputs\need_H_missing_list.csv',encoding='utf-8-sig')
vac=set(str(x).strip().replace('市','') for x in nd['city'].dropna())
b['data_vacuum']=b['city'].astype(str).str.replace('市','').str.strip().isin(vac)

b=b[b['ss20'].notna()&b['decline'].notna()].copy()
# fiscal plausibility guard: self-sufficiency must be in [0.02,0.95]; else drop fiscal signal (keep decline/aging/dG)
b.loc[(b['ss20']<0.02)|(b['ss20']>0.95),['ss20','ss10','ss_drop_pp']]=np.nan
b.loc[b['ss_drop_pp'].abs()>60,'ss_drop_pp']=np.nan

def zs(x):
    x=pd.to_numeric(x,errors='coerce'); m=x.mean(); s=x.std(ddof=0)
    return (x-m)/s if s and s>0 else x*0
# composite: high when decline negative big, ss low, ss_drop high, aging high, dG high
b['z_decline']=-zs(b['decline'])
b['z_lowss']=-zs(b['ss20'])
b['z_ssdrop']=zs(b['ss_drop_pp'])
b['z_aging']=zs(b['age_65_2020'])
b['z_dG']=zs(b['dG'])
b['z_dG']=zs(b['dG']) if 'dG' in b else pd.Series(np.nan,index=b.index)
parts=['z_decline','z_lowss','z_ssdrop','z_aging','z_dG']
b['composite_risk']=b[parts].mean(axis=1,skipna=True)
b=b.sort_values('composite_risk',ascending=False)
out=b[['code','county','city','province','decline','work_pct','age_65_2020','ss10','ss20','ss_drop_pp','G2020','dG','data_vacuum','composite_risk']]
out.to_csv(base+r'\outputs\composite_risk_index.csv',index=False,encoding='utf-8-sig')
print('ranked counties:',len(out))
print('数据真空∩Top150:', int(out.head(150)['data_vacuum'].sum()),'/',150)
print('数据真空∩Top300:', int(out.head(300)['data_vacuum'].sum()),'/',300)
print('\nTop12 最该盯县:')
print(out.head(12)[['county','province','decline','ss20','ss_drop_pp','age_65_2020','composite_risk','data_vacuum']].to_string(index=False))
# how much higher is vacuum-group composite vs others
print('\n复合风险 均值: 真空城市 %.3f | 其余 %.3f'%(out[out.data_vacuum].composite_risk.mean(),out[~out.data_vacuum].composite_risk.mean()))
