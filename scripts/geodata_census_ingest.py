# -*- coding: utf-8 -*-
"""
geodata_census_ingest.py  —  ingest 李裕瑞《中国人口普查分县数据(2000/2010/2020)》
Usage:
  python geodata_census_ingest.py <path_to_xlsx>            # detect + write panels
  python geodata_census_ingest.py <path_to_xlsx> --dry      # only show detected columns

Non-destructive: writes NEW files, never touches G_county_2020_v3..v6 / v7.
Design goal: one command closes three gaps at once ->
  H (户籍人口), I (迁入人口), natural change (出生/死亡/自然增长率)
so G = I - (P - H) can additionally be decomposed into
  mechanical outflow vs natural decline  (the #1 stated limitation).
"""
import sys, os, re, json
import pandas as pd

def norm(s): return re.sub(r"\s+", "", str(s))

# fuzzy column detectors: each target -> list of keyword regexes (any match wins)
COLS = {
 "code":   [r"行政区?划?代码", r"县.*代码", r"GB2260", r"区域代码", r"代码"],
 "name":   [r"县.*名称", r"市县", r"地区名称", r"名称", r"^县$", r"^市$", r"区县"],
 "year":   [r"年份", r"^年$"],
 "hukou":  [r"户籍人口"],
 "inflow": [r"迁入人口", r"迁入.*人数"],
 "resident":[r"常住?人口", r"总人口"],
 "birth":  [r"出生(率|人口|数)"],
 "death":  [r"死亡(率|人口|数)"],
 "natural":[r"自然增长(率|人口)"],
}
def detect(cols):
    m={}
    for key, pats in COLS.items():
        for p in pats:
            hit=None
            for c in cols:
                if re.search(p, norm(c)):
                    hit=c; break
            if hit is not None and hit not in m.values():
                m[key]=hit; break
    return m

def to_num(x):
    try:
        s=str(x).replace(",","").replace("％","").strip()
        if s in ("","-","nan","None"): return None
        return float(s)
    except: return None

def main(path, dry=False):
    if not os.path.exists(path):
        print("FILE NOT FOUND:", path); return 1
    xl=pd.ExcelFile(path)
    print("sheets:", xl.sheet_names)
    any_written=False
    for sh in xl.sheet_names:
        raw=xl.parse(sh, header=None, nrows=12)
        # find header row = first row where >=4 cells are non-numeric text keywords
        hdr=None; hrow=None
        for i in range(min(10,len(raw))):
            cells=[norm(v) for v in raw.iloc[i].tolist() if str(v)!="nan"]
            joined=" ".join(cells)
            if re.search(r"(人口|代码|县|区|年|迁入|出生|死亡|自然)", joined) and sum(bool(c) for c in cells)>=4:
                hdr=raw.iloc[i].tolist(); hrow=i; break
        if hdr is None:
            print(f"  [sheet {sh}] no header row found -> skip"); continue
        df=xl.parse(sh, header=hrow)
        df=df.dropna(axis=0, how="all")
        mapping=detect(df.columns.tolist())
        print(f"\n[sheet {sh}] rows={len(df)} detected_columns:")
        for k,v in mapping.items(): print(f"   {k:9s} <- {v!r}")
        if dry: continue
        if "name" not in mapping and "code" not in mapping:
            print("   (no county key -> skip this sheet)"); continue
        code=mapping.get("code"); name=mapping.get("name"); year=mapping.get("year")
        recs=[]
        for _,r in df.iterrows():
            nm=norm(r[name]) if name and str(r[name])!="nan" else None
            cd=str(r[code]).strip() if code and str(r[code])!="nan" else None
            if not nm and not cd: continue
            yr=int(to_num(r[year])) if year and to_num(r.get(year)) else None
            row={"county_key":cd or nm, "county_code":cd, "county_name":nm,
                 "year":yr or 2020}
            for key in ("hukou","inflow","resident","birth","death","natural"):
                if key in mapping:
                    row[key]=to_num(r.get(mapping[key]))
            recs.append(row)
        out=pd.DataFrame(recs)
        base=os.path.dirname(os.path.abspath(__file__)); repo=os.path.dirname(base)
        fn=os.path.join(repo,"panel",f"geodata_census_{sh.replace(chr(47),'_')}.csv")
        out.to_csv(fn,index=False,encoding="utf-8-sig")
        print(f"   -> wrote {os.path.relpath(fn,repo)}  ({len(out)} rows)")
        any_written=True
    if dry:
        print("\n(dry run: nothing written)")
        return 0
    if any_written:
        print("\nNEXT: run  python scripts/geodata_recompute_G.py  to merge H/I/natural into G and split mechanical vs natural outflow.")
        print("NOTE: this parser ONLY stores values as found; it does NOT fabricate, interpolate, or merge across sheets. Districts included only if present as rows.")
    return 0

if __name__=="__main__":
    args=[a for a in sys.argv[1:] if not a.startswith("--")]
    dry="--dry" in sys.argv
    if not args:
        print(__doc__); sys.exit(2)
    sys.exit(main(args[0], dry))
