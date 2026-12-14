# -*- coding: utf-8 -*-
import sys,json
sys.stdout.reconfigure(encoding='utf-8')
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

base=r'D:\_urbansim_work\urban_rural_cluster_sim'
doc=Document()
sec=doc.sections[0]
sec.page_height=Cm(29.7); sec.page_width=Cm(21.0)
sec.top_margin=Cm(2.54); sec.bottom_margin=Cm(2.54); sec.left_margin=Cm(3.0); sec.right_margin=Cm(3.0)
st=doc.styles['Normal']; st.font.name='Times New Roman'; st.font.size=Pt(11)
st._element.rPr.rFonts.set(qn('w:eastAsia'),'宋体')
def cn(run,east='宋体',latin='Times New Roman'):
    run.font.name=latin; r=run._element; rPr=r.get_or_add_rPr()
    rf=rPr.find(qn('w:rFonts'))
    if rf is None: rf=OxmlElement('w:rFonts'); rPr.append(rf)
    rf.set(qn('w:eastAsia'),east)
def para(text,size=11,bold=False,align='just',color=None,space_after=6,first_indent=True,italic=False,east='宋体'):
    p=doc.add_paragraph(); amap={'just':WD_ALIGN_PARAGRAPH.JUSTIFY,'left':WD_ALIGN_PARAGRAPH.LEFT,'center':WD_ALIGN_PARAGRAPH.CENTER}
    p.alignment=amap.get(align,WD_ALIGN_PARAGRAPH.JUSTIFY); pf=p.paragraph_format
    pf.space_after=Pt(space_after); pf.line_spacing=1.4
    if first_indent and align=='just': pf.first_line_indent=Pt(size*2)
    r=p.add_run(text); r.font.size=Pt(size); r.bold=bold; r.italic=italic
    if color: r.font.color.rgb=RGBColor(*color)
    cn(r,east); return r
def heading(text,level=1):
    sizes={1:16,2:13,3:12}; colors={1:(0x1f,0x4e,0x79),2:(0x2e,0x6d,0x9c),3:(0x33,0x33,0x33)}
    p=doc.add_paragraph(); pf=p.paragraph_format; pf.space_before=Pt(12); pf.space_after=Pt(6); pf.keep_with_next=True
    r=p.add_run(text); r.bold=True; r.font.size=Pt(sizes.get(level,12)); r.font.color.rgb=RGBColor(*colors.get(level,(0x33,0x33,0x33))); cn(r,'黑体')
def shade(cell,hexcolor):
    tcPr=cell._tc.get_or_add_tcPr(); sh=OxmlElement('w:shd'); sh.set(qn('w:val'),'clear'); sh.set(qn('w:fill'),hexcolor); tcPr.append(sh)
def make_table(headers,rows,caption=None,src=None):
    if caption: para(caption,size=10.5,bold=True,align='center',space_after=4,first_indent=False)
    t=doc.add_table(rows=1,cols=len(headers)); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.style='Table Grid'
    hdr=t.rows[0].cells
    for j,h in enumerate(headers):
        hdr[j].text=''; p=hdr[j].paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        r=p.add_run(h); r.bold=True; r.font.size=Pt(9.5); r.font.color.rgb=RGBColor(0xff,0xff,0xff); cn(r,'黑体'); shade(hdr[j],'1F4E79')
    for row in rows:
        cells=t.add_row().cells
        for j,v in enumerate(row):
            cells[j].text=''; p=cells[j].paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            r=p.add_run(str(v)); r.font.size=Pt(9.5); cn(r)
    if src: para(src,size=9,color=(0x66,0x66,0x66),space_after=10,first_indent=False,italic=True,align='left')
    return t

para('城乡人口-住房-迁移实证系统 · 论文十六',12,False,'center',space_after=2,first_indent=False,color=(0x66,0x66,0x66),east='黑体')
para('数据即信号',26,True,'center',space_after=4,first_indent=False,east='黑体')
para('统计可得性的形态作为县域收缩与治理承压的代理指标：理论框架与七省检验',14,True,'center',space_after=10,first_indent=False,color=(0x1f,0x4e,0x79),east='黑体')
para('（探索性研究 · 全部结论可证伪 · 不指控具体地方隐瞒或腐败）',10.5,False,'center',space_after=14,first_indent=False,italic=True,color=(0x88,0x88,0x88))

