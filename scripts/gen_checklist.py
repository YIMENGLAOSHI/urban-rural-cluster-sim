# -*- coding: utf-8 -*-
import sys, json, os, csv, hashlib, io, glob
sys.stdout.reconfigure(encoding='utf-8')
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

REPO = r'D:/_urbansim_work/urban_rural_cluster_sim'
cl = json.load(io.open(REPO + '/claims.fcf.json', encoding='utf-8'))

def sha_ok(sha, name):
    """evidence file exists and hash matches"""
    if not sha: return ('无sha', False)
    cands = [os.path.join(REPO, name), os.path.join(REPO, 'outputs', name), name]
    for pth in cands:
        if os.path.exists(pth):
            h = hashlib.sha256(open(pth,'rb').read()).hexdigest()
            return (os.path.basename(pth), h.startswith(sha[:16]))
    return ('文件未找到', False)

rows = []
for i, c in enumerate(cl, 1):
    cid = c.get('claim_id') or c.get('id') or ('#%d' % i)
    verdict = c.get('verdict','')
    stmt = (c.get('claim') or c.get('statement') or '').replace('\n',' ')
    if len(stmt) > 90: stmt = stmt[:90] + '…'
    ev_notes = []
    all_ok = True
    for e in (c.get('evidence') or []):
        nm, ok = sha_ok(e.get('sha256',''), e.get('name',''))
        ev_notes.append(('√' if ok else '×') + ' ' + nm)
        if not ok: all_ok = False
    rows.append({
        '序号': i, 'claim_id': cid, 'verdict': verdict, 'statement': stmt,
        'evidence_状态': ' | '.join(ev_notes) if ev_notes else '无evidence字段',
        '核校要点': '核对证据文件与sha' if all_ok else '!!证据hash需人工复核',
    })

# CSV
csvp = REPO + '/outputs/fcf_audit_checklist.csv'
with io.open(csvp, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['序号','claim_id','verdict','statement','evidence_状态','核校要点'])
    w.writeheader(); w.writerows(rows)
print('csv rows', len(rows))

# docx
doc=Document()
sec=doc.sections[0]
sec.page_height=Cm(29.7); sec.page_width=Cm(21.0)
sec.left_margin=Cm(2.2); sec.right_margin=Cm(2.2)
st=doc.styles['Normal']; st.font.name='Times New Roman'; st.font.size=Pt(10)
st._element.rPr.rFonts.set(qn('w:eastAsia'),'宋体')

def cn(run,east='宋体'):
    run.font.name='Times New Roman'
    r=run._element; rPr=r.get_or_add_rPr()
    rf=rPr.find(qn('w:rFonts'))
    if rf is None:
        rf=OxmlElement('w:rFonts'); rPr.append(rf)
    rf.set(qn('w:eastAsia'),east)

def shade(cell,hexcolor):
    tcPr=cell._tc.get_or_add_tcPr()
    sh=OxmlElement('w:shd'); sh.set(qn('w:val'),'clear'); sh.set(qn('w:fill'),hexcolor)
    tcPr.append(sh)

para=doc.add_paragraph
p=para(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=p.add_run('FCF 人工核校清单（71 条可证伪声明）'); r.font.size=Pt(16); r.bold=True; cn(r,'黑体')
p=para(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=p.add_run('用途：投稿/外送前的逐条人工复核。核校三步：①打开 evidence 文件核对 sha256 前缀；②对照 statement 中的数字与产出文件；③核对引用书目与来源 URL。'); r.font.size=Pt(10); cn(r)

t=doc.add_table(rows=1,cols=5); t.style='Table Grid'
hdr=['#','claim_id','判定','声明摘要','证据状态']
for j,h in enumerate(hdr):
    c0=t.rows[0].cells[j]; c0.text=''
    rr=c0.paragraphs[0].add_run(h); rr.bold=True; rr.font.size=Pt(9); rr.font.color.rgb=RGBColor(0xff,0xff,0xff); cn(rr,'黑体')
    shade(c0,'1F4E79')
for r_ in rows:
    cells=t.add_row().cells
    vals=[r_['序号'],r_['claim_id'],r_['verdict'],r_['statement'],r_['evidence_状态']]
    for j,v in enumerate(vals):
        cells[j].text=''
        rr=cells[j].paragraphs[0].add_run(str(v)); rr.font.size=Pt(8.5); cn(rr)
        if j==4 and '×' in str(v): shade(cells[j],'FDE8E8')
para().paragraph_format.space_after=Pt(4)
p=para(); r=p.add_run('说明：证据状态列 √=仓库内文件存在且 sha256 前缀匹配；×=需人工复核（文件移动或 sha 锚定于历史版本）。CSV 版：outputs/fcf_audit_checklist.csv。'); r.font.size=Pt(9); cn(r)

doc.save(REPO + '/papers/FCF_audit_checklist.docx')
print('docx saved')

# summary stats
ok_cnt = sum(1 for r_ in rows if '×' not in r_['evidence_状态'] and r_['evidence_状态']!='无evidence字段')
noev = sum(1 for r_ in rows if r_['evidence_状态']=='无evidence字段')
print('auto-ok', ok_cnt, '| needs-review', len(rows)-ok_cnt-noev, '| no-evidence-field', noev)
