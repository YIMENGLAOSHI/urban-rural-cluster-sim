import sys,json,glob,pandas as pd,numpy as np
sys.stdout.reconfigure(encoding='utf-8')
base=r'D:\_urbansim_work\urban_rural_cluster_sim'
res={}

def benford_chi2(vals):
    v=pd.Series([float(x) for x in vals if pd.notna(x) and float(x)>0])
    if len(v)<50: return None
    dig=np.floor(10**(np.log10(v)-np.floor(np.log10(v)))).astype(int).clip(1,9)
    obs=np.bincount(dig,minlength=10)[1:10].astype(float)
    exp=np.array([np.log10(1+1/i) for i in range(1,10)])*obs.sum()
    chi2=float(((obs-exp)**2/exp).sum())
    # critical df=8 p0.01≈20.1, p0.05≈15.5
    return round(chi2,1),int(obs.sum())

# 1) Benford on 数研 GDP (spans ~4 orders of magnitude => valid null) by province
P0=glob.glob(r'C:\Users\一梦\Desktop\0337*\中国县域*\中国县域*.xlsx')[0]
dd=pd.read_excel(P0,sheet_name='原始数据'); dd.columns=[str(c).strip() for c in dd.columns]
gcol=[c for c in dd.columns if '生产总值' in c and '人均' not in c][0]
pv='省份'
gg2=dd[dd['年份'].astype(str)=='2020'].copy(); gg2['gv']=pd.to_numeric(gg2[gcol],errors='coerce')
bgdp={}
for p,g in gg2.groupby(pv):
    r=benford_chi2(g['gv'])
    if r: bgdp[str(p)]={'chi2':r[0],'n':r[1],'sig':'p<0.01' if r[0]>20.1 else ('p<0.05' if r[0]>15.5 else 'ok')}
res['benford_gdp']=bgdp
# overall
allo=benford_chi2(gg2['gv']); res['benford_gdp_overall']={'chi2':allo[0] if allo else None,'n':allo[1] if allo else 0}
res['benford_caveat']='对普查常住人口跑本福特是方法误用：县域人口集中在20-80万、跨数量级不足，本福特要求对数均匀→必然假阳性。仅对跨≥3个数量级的GDP适用。'
top_gdp=sorted(bgdp.items(),key=lambda x:-x[1]['chi2'])[:12]
print('== 本福特χ²(首位有效数字) GDP(县,跨数量级) by 省, 降序 ==')
for k,v in top_gdp: print('  %-10s χ²=%6.1f  n=%3d  %s'%(k,v['chi2'],v['n'],v['sig']))
print('  全省总体 χ²=',res['benford_gdp_overall'])

# 2) 数研户籍 精确度/整数偏好 (尾数0 比例) + 面板疏密/滞后
P=glob.glob(r'C:\Users\一梦\Desktop\0337*\中国县域*\中国县域*.xlsx')[0]
d=pd.read_excel(P,sheet_name='原始数据'); d.columns=[str(c).strip() for c in d.columns]
hcol=[c for c in d.columns if '户籍人口' in c][0]
pv='省份' if '省份' in d.columns else [c for c in d.columns if '省' in c][0]
yr='年份'
d20=d[d[yr].astype(str)=='2020'].copy()
d20['hv']=pd.to_numeric(d20[hcol],errors='coerce')
prec={}
for p,gg in d20.groupby(pv):
    v=gg['hv'].dropna()
    if len(v)<20: continue
    # values in 万人 with 2-3 decimals; integer preference = ends in .0 or .00 (×1000 int divisible by10)
    scaled=(v*100).round().astype('Int64')
    end0=(scaled%10==0).mean(); end00=(scaled%100==0).mean()
    prec[str(p)]={'n':int(len(v)),'pct_ending_0':round(float(end0)*100,1),'pct_ending_00':round(float(end00)*100,1)}
res['precision_hukou']=prec
print('\n== 数研户籍 尾数整数偏好(%) by 省 抽样 ==')
for k in list(prec)[:8]: print('  %-8s 末位0=%.1f%% 末两位0=%.1f%% n=%d'%(k,prec[k]['pct_ending_0'],prec[k]['pct_ending_00'],prec[k]['n']))

# density/latency: years present per county for hukou col
dens=d.groupby(['code' if 'code' in d.columns else d.columns[0]]) if False else None
d['cd']=d['行政区划代码'].astype(str)
series_len=d.dropna(subset=[hcol]).groupby('cd')[yr].nunique()
prov_by_code=d.drop_duplicates('cd').set_index('cd')[pv]
lat={}
for p in pv and d[pv].dropna().unique():
    pass
dens_by_prov={}
for p,g in d.assign(cd=d['行政区划代码'].astype(str)).groupby(pv):
    sl=g.dropna(subset=[hcol]).groupby('cd')[yr].nunique()
    if len(sl)<10: continue
    lastyr=g.dropna(subset=[hcol]).groupby('cd')[yr].max()
    dens_by_prov[str(p)]={'median_years':float(sl.median()),'median_last_year':float(lastyr.median()),'n':int(len(sl))}
res['density_hukou']=dens_by_prov
print('\n== 数研户籍 面板疏密(中位有值年数)/滞后(中位最晚年) ==')
for k,v in sorted(dens_by_prov.items(),key=lambda x:x[1]['median_years'])[:10]:
    print('  %-8s 中位年数=%.0f  中位最晚年=%.0f  n=%d'%(k,v['median_years'],v['median_last_year'],v['n']))

# 3) conflict: mark vs shuyan outliers by province
cen=pd.read_csv(r'D:\_urbansim_work\census\census_county_2010-2020_v1.csv',encoding='utf-8-sig')
cen['pc2']=cen['province_code'].astype(str).str[:2]
c2p=cen.drop_duplicates('pc2').set_index('pc2')['province'].to_dict()
mo=pd.read_csv(base+r'\outputs\mark_vs_shuyan_outliers.csv',encoding='utf-8-sig')
mo['provname']=mo['code'].astype(str).str[:2].map(c2p)
res['conflict_top']=mo[['name','provname','shuyan_wan','mark_wan','rel_diff']].to_dict('records')
print('\n== 跨源冲突(马克vs数研)离群县 ==')
print(mo[['name','provname','shuyan_wan','mark_wan','rel_diff']].to_string(index=False))

json.dump(res,open(base+r'\outputs\data_quality_dims.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('\nsaved outputs/data_quality_dims.json  keys:',list(res.keys()))