heading('摘要',1)
para('本文提出并检验"数据即信号"命题：一个地区统计数据的形态（密度、时滞、精度、冲突、残影、渠道），是其统计能力、财政健康与治理承压程度的代理指标；缺失只是该信号的退化形式。在三定理（收缩定理、定位定理、解耦定理）基础上，本文构建四层结构（L0全国—L1省级—L2指标级—L3县级载体）与数据真空 G0–G4 分级，对 126 个缺分县户籍单元逐县出具处置工单；以纯读官方发布日期戳的方法对七省年鉴索引扫描，发现三起同日批量补发脉冲（辽宁三卷、江苏五卷、吉林四卷，合计清零 12 卷历史真空）、两个零缺口样板（山西、广东），无一省存在未补真空——省级真空在 2014–2020 数字政务窗口被整体自愈，而县级载体层（L3）零自愈（阜新 2012–2024 年鉴仍须信箱申请）。进一步发现"双尾失明"：主流县域面板结构性排除核心市辖区，缺考单元呈双尾分布——能力型真空区常住十年中位 −17.2%（覆盖面板的约 6 倍），口径型真空区中位 +55.4%，全国收缩画像因此被系统性平滑。本文同时完成两项方法自纠（人口本福特误用、辽宁"省级滞后"误判被残影通道证伪），并将全部命题登记为八条可证伪声明（FCF #62–#69）。')
para('关键词：数据即信号；统计可得性；数据真空；统计健康度；双尾失明；真空可逆性；可证伪',10.5,False,'center',space_after=12,first_indent=False,east='黑体')

heading('1 引言：从"数据的缺失"到"缺失的数据"',1)
para('实证社会科学通常把数据缺失当作需要克服的障碍。本文主张反转视角：在一国统计体系内部，哪些单元的数据可得、以何种形态可得、多久更新一次、从哪些渠道可得——这一"可得性形态"本身携带信息。它不是关于经济结果的直接测度，而是关于**统计与治理能力**的测度；而统计能力恰是治理能力中最易被观测、最难以伪装的部分。')
para('命题的背景是本团队构建县域净外流面板（G=I−(P−H)）时持续遭遇的 126 个缺分县户籍单元。若仅归因于采集受限，则浪费了一个潜在信息源。本文将"数据可得性"当因变量研究，形成理论框架并逐层检验。')

heading('2 三定理',1)
make_table(['定理','内容','关键证据','FCF'],
 [['T1 收缩定理','分县数据难公开的城市，辖县收缩更深（−2.80% vs −1.36%，约2倍；跌超15%县占23.1% vs 13.9%）','真空∩官方14座资源枯竭城：鹤岗/双鸭山/七台河/伊春4座全中','#62'],
  ['T2 定位定理','真空须在县级载体+指标级定位；省级笼统论断既漏报（辽宁能源表滞后3年）也误报（辽宁省级年鉴反而准时）','辽宁统计局局长信箱2026-03-19官方承认经普年能源数据推迟一年','#64/#66'],
  ['T3 解耦定理','省级出版节奏与县级真空解耦：真空最重的黑龙江省级年鉴反而最快（12月<江苏13<辽宁14）','七省日期戳扫描','#67']],
 caption='表1 三定理总览',
 src='来源：FCF #62–#67，全部经 falsifiable-claim-v1 schema 校验。')

heading('3 四层结构与堵点定位',1)
make_table(['层','载体','实测状态','判定'],
 [['L0 全国汇总','国家年鉴/普查','准时完整','无堵点'],
  ['L1 省级年鉴','省年鉴/省公报','全国基本准时（数据年末→发布12–19月）','不是堵点'],
  ['L2 指标级','年鉴内具体表','经普年推迟一年（辽宁能源表滞后3年，官方留痕）','中等'],
  ['L3 县级载体','市县年鉴电子版','阜新2012–2024无公开电子版，须局长信箱申请','真正堵点']],
 caption='表2 四层结构',
 src='来源：各省官网年鉴索引；阜新局长信箱申请留痕（2025-10-31）。')
para('政策含义随之收窄："统计与信息公开能力"专项应精准投放于 L3 层（市县年鉴数字化公开），而非省级。')

