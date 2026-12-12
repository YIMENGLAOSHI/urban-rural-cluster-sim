# -*- coding: utf-8 -*-
"""县市卷2022 全省PDF批量下载+解析 户籍人口"""
import sys, os, time, urllib.request, urllib.parse, re, json
sys.stdout.reconfigure(encoding='utf-8')
import pdfplumber
import warnings
warnings.filterwarnings('ignore')

REPO = r'D:\_urbansim_work\urban_rural_cluster_sim'
RAW = r'D:\_urbansim_work\_reggen\xs_pdfs'
os.makedirs(RAW, exist_ok=True)

FILES = ['北京市','上海市、江苏省','天津市、河北省','山西省、内蒙古自治区','内蒙古自治区、辽宁省',
 '辽宁省','吉林省','黑龙江省','江苏省、浙江省','浙江省、安徽省','安徽省、福建省','福建省、江西省',
 '江西省、山东省','山东省、河南省','河南省、湖北省','湖北省、湖南省','广东省、广西壮族自治区',
 '广西壮族自治区、海南省','海南省、重庆市','四川省、贵州省','云南省、西藏自治区','陕西省、甘肃省',
 '宁夏回族自治区、新疆维吾尔自治区','新疆维吾尔自治区','云南省','四川省','广东省','广西壮族自治区',
 '山东省','河南省','河北省','湖北省','湖南省','江西省','浙江省','安徽省','福建省','江苏省',
 '山西省','内蒙古自治区','宁夏回族自治区','西藏自治区','陕西省','甘肃省','青海省','青海省、新疆维吾尔自治区']

def dl(name, tries=4):
    p = f'中国县域统计年鉴-县市卷2022/{name}.pdf'
    local = os.path.join(RAW, name + '.pdf')
    if os.path.exists(local) and os.path.getsize(local) > 10000:
        return local
    u = 'https://raw.githubusercontent.com/data889/dataset/main/' + urllib.parse.quote(p)
    for i in range(tries):
        try:
            req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
            d = urllib.request.urlopen(req, timeout=90).read()
            open(local, 'wb').write(d)
            return local
        except Exception as e:
            time.sleep(3)
    return None

def fw2s(s):
    tbl = str.maketrans('０１２３４５６７８９．，', '0123456789.,')
    return s.translate(tbl)

def parse_pdf(path):
    out = []
    with pdfplumber.open(path) as pdf:
        for pg in pdf.pages:
            t = pg.extract_text() or ''
            t = fw2s(t)
            lines = [l.strip() for l in t.splitlines() if l.strip()]
            # 找县名行(含多个 XX区/县/市/旗)与户籍人口行
            county_line = None; hp_line = None
            for i, l in enumerate(lines):
                names = re.findall(r'[\u4e00-\u9fa5]{2,10}(?:区|县|市|旗|自治县|自治旗)', l)
                if len(names) >= 3 and county_line is None and '指标' not in l:
                    county_line = (i, names)
                if l.startswith('户籍人口'):
                    hp_line = l
            if county_line and hp_line:
                vals = re.findall(r'\d+\.\d+|\d+', hp_line.replace('户籍人口', '').replace('万人', ''))
                names = county_line[1]
                if len(vals) >= len(names):
                    for n, v in zip(names, vals):
                        out.append({'county': n, 'H_wan': float(v)})
    return out

all_rows = []
for name in FILES:
    p = dl(name)
    if not p:
        print('FAIL', name); continue
    rows = parse_pdf(p)
    print(name, '->', len(rows), '县')
    for r in rows:
        r['src_file'] = name
    all_rows += rows
    time.sleep(1)

json.dump(all_rows, open(r'D:\_urbansim_work\_reggen\xs2022_hukou.json', 'w', encoding='utf-8'),
          ensure_ascii=False)
print('总计', len(all_rows), '县·记录')
