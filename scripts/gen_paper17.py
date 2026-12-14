# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc=Document()
sec=doc.sections[0]
sec.page_height=Cm(29.7); sec.page_width=Cm(21.0)
sec.top_margin=Cm(2.54); sec.bottom_margin=Cm(2.54)
sec.left_margin=Cm(3.0); sec.right_margin=Cm(3.0)
st=doc.styles['Normal']
st.font.name='Times New Roman'; st.font.size=Pt(11)
st._element.rPr.rFonts.set(qn('w:eastAsia'),'宋体')

def cn(run,east='宋体',latin='Times New Roman'):
    run.font.name=latin
    r=run._element; rPr=r.get_or_add_rPr()
    rf=rPr.find(qn('w:rFonts'))
    if rf is None:
        rf=OxmlElement('w:rFonts'); rPr.append(rf)
    rf.set(qn('w:eastAsia'),east)

def para(text,size=11,bold=False,align='just',color=None,space_after=6,first_indent=True,italic=False):
    p=doc.add_paragraph()
    amap={'just':WD_ALIGN_PARAGRAPH.JUSTIFY,'left':WD_ALIGN_PARAGRAPH.LEFT,'center':WD_ALIGN_PARAGRAPH.CENTER}
    p.alignment=amap[align]
    pf=p.paragraph_format; pf.space_after=Pt(space_after); pf.line_spacing=1.4
    if first_indent and align=='just': pf.first_line_indent=Pt(size*2)
    r=p.add_run(text); r.font.size=Pt(size); r.bold=bold; r.italic=italic
    if color: r.font.color.rgb=RGBColor(*color)
    cn(r)
    return p

def heading(text,level=1):
    sizes={1:16,2:13,3:12}
    colors={1:(0x1f,0x4e,0x79),2:(0x2e,0x6d,0x9c),3:(0x33,0x33,0x33)}
    p=doc.add_paragraph(); pf=p.paragraph_format
    pf.space_before=Pt(12); pf.space_after=Pt(6); pf.keep_with_next=True
    r=p.add_run(text); r.font.size=Pt(sizes.get(level,12)); r.bold=True
    r.font.color.rgb=RGBColor(*colors.get(level,(0,0,0)))
    cn(r,'黑体')
    pPr=p._p.get_or_add_pPr(); ol=OxmlElement('w:outlineLvl'); ol.set(qn('w:val'),str(level-1)); pPr.append(ol)
    return p

def shade(cell,hexcolor):
    tcPr=cell._tc.get_or_add_tcPr()
    sh=OxmlElement('w:shd'); sh.set(qn('w:val'),'clear'); sh.set(qn('w:fill'),hexcolor)
    tcPr.append(sh)

def make_table(headers,rows,caption=None,src=None):
    if caption:
        para(caption,size=10.5,bold=True,align='center',space_after=4,first_indent=False)
    t=doc.add_table(rows=1,cols=len(headers))
    t.alignment=WD_TABLE_ALIGNMENT.CENTER
    t.style='Table Grid'
    hdr=t.rows[0].cells
    for j,h in enumerate(headers):
        hdr[j].text=''
        p=hdr[j].paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        r=p.add_run(h); r.bold=True; r.font.size=Pt(10); r.font.color.rgb=RGBColor(0xff,0xff,0xff); cn(r,'黑体')
        shade(hdr[j],'1F4E79')
    for row in rows:
        cells=t.add_row().cells
        for j,v in enumerate(row):
            cells[j].text=''
            p=cells[j].paragraphs[0]
            r=p.add_run(str(v)); r.font.size=Pt(10); cn(r)
    if src:
        para(src,size=9,color=(0x66,0x66,0x66),space_after=10,first_indent=False,italic=True,align='left')
    return t

# footer page numbers
footer=sec.footer
fp=footer.paragraphs[0]; fp.alignment=WD_ALIGN_PARAGRAPH.CENTER
def add_field(p,instr):
    r=p.add_run(); fldChar=OxmlElement('w:fldChar'); fldChar.set(qn('w:fldCharType'),'begin'); r._r.append(fldChar)
    it=OxmlElement('w:instrText'); it.set(qn('xml:space'),'preserve'); it.text=instr; r._r.append(it)
    r2=p.add_run(); fc=OxmlElement('w:fldChar'); fc.set(qn('w:fldCharType'),'end'); r2._r.append(fc)
rr=fp.add_run('第 '); cn(rr)
add_field(fp,' PAGE ')
rr=fp.add_run(' 页 / 共 '); cn(rr)
add_field(fp,' NUMPAGES ')
rr=fp.add_run(' 页'); cn(rr)

# ================= content =================
para('政策简报 · Policy Brief',size=10,align='center',color=(0x66,0x66,0x66),first_indent=False)
para('市级统计公开的黄金样板：南通模式',size=18,bold=True,align='center',space_after=4,first_indent=False)
para('——一个把"获取路径本身文档化"的市级统计局，如何同时解决统计公开的三个堵点',size=12,align='center',color=(0x2e,0x6d,0x9c),space_after=10,first_indent=False)
para('乔瀚（Qiao, Han） · 城乡集群模拟项目 · 数据即信号支线 · 2026 年 12 月',size=10,align='center',color=(0x66,0x66,0x66),first_indent=False,space_after=14)

heading('摘要',1)
para('在中国 333 个地级市的统计年鉴公开分层抽样中（n=19，框架 §12.5），南通是唯一在"栏目存在、内容连续、可发现性"三个堵点上同时得满分的样本：1983 年以来连续出版 43 期、逐年 12 月发布（数据年末到发布约 12 个月）、官网电子版全序列可查，并于 2025 年 3 月 14 日发布官方《数据获取步骤说明》——把"目录展开、EXCEL 逐表下载"的操作路径写成公开教程。本简报提炼南通模式的三个可复制要素，给出全国推广的最小行动清单，并说明其与本项目"数据即信号"框架（G 分级、三定理）的衔接。全部证据来自官方网页日期戳与公开页面留痕，可复核。')