heading('4 数据真空分级 G0–G4 与 126 工单',1)
para('把二元"有/无"升级为五级工单制：G0 全公开电子化；G1 公开但滞后；G2 公报有年鉴无；G3 须依申请；G4 口径特殊/建制变动。对 126 个缺分县户籍单元逐县判定：G2 55 县（公报逐年人工核）、G3 48 县（信箱申请+旁证反推）、G4 23 县（口径对齐，不做县级采集）。按普查降幅排序，32 县进入优先级1（27 信箱申请+5 公报人工核），榜首为哈尔滨平房区（−73.9%）、鹤岗兴山区（−52.8%）、双鸭山岭东区（−52.6%）等资源枯竭市辖区。')
make_table(['G级','定义','县数','处置','实测案例'],
 [['G0','全链条公开电子化','—','直接采集','江苏、广东多数'],
  ['G1','公开但滞后/缺年','—','等待+旁证','辽宁分县（面板止2018系源侧滞后）'],
  ['G2','公报有、年鉴无','55','公报逐年人工核','阜新（公报2014–2025连续恰缺2013）'],
  ['G3','须依申请','48','信箱申请+留痕','阜新年鉴（浙大生信箱申请留痕）'],
  ['G4','口径特殊/建制变动','23','口径对齐','深圳/珠海/兵团市/伊春撤并期']],
 caption='表3 G0–G4 分级与126工单',
 src='来源：outputs/G_ticket_126.csv。')

heading('5 六维测量与两项方法自纠',1)
para('六维=疏密、滞后、精度、冲突、残影、渠道；每维配可复现协议与证伪条件。实测：数研户籍"末位0"占9–14%（≈随机基线），无粗制整数造假指纹（诚实阴性）；马克vs数研跨源中位差0.0%，尾部7靶点（岢岚8万vs18.7万）即人工回溯清单。两项自纠：其一，对普查常住人口运行本福特检验属方法误用（人口量级集中、不跨数量级，必然假阳性），已推翻留痕；其二，"辽宁省级数据滞后至2018"经残影通道（官方发布日期戳）证伪为第三方汇编面板的采集滞后——残影通道的用途不是替代官方数据，而是校验我们从数据中得出的结论本身。')

heading('6 真空可逆性与七省扫描',1)
para('纯读官方发布日期戳，对 31 省年鉴索引逐省检索，24 省取得可比日期戳：8 起同日批量补发脉冲、清零 53 卷历史真空（表4）；13 省零缺口连续上传（山西 25 年、广东 20 期、浙江/福建/湖北/海南/重庆/山东/河北等）；其余省份年鉴确认连续存在、逐卷日期戳待补。31 省无一存在"至今未补"的省级真空。')
make_table(['脉冲','卷数','日期'],
    [['云南','13（2007–2019）','2020-03-27（全国最大单次）'],
     ['河南','12+5=17（2002–2018）','2019-12-31 / 2022-03-23'],
     ['湖南','9（2006–2014）','2015-06-30'],
     ['江苏','5（2015–2019）','2020-01-19'],
     ['吉林','4（2011–2014）','2015-07-24'],
     ['辽宁','3（2012–2014）','2014-12-29'],
     ['江西','2（2004–2005）','2009-07-08（最早）']],
    caption='表4 全国补发脉冲扫描（24 省日期戳，8 起 / 53 卷）',
    src='来源：各省统计局/政府官网年鉴索引，检索于2026-12；outputs/selfheal_scan.json。脉冲窗口 2009–2022。')
para('可逆性三律：其一，修复靠脉冲不靠时间——L1 的自愈来自一次性基建投入，三起脉冲合计清零 12 卷历史真空，2014–2020 后 L1 无新真空；其二，点缺是疤痕——阜新 2013 年公报在连续序列中永缺十年；其三，真空会下渗——L1 自愈不传导至 L3（阜新年鉴仍须申请），层间自愈率之差（L1≈100% vs L3≈0%）即投资缺口的度量。')

