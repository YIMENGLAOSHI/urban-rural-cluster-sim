import sys,json,glob,pandas as pd,numpy as np
sys.stdout.reconfigure(encoding='utf-8')
base=r'D:\_urbansim_work\urban_rural_cluster_sim'
P=glob.glob(r'C:\Users\一梦\Desktop\0337*\中国县域*\中国县域*.xlsx')[0]
d=pd.read_excel(P,sheet_name='原始数据'); d.columns=[str(c).strip() for c in d.columns]
d['code']=d['行政区划代码'].astype(str).str.strip()
hcol=[c for c in d.columns if '户籍人口' in c][0]
d['hv']=pd.to_numeric(d[hcol],errors='coerce')
yr=d['年份'].astype(int)

g=d.dropna(subset=['hv']).groupby('code')
dh=pd.DataFrame({'years_present':g[ '年份'].nunique(),'last_year':g['年份'].max()})
dh=dh.reset_index()
# county count of any non-null econ field as extra density proxy (疏密)
econ=[c for c in d.columns if any(k in c for k in ['生产总值','财政收入','支出','从业人员','企业'])][:4]
d['econ_fill']=d[econ].notna().sum(axis=1)
dh['econ_cells']=d.groupby('code')['econ_fill'].sum().reindex(dh['code']).values
# conflict flag
mo=pd.read_csv(base+r'\outputs\mark_vs_shuyan_outliers.csv',encoding='utf-8-sig')
conf=set(mo['code'].astype(str).str.strip())
dh['conflict']=dh['code'].isin(conf).astype(int)

def zs(x): x=pd.to_numeric(x,errors='coerce'); return (x-x.mean())/x.std(ddof=0)
dh['health']=zs(dh['years_present'])+zs(dh['last_year'])-0.5*zs(dh['conflict'])+0.3*zs(pd.Series(dh['econ_cells']))
dh=dh[['code','years_present','last_year','econ_cells','conflict','health']]

# merge with composite risk (has county/city/prov)
cr=pd.read_csv(base+r'\outputs\composite_risk_index.csv',encoding='utf-8-sig')
cr['code']=cr['code'].astype(str).str.strip()
m=cr.merge(dh,on='code',how='left')
m=m[m['health'].notna()]
hq=m['health'].median(); rq=m['composite_risk'].median()
def quad(r):
    hi=r['composite_risk']>=rq; lo=r['health']<hq
    if hi and lo: return 'Q1 高危×数据盲区（最该盯）'
    if hi and not lo: return 'Q2 高危×数据充分（可治理）'
    if not hi and lo: return 'Q3 低风险×数据盲区'
    return 'Q4 低风险×数据充分'
m['quadrant']=m.apply(quad,axis=1)
out=m[['code','county','province','city','decline','ss20','age_65_2020','composite_risk','years_present','last_year','conflict','data_vacuum','health','quadrant']].sort_values(['composite_risk','health'],ascending=[False,True])
out.to_csv(base+r'\outputs\stat_health_quadrant.csv',index=False,encoding='utf-8-sig')

qc=m['quadrant'].value_counts()
print('可评县数',len(m))
print('\n== 四象限分布 ==')
for k,v in qc.items(): print('  %-26s %5d  (%.1f%%)'%(k,v,100*v/len(m)))
print('\n== Q1 高危×数据盲区 Top10（最该盯）==')
q1=m[m['quadrant'].str.startswith('Q1')].sort_values('composite_risk',ascending=False)
print(q1[['county','province','decline','composite_risk','last_year','conflict','data_vacuum']].head(10).to_string(index=False))
print('\nQ1 中数据真空占比 %.0f%% | 全体真空占比 %.0f%%'%(100*q1['data_vacuum'].mean(),100*m['data_vacuum'].mean()))
# correlation risk vs health
print('复合风险 vs 健康度 相关 r=%.3f'%m['composite_risk'].corr(m['health']))