heading('一、为什么南通是样板',1)
para('本项目对 19 个分层抽样市的核查显示：市级年鉴公开的堵点不是"设不设栏目"（约 150 个市官网均有年鉴栏目），而是三件事——内容是否连续维护（齐齐哈尔、大同官网仅单卷或无栏目，第三方付费站反而持有更全序列）、发布是否及时（鞍山 2023 卷迟至 2025 年 10 月上网，滞后 34 个月）、用户是否找得到（岳阳年鉴公开但需市民信箱申请才获官方指路）。南通是唯一三关全过的样本。',first_indent=True)
make_table(
    ['堵点','典型失败形态（样本市）','南通的做法'],
    [['栏目存在','大同：官网无年鉴栏目','官网专设年鉴频道，市政府门户同步镜像'],
     ['内容连续','齐齐哈尔：官网仅 2021 单卷','1983 年以来连续 43 期，2025 卷 2025-12-31 上网'],
     ['发布及时','鞍山：滞后 34 个月','逐年 12 月发布，数据年末到发布约 12 个月'],
     ['可发现性','岳阳：需信箱申请才获指路','2025-03-14 发布《数据获取步骤说明》公开教程']],
    caption='表 1 三个堵点与南通做法对照',
    src='资料来源：各市统计局官网公开页面与发布日期戳，本项目 L3 分层抽样（框架 §12.5，FCF #70）。')

heading('二、南通模式的三个可复制要素',1)
para('第一，把获取路径写成公开教程。多数市把年鉴"挂上网"即视为公开完成，但用户面对复杂目录往往不知如何取数。南通市统计局 2025 年 3 月发布的《数据获取步骤说明》明确告知：点击目录展开、点左上角 EXCEL/HTML 转换、任选子目录在线下载或浏览。这是全国抽样中首个把"怎么拿"文档化的市级统计局——它把可发现性从运气变成了制度。',first_indent=True)
para('第二，逐年发布的稳定节奏。南通 2020–2025 各卷均在当年 12 月发布（如 2023 卷 2023-12-11、2024 卷 2024-12-31），数据年末到发布约 12 个月，与省级最快档（广东 10–12 月）持平。稳定的节奏使用户形成预期，也使第三方聚合站失去"补位"空间。',first_indent=True)
para('第三，长序列的制度连续性。43 期连续出版跨越多轮政府网站改版与机构改革而不断档——这依赖的不是某次投入脉冲，而是把年鉴电子化纳入常规职责。对照本项目可逆性三律：省级真空靠脉冲修复（辽宁/江苏/河南等 8 起 53 卷），南通证明市级层面可以靠制度连续性根本不产生真空。',first_indent=True)

heading('三、全国推广的最小行动清单',1)
make_table(
    ['行动','成本','覆盖堵点','建议主体'],
    [['发布一页纸《数据获取步骤说明》','极低（一次编写）','可发现性','各市统计局综合处'],
     ['历年卷补挂官网电子版（一次性数据工程）','低（存量数字化）','内容连续','参照省级脉冲先例：辽/苏/豫/滇 8 起 53 卷同日补发'],
     ['固定"当年 12 月发布电子版"写入编印制度','低（流程约定）','发布及时','参照广东/黑龙江/山西（10–12 月档）'],
     ['政府门户镜像年鉴频道','低','可发现性','参照南通（门户+统计局双入口）、天水（借市政门户）']],
    caption='表 2 最小行动清单（按成本升序）',
    src='注：全部行动均为既有公开做法的复制，不涉及新增统计调查。')
para('优先对象是本项目 G2/G3 级样本市（官网弱或须信箱申请者）与 126 个缺分县户籍数据的县所在市——按四重叠加榜（FCF #71），湖南/辽宁/广东的靶心县所在市应第一批纳入。公开一步到位，则"数据真空"从研究障碍变为治理透明的凭证。',first_indent=True)

heading('四、与"数据即信号"框架的衔接',1)
para('在本框架（FRAMEWORK v1.2）中，G 分级度量获取侧代价，三定理刻画真空与收缩、定位与解耦的规律。南通模式提供了框架的正向锚点：G0 的最高形态不是"恰好有数据"，而是"获取路径制度化"。据此本框架新增判据建议——"是否发布获取教程"作为 G 级评定的加分项；未来 L3 扩样至 333 市时，"有教程市"与"无教程市"的对照将成为检验公开质量与治理能力关系的最干净变量。',first_indent=True)
para('诚实边界：本简报基于单市深度案例与 n=19 抽样，未做因果识别；南通的财政与人员条件未纳入对照，其模式在财力薄弱市的可复制性有待检验；抽样判级基于官网公开形态，不含线下渠道。',first_indent=True)

heading('可复现与引用',1)
para('证据文件：FRAMEWORK_数据即信号_v1.md（§12.5–12.5d）、outputs/l3_scan_final19.json、scripts/l3_final.py；官方页面：南通市统计局《南通统计年鉴2025》出版发行公告（2026-01-12）、《南通统计年鉴》数据获取步骤说明（2025-03-14）、兰州市统计局年鉴出版动态（2022-01-14、2023-11-22）。引用本项目请注明：Qiao, H. 城乡集群模拟项目（github.com/yimeng2026/urban-rural-cluster-sim），FCF #70。',first_indent=False)

doc.save(r'D:/_urbansim_work/urban_rural_cluster_sim/papers/paper17_nantong_model.docx')
print('saved paper17, paras ok')
