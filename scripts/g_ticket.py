import sys,pandas as pd
sys.stdout.reconfigure(encoding='utf-8')
base=r'D:\_urbansim_work\urban_rural_cluster_sim'
nd=pd.read_csv(base+r'\outputs\need_H_missing_list.csv',encoding='utf-8-sig')
q=pd.read_csv(base+r'\outputs\stat_health_quadrant.csv',encoding='utf-8-sig')
q['code']=q['code'].astype(str).str.split('.').str[0].str.strip().str.zfill(6)
risk=q.set_index('code')['composite_risk'].to_dict()
quad=q.set_index('code')['quadrant'].to_dict()
# 126多为市辖区,数研县域财政面板不覆盖→复合风险缺失;用普查降幅(全有)作优先级
cen=pd.read_csv(r'D:\_urbansim_work\census\census_county_2010-2020_v1.csv',encoding='utf-8-sig')
cen['code']=cen['county_code'].astype(str).str.split('.').str[0].str.zfill(6)
cen['decline']=(cen['popu_2020']-cen['popu_2010'])/cen['popu_2010']*100
dec=cen.set_index('code')['decline'].to_dict()

# 分级规则(全部有已验证判据,见 FRAMEWORK v1 §3/§5)
G4={'深圳市':'口径型:功能区/区级口径,数据存在但非县级公开','珠海市':'口径型:高流动+经济特区口径',
    '北京市':'口径型:功能核心区统计并入市本级','上海市':'口径型:市区口径特殊',
    '三亚市':'口径型:市辖功能区统计','石河子市':'口径型:兵团市','阿拉尔市':'口径型:兵团市',
    '图木舒克市':'口径型:兵团市','五家渠市':'口径型:兵团市','三沙市':'口径型:特殊建制'}
G3={'伊春市':'能力型+建制变动:15区撤并为8,历史口径断裂(官网可见撤街设镇/撤区并县)',
    '鹤岗市':'能力型:资源枯竭财政承压,年鉴数字化滞后','双鸭山市':'能力型:资源枯竭+撤街设镇',
    '七台河市':'能力型:资源枯竭','鸡西市':'能力型:资源枯竭','阜新市':'能力型:已验证——公报连续但年鉴须局长信箱申请(2025-10信箱留痕)',
    '哈尔滨市':'能力型:省会年鉴分县表公开不全','齐齐哈尔市':'能力型:收缩市统计产出减速',
    '大庆市':'能力型:油城转型期','佳木斯市':'能力型','牡丹江市':'能力型','黑河市':'能力型','绥化市':'能力型'}
RX={'G2':'处方:县/市政府公报逐年人工核(阜新模式验证:公报渠道连续),提取户籍章节;成本中,确定性高',
    'G3':'处方:市统计年鉴依申请(局长/市长信箱,附学术用途声明)+公报旁证反推;同时标注不确定度;成本高',
    'G4':'处方:不做县级采集,改口径对齐(并入市本级或功能区代码归位);引用 WRI 口径注记'}
lv={}
def grade(city):
    if city in G4: return 'G4',G4[city]
    if city in G3: return 'G3',G3[city]
    return 'G2','能力型:市县年鉴电子版公开不全(全国共性堵点L3)'
rows=[]
for _,r in nd.iterrows():
    g,why=grade(str(r['city']))
    c=str(r['county_code']).strip().split('.')[0].zfill(6)
    d0=dec.get(c)
    rows.append({'county_code':c,'county':r['county_name'],'city':r['city'],'province':r['province'],
        'G级':g,'判据':why,'常住十年降幅%':round(d0,1) if d0 is not None else None,
        '象限':quad.get(c,''),'处置':RX[g]})
t=pd.DataFrame(rows)
t['处置优先级']=t.apply(lambda x: 1 if (x['G级']!='G4' and x['常住十年降幅%'] is not None and x['常住十年降幅%']<=-10) else (2 if x['G级']!='G4' else 3),axis=1)
t=t.sort_values(['处置优先级','常住十年降幅%'],ascending=[True,True])
t.to_csv(base+r'\outputs\G_ticket_126.csv',index=False,encoding='utf-8-sig')
print('G级分布:'); print(t['G级'].value_counts().to_string())
print('\n优先级1(降幅>=10%的可采县):',(t['处置优先级']==1).sum())
print('\n优先级1 Top10:')
print(t[t['处置优先级']==1][['county','city','G级','常住十年降幅%']].head(10).to_string(index=False))
print('\n优先级1成本拆分: G2={}县(公报人工核) G3={}县(信箱申请)'.format(((t['处置优先级']==1)&(t['G级']=='G2')).sum(),((t['处置优先级']==1)&(t['G级']=='G3')).sum()))
print('覆盖缺口提示:126县中仅%d个有数研复合风险(市辖区结构性缺考)'%(t['象限']!='').sum())