heading('7 双尾失明：市辖区的结构性缺考',1)
make_table(['子集','n','常住十年中位','极端值'],
 [['G3 能力型真空区','47','−17.2%','平房区 −73.9%'],
  ['G2 公报可核','40','+9.4%','−21.1%~+169.9%'],
  ['G4 口径型真空区','21','+55.4%','+127.8%'],
  ['对照：覆盖面板','2212','−2.9%','—']],
 caption='表5 缺考市辖区的双尾分布',
 src='来源：outputs/G_ticket_126.csv；普查县级常住2010/2020。')
para('主流县域统计年鉴系结构性排除核心市辖区，缺考单元左尾密集（极端收缩）右尾延伸（极端增长），两端同时不可见。任何只用县域面板的全国收缩画像都被系统性平滑：既低估极端收缩县数，也漏掉极端增长极。这是 G=I−(P−H) 恒等式之外，监测体系需要单独补盲的第四块拼图。')

heading('8 统计健康度 × 实体风险四象限',1)
para('将统计健康度（序列长度+最晚年+经济字段覆盖+冲突标志）与实体复合风险叠加，2,212 县分四象限：Q1 高危×数据盲区 576 县（26.0%）为双重盲区最优先（须经县级公报复核）；Q2 高危×数据充分 530 县可直接治理；两维相关 r≈0.27，象限是治理优先级定位工具而非因果模型。')

heading('9 国际映射与差异化贡献',1)
para('世界银行 SPI 测"政府发布得如何"，OECD OURdata、OpenDataBarometer 测数据开放与一致性；本框架补足国际与国内平台均缺的一块——获取侧代价：G0–G4 分级、信箱申请留痕、三/四层解耦、层间自愈率之差。对国内平台（数研/马克/聚汇/图灵/官网镜像），本文给出冲突检测与精度审计的协议位。')

heading('10 诚实边界与证伪条件汇总',1)
para('① 相关≠因果≠指控：缺数据与收缩同源，不对无 C 型证据（官方承认）者指控隐瞒；单条证据不下结论，A+B+C 三型交叉才入 FCF。② 本福特对人口与整万元 GDP 均非理想对象，仅弱旁证。③ "滞后"必须区分源侧采集滞后与地方断更，裁决权归残影通道。④ G 级是获取侧状态，G3 本身是合法公开渠道。⑤ 双尾失明的口径型高增长可能反映区划扩张，需口径核对。全部八条命题（#62–#69）的证伪条件已逐条登记于 claims.fcf.json。')

heading('证据与可复现',1)
para('脚本：scripts/{vacuum_quant, composite_risk, dq2, dq_score, ln_latency, prov_latency, selfheal_scan, g_ticket}.py。数据：outputs/{data_vacuum_analysis, data_quality_dims, stat_health_quadrant, liaoning_yearbook_latency, province_latency_cross, selfheal_scan}.json、G_ticket_126.csv。残影通道：各省官网年鉴索引日期戳、阜新局长信箱申请留痕、辽宁省统计局 2026-03-19 回复。理论文档：FRAMEWORK_数据即信号_v1.md（v1.2，§1–§12）。可视化：RISK.html（复合风险地图+双尾直方图）。',9.5,False,'left',space_after=2,first_indent=False,color=(0x66,0x66,0x66),italic=True)

footer=sec.footer; fp=footer.paragraphs[0]; fp.alignment=WD_ALIGN_PARAGRAPH.CENTER
def add_field(p,instr):
    r=p.add_run(); fc=OxmlElement('w:fldChar'); fc.set(qn('w:fldCharType'),'begin'); r._r.append(fc)
    it=OxmlElement('w:instrText'); it.set(qn('xml:space'),'preserve'); it.text=instr; r._r.append(it)
    r2=p.add_run(); fc2=OxmlElement('w:fldChar'); fc2.set(qn('w:fldCharType'),'end'); r2._r.append(fc2)
rr=fp.add_run('第 '); cn(rr); add_field(fp,' PAGE '); rr2=fp.add_run(' 页'); cn(rr2)

out=base+r'\papers\paper16_data_as_signal.docx'
doc.save(out)
print('SAVED',out)
from docx import Document as D2
dd=D2(out); ps=[x.text for x in dd.paragraphs if x.text.strip()]
joined=''.join(ps)
for kw in ['双尾失明','可逆性','G0','L3','脉冲','−17.2','山西','广东','证伪','自纠']:
    print(kw, kw in joined)
print('paras',len(ps),'tables',len(dd.tables))
