"""中文会议论文的排版程序。读取 b925a65 的原表与复算结果，输出新的同名 Word 文稿。
需要 Python 3.10+、python-docx 与 lxml。先运行绘制论文插图.py。
"""
from pathlib import Path
import csv,json,hashlib,re,math
from collections import Counter
from lxml import etree as ET
from docx import Document
from docx.shared import Pt,Mm,RGBColor
from docx.enum.style import WD_STYLE_TYPE as ST
from docx.enum.text import WD_ALIGN_PARAGRAPH as PA,WD_TAB_ALIGNMENT as TAB,WD_BREAK
from docx.enum.section import WD_SECTION_START as SS
from docx.enum.table import WD_TABLE_ALIGNMENT as TA,WD_CELL_VERTICAL_ALIGNMENT as VA
from docx.oxml import OxmlElement as O
from docx.oxml.ns import qn,nsdecls
from docx.opc.part import Part
from docx.opc.packuri import PackURI
from docx.opc.constants import RELATIONSHIP_TYPE as RT,CONTENT_TYPE as CT
R=Path(__file__).resolve().parents[1];FIG=R/'论文插图'
T=R/'复算表';V=R/'原表_b925a65'
sha='b925a6563211785df26e16aa9d749fd746133afc'
info=json.loads((V/'来源与校验.json').read_text('utf-8-sig'))
assert info['commit']==sha
for key,z in info['files'].items():
    assert hashlib.sha256((V/key).read_bytes()).hexdigest()==z['sha256'],key
def read(p):
    with p.open('r',encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def tab(n):return read(next(T.glob(f'{n:02d}_*.csv')))
def check(v,t):assert math.isclose(v,t,rel_tol=1e-5),(v,t)
git='https://github.com/shuimoniang/wh_project/blob/'+sha+'/'
post='results/post_physics/'
Title='通用机器学习势在固态电解质锂离子扩散模拟中的基准评测'
file=R/(Title+'.docx')
assert not file.is_symlink()
D=Document();sec=D.sections[0];sec.page_width=Mm(210);sec.page_height=Mm(297)
sec.left_margin=sec.right_margin=Mm(18.5);sec.top_margin=Mm(18);sec.bottom_margin=Mm(18.5)
sec.header_distance=sec.footer_distance=Mm(9.5);cw=Mm(83);cwpt=cw.pt
def el(q,**args):
    if ':' not in q:q='w:'+q
    elem=O(q);ns=q.split(':')[0]
    for k,v in args.items():elem.set(qn(ns+':'+k),str(v))
    return elem
def wipe(e,*tags):
    for t in tags:
        for x in e.findall(qn(t if ':' in t else 'w:'+t)):e.remove(x)
def put(e,t,**args):
    wipe(e,t);q=el(t,**args);e.append(q);return q
wipe(sec._sectPr,'docGrid')
def family(rp,east='宋体',latin='Times New Roman'):
    wipe(rp,'rFonts')
    rp.insert(0,el('rFonts',ascii=latin,hAnsi=latin,cs=latin,eastAsia=east))
def ppref(pr):
    for a in ['autoSpaceDE','autoSpaceDN','snapToGrid']:put(pr,a,val=0)
def style(n,east,size,step,pre=0,post=0,bold=False,indent=0):
    sty=D.styles[n] if n in D.styles else D.styles.add_style(n,ST.PARAGRAPH)
    sty.font.name='Times New Roman';sty.font.size=Pt(size);sty.font.color.rgb=RGBColor.from_string('000000')
    sty.font.bold=bold;sty.font.italic=False
    rp=sty.element.get_or_add_rPr();family(rp,east);wipe(rp,'kern','spacing')
    pr=sty.element.get_or_add_pPr();wipe(pr,'pBdr','contextualSpacing');ppref(pr)
    fmt=sty.paragraph_format;fmt.space_before=Pt(pre);fmt.space_after=Pt(post);fmt.line_spacing=Pt(step)
    fmt.widow_control=True;fmt.first_line_indent=Pt(indent)
    fmt.keep_with_next=n in ('Heading 1','Heading 2','Title','TableTitle')
    return sty
style('Normal','宋体',10.5,15.25,0,1.3,indent=21)
style('Title','黑体',18,27,0,6,True)
style('署名','宋体',10.5,16,0,7)
style('摘要','宋体',9.8,14.5,0,3)
style('关键词','宋体',9.8,14.6,0,7)
style('Heading 1','黑体',12.5,18.5,6.3,4,True)
style('Heading 2','黑体',10.7,16.3,4.5,2.2,True)
style('Caption','宋体',9,12.6,2,4.3)
style('表注','宋体',8.8,12.1,2,4)
style('TableTitle','宋体',9.3,13.5,4,2.5)
style('数据单元格','宋体',9,12.8)
style('行间公式','宋体',10.5,20.2,1.7,2.4)
style('文后文献','宋体',9.05,11.45,0,3.1)
style('页码','宋体',9.5,12)
style('Footnote Text','宋体',8.2,10.9,0,.6)
if 'Footnote Reference' not in D.styles:D.styles.add_style('Footnote Reference',ST.CHARACTER)
ds=D.styles['Footnote Reference'];ds.font.superscript=True;ds.font.color.rgb=RGBColor(0,0,0);ds.font.name='Times New Roman'
cp=D.core_properties;cp.title=Title;cp.author='人工智能与材料科学课程项目组';cp.subject='LGPS 与 β-Li₃PS₄ 的分子动力学基准评测';cp.comments='';cp.keywords='通用机器学习势,锂扩散,固态电解质,均方位移,激活能'
footer=sec.footer.paragraphs[0];footer.style='页码';footer.alignment=PA.CENTER
footer._p.append(el('fldSimple',instr=' PAGE '))
put(D.settings.element,'doNotCompressPictures')
for y in D.settings.element.xpath('./w:compat/w:compatSetting'):
    if y.get(qn('w:name'))=='compatibilityMode':y.set(qn('w:val'),'15')
def run(p,t,size=None,east=None,latin='Times New Roman',bold=None,it=None,vert=None):
    x=p.add_run(t)
    if east:family(x._r.get_or_add_rPr(),east,latin)
    if size:x.font.size=Pt(size)
    if bold is not None:x.bold=bold
    if it is not None:x.italic=it
    if vert=='sup':x.font.superscript=True
    if vert=='sub':x.font.subscript=True
    return x
submap=str.maketrans('₀₁₂₃₄₅₆₇₈₉','0123456789')
supmap=str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁻','0123456789−')
def rich(p,txt,sz=None):
    txt=re.sub(r'(?<=\d) (?=(?:K|ps|fs|eV|Å²|cm²)(?![A-Za-z]))','\u00a0',txt)
    for s in re.split(r'(\[[0-9–,，]+\]|[₀₁₂₃₄₅₆₇₈₉]+|[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+|@[^@]+@)',txt):
        if not s:continue
        if s.startswith('['):run(p,s,sz,vert='sup')
        elif s.startswith('@'):
            term=s[1:-1];v,*sb=term.split('_')
            run(p,v,sz,it=True)
            if sb:run(p,sb[0],sz,east='宋体',latin='Cambria Math' if sb[0]=='⊥' else 'Times New Roman',it=False,vert='sub')
        elif s[0] in '₀₁₂₃₄₅₆₇₈₉':run(p,s.translate(submap),sz,vert='sub')
        elif s[0] in '⁰¹²³⁴⁵⁶⁷⁸⁹⁻':run(p,s.translate(supmap),sz,vert='sup')
        else:run(p,s,sz)
    return p
def para(t='',style='Normal',align=PA.JUSTIFY,keep=None):
    p=D.add_paragraph(style=style);p.alignment=align
    if keep is not None:p.paragraph_format.keep_with_next=keep
    return rich(p,t)
def h(t,main=False,first=False):
    p=para(t,'Heading 1' if main else 'Heading 2',PA.LEFT,True)
    if first:p.paragraph_format.space_before=Pt(0)
    return p
def br():
    p=para('','Normal',PA.LEFT,False);fr=p.paragraph_format;fr.line_spacing=Pt(1);fr.space_before=fr.space_after=Pt(0);fr.first_line_indent=Pt(0);fr.widow_control=False
    run(p,'',1).add_break(WD_BREAK.COLUMN)
def fig(i,title,caption='',wd=82.3):
    path=next(FIG.glob('图'+str(i)+'_*.png'))
    p=para('','Caption',PA.CENTER,True);pf=p.paragraph_format;pf.line_spacing=1.0;pf.space_before=Pt(3.5);pf.space_after=Pt(0);pf.keep_together=True
    im=p.add_run().add_picture(str(path),width=Mm(wd));im._inline.docPr.set('descr',title+'。'+caption);im._inline.docPr.set('title',f'图 {i}　{title}')
    p=para('','Caption',PA.CENTER,bool(caption));run(p,f'图 {i}　',bold=True);rich(p,title)
    p.paragraph_format.keep_together=True
    if caption:
        p.paragraph_format.space_after=Pt(0)
        p=para(caption,'表注');p.paragraph_format.keep_together=True
        p.paragraph_format.space_before=Pt(0)
    return p
def table(n,title,widths,rows,note='',left=(0,),center=(),sz=9.05,pad=29):
    p=para('','TableTitle',PA.CENTER,True);run(p,f'表 {n}　',bold=True);rich(p,title)
    tb=D.add_table(rows=len(rows),cols=len(widths));tb.alignment=TA.CENTER;tb.autofit=False
    pr=tb._tbl.tblPr;wipe(pr,'tblBorders','tblCellMar','tblW','tblLook')
    pr.append(el('tblW',w=cw.twips,type='dxa'))
    bd=el('tblBorders')
    for e in ('top','left','bottom','right','insideH','insideV'):bd.append(el(e,val='single' if e in ('top','bottom') else 'nil',sz=8,color='000000'))
    pr.append(bd);m=el('tblCellMar')
    for k,a in [('top',pad),('bottom',pad),('left',31),('right',31)]:m.append(el(k,w=a,type='dxa'))
    pr.append(m)
    widths=[Mm(83*w/sum(widths)) for w in widths]
    for i,v in enumerate(widths):tb.columns[i].width=v
    for i,row in enumerate(rows):
        assert len(row)==len(widths)
        tr=tb.rows[i]._tr.get_or_add_trPr();tr.append(el('cantSplit'))
        if not i:tr.append(el('tblHeader',val=1))
        for j,t in enumerate(row):
            c=tb.cell(i,j);c.width=widths[j];c.vertical_alignment=VA.CENTER
            if i==0:
                bord=el('tcBorders');bord.append(el('bottom',val='single',sz=4,color='000000'));c._tc.get_or_add_tcPr().append(bord)
            p=c.paragraphs[0];p.style='数据单元格';p.alignment=PA.LEFT if j in left else PA.CENTER if j in center else PA.RIGHT
            p.paragraph_format.keep_with_next=(i<len(rows)-1 or bool(note))
            p.paragraph_format.line_spacing=Pt(sz+3.15);rich(p,str(t),sz)
    if note:para(note,'表注')
    return tb
# 原生 Word 公式，方程编号靠右。
def mr(s,it=False):
    v=el('m:r');pr=el('m:rPr');pr.append(el('m:sty',val='i' if it else 'p'));v.append(pr)
    rp=el('rPr');family(rp,'宋体','Cambria Math');rp.append(el('sz',val=21));v.append(rp)
    t=el('m:t');t.text=s;t.set('{http://www.w3.org/XML/1998/namespace}space','preserve');v.append(t);return v
def msub(base,sub,sup=False):
    e=el('m:sSup' if sup else 'm:sSub');a=el('m:e');a.append(base if not isinstance(base,str) else mr(base,True));e.append(a)
    b=el('m:sup' if sup else 'm:sub');b.append(mr(sub,False));e.append(b);return e
def frac(num,den):
    f=el('m:f')
    for k,els in [('num',num),('den',den)]:
        g=el('m:'+k)
        for w in els:g.append(w)
        f.append(g)
    return f
def eq(n,x,h=23):
    p=para('','行间公式',PA.LEFT);pf=p.paragraph_format
    pf.tab_stops.add_tab_stop(Pt(cwpt*.466),TAB.CENTER);pf.tab_stops.add_tab_stop(Pt(cwpt-1.2),TAB.RIGHT);pf.line_spacing=Pt(h);pf.keep_together=True
    run(p,'\t');om=el('m:oMath')
    for piece in x:om.append(piece)
    p._p.append(om);run(p,'\t('+str(n)+')',9.8)
# 脚注用于实验数据及协议的定位。论文在文末按引用顺序完整著录。
notes=Part(PackURI('/word/footnotes.xml'),CT.WML_FOOTNOTES,b'')
D.part.relate_to(notes,RT.FOOTNOTES)
root=ET.fromstring(('<w:footnotes '+nsdecls('w','r')+'/>').encode())
for i,kind in [(-1,'separator'),(0,'continuationSeparator')]:
    f=el('footnote',type=kind,id=i);p=el('p');r=el('r');r.append(el(kind));p.append(r);f.append(p);root.append(f)
def xrun(parent,t,link=None,part=notes,sz=16):
    target=parent
    if link:
        target=el('hyperlink')
        target.set(qn('r:id'),part.relate_to(link,RT.HYPERLINK,is_external=True));parent.append(target)
    r=el('r');rp=el('rPr');family(rp,'宋体');rp.append(el('color',val='000000'));rp.append(el('sz',val=sz));rp.append(el('u',val='none'));r.append(rp)
    txt=el('t');txt.text=t;txt.set('{http://www.w3.org/XML/1998/namespace}space','preserve');r.append(txt);target.append(r)
count=0
def fn(par,*pieces):
    global count
    count+=1;v=par.add_run();v.style='Footnote Reference';v._r.append(el('footnoteReference',id=count))
    note=el('footnote',id=count);p=el('p');pr=el('pPr');pr.append(el('pStyle',val=D.styles['Footnote Text'].style_id));p.append(pr)
    r=el('r');rp=el('rPr');rp.append(el('rStyle',val=D.styles['Footnote Reference'].style_id));r.append(rp);r.append(el('footnoteRef'));p.append(r)
    xrun(p,'  ')
    for q in pieces:
        if isinstance(q,tuple):xrun(p,q[0],q[1] if q[1].startswith('https://') else git+q[1])
        else:xrun(p,q)
    note.append(p);root.append(note)
def ref(n,au,title,journal,doi):
    p=para('','文后文献',PA.LEFT);pf=p.paragraph_format;pf.keep_together=True;pf.left_indent=Pt(14.4);pf.first_line_indent=Pt(-14.4);pf.tab_stops.add_tab_stop(Pt(14.4))
    run(p,f'[{n}]\t'+au+'. ');xrun(p._p,title,'https://doi.org/'+doi,part=D.part,sz=18);run(p,'. '+journal+'.')

# 首页通栏题名及摘要。正文采用等宽双栏。
para(Title,'Title',PA.CENTER)
para('《人工智能与材料科学》课程项目组','署名',PA.CENTER)
p=para('','摘要');run(p,'摘　要　',east='黑体',bold=True)
rich(p,'选取 Li₁₀GeP₂S₁₂（LGPS）和 β-Li₃PS₄，比较三种预训练通用机器学习势的扩散预测、结构稳定性与计算效率。99 条分子动力学轨迹中，32 条通过单条检查，27 条组成 10 组同温对照。各组锂离子扩散系数均高于文献第一性原理分子动力学参考值。700 K 下，MACE 和 CHGNet 对 LGPS 的预测分别为参考的 2.04 和 4.43 倍。固定入选轨迹后，改变拟合区间与采样时长仍可观察到高估，但三温表观活化能明显受拟合设置影响。M3GNet 单核短测加速约 241 倍，33 条轨迹均触发结构告警。评估预训练势能否用于锂扩散定量预测，需要同时考察晶体骨架的稳定性和输运量的偏差。')
p=para('','关键词',PA.LEFT);run(p,'关键词　',east='黑体',bold=True);rich(p,'通用机器学习势　固态电解质　锂离子扩散　分子动力学　活化能')
S2=D.add_section(SS.CONTINUOUS)
col=S2._sectPr.find(qn('w:cols'));col.set(qn('w:num'),'2');col.set(qn('w:space'),str(Mm(7).twips));col.set(qn('w:equalWidth'),'1')
wipe(S2._sectPr,'docGrid')
p=D.sections[0]._sectPr.getparent().getparent()
if p.tag==qn('w:p'):
    pr=p.find(qn('w:pPr'));sp=el('spacing',before=0,after=0,line=20,lineRule='exact');pr.insert(0,sp)
# 第一页
h('1　研究背景与科学问题',True,True)
para('固态电解质中的锂离子在不同晶格位点间迁移。给定温度下，离子的长时均方位移反映其扩散快慢。第一性原理分子动力学（AIMD）在每一步用电子结构计算求取原子受力[1,2]。为了观测足够多的迁移事件，往往需要长时间采样和多次独立重复。')
para('通用机器学习势（uMLIP）用预训练模型近似原子能量和受力，可以减少每一步的计算量。即使在大量晶体构型上训练过，模型对局部环境的近似仍可能影响锂离子在位点间的跃迁。由此产生两个问题。模拟能否保持目标晶相的骨架结构？通过结构检查后，扩散系数与温度依赖性是否仍有偏差？')
para('本文以未微调的模型为评测对象。首先用同温文献值衡量扩散预测误差，再分别检验采样设置、结构变化与扩散方向。计算效率按相同硬件上的每步耗时评价。')
h('2　研究对象与模型选择',True)
h('2.1　材料结构与初始占位')
para('LGPS 由含磷和锗的硫配位四面体构成骨架。Li 位点沿晶体 @c@ 轴形成迁移通道，垂直于 @c@ 轴的运动则涉及通道间的连通性[1]。为减少初始占位差别，长时对照统一采用 Qi 等[1]的有序 Zig_2 构型，每个晶胞含 50 个原子，其中 20 个为 Li。')
para('β-Li₃PS₄ 与 LGPS 同为硫化物，但不含 Ge。采用正交 Pnma 结构的 128 原子超胞，初始 Li 占据 8d 和 4b 位点，4c 位点留空[2]。比较这两种材料，可以检验同一势在另一种骨架和占位环境中能否给出可重复的输运结果。不同模型只在同材料、同构型和同温度下直接对照。')
br()
h('2.2　预训练势与原子运动',first=True)
p=para('三种势都使用 Materials Project 的第一性原理数据。MACE-MP-0 medium[3]采用高阶等变消息传递，以多体特征表示原子近邻。CHGNet 0.3.0[4]在预训练中引入磁矩监督。二者均利用 MPtrj 构型数据。M3GNet MP-2021.2.8-EFS[5]利用晶体弛豫数据，在图网络中显式引入三体相互作用。')
fn(p,'项目组，',('模型权重与软件版本','docs/gate_log.md'),'。本文采用公开提交 b925a65。')
para('三种势均直接调用公开权重。选取它们可以在相同的模拟条件下比较不同原子环境表示对输运预测的适用性。每步由当前构型计算能量及原子受力，随后由积分器更新位置和动量。与 AIMD 相比，主要改变的是受力的求取方式。三种势的训练数据和架构同时存在差别，结果不能归因于某个单独的网络模块。')
h('3　研究方法与质量控制',True)
h('3.1　模拟条件及参考数据')
p=para('采用 ASE[6] 在固定晶胞下进行 NVT 模拟，以 Nosé–Hoover 链控温，热浴时间常数为 100 fs。对同一构型和温度，各势共用初速度种子 1729、2718 和 3141。按 Maxwell–Boltzmann 分布初始化，步长为 1 fs。平衡 10 ps 后采样 100 ps，每 10 fs 保存一帧。部分轨迹延至 200 ps，延长前后仅计一次。')
fn(p,'项目组，',('模拟与复核协议','docs/protocol.md'),'及',('结构和文献数据来源','results/stage90/reference_manifest.csv'),'。')
para('LGPS 的主实验温度为 500、600、700、800 和 900 K，另补 650 K。参考值由文献[1]补充图 S3(c) 估读。β-Li₃PS₄ 取 498、548、573、598 和 648 K，参考值为文献[2]补充表 S3 中同温无应变重复的算术平均。两者均对照文献量值，未获得同一初态的逐帧 AIMD 坐标。另用 CrySF[7] 的 650 K 原始轨迹检验局部结构。它与 Zig_2 占位不同，单独分析。')
br()
# 第二页
h('3.2　从原子坐标到扩散系数',first=True)
para('展开周期边界下的坐标，扣除非锂骨架的质心平移。记 @r_i@ 为锂离子 @i@ 的位置，对离子和时间起点 @t@ 取平均，得到延迟时间 τ 下的均方位移（MSD）。')
eq(1,[mr('M',True),mr('(τ) = ⟨|'),msub('r','i'),mr('(t + τ) − '),msub('r','i'),mr('(t)'),msub(mr('|'),'2',True),msub(mr('⟩'),'i,t')],23)
para('对三维长时扩散，线性区的 MSD 斜率为示踪扩散系数 @D@ 的 6 倍。')
eq(2,[mr('D',True),mr(' = '),frac([mr('1')],[mr('6')]),mr(' '),frac([mr('d'),mr('M',True)],[mr('dτ')])],30)
para('斜率以 Å²/ps 表示时，式（2）的结果乘以 10⁻⁴ 即换算为 cm²/s。图 1 对照了各元素的运动。重叠的时间起点用于平均，不能计作独立样本。')
fig(1,'LGPS 在 700 K 下的分元素 MSD','取生产段前 100 ps，逐延迟取三个种子的中位数。灰带为该时长的主拟合窗。纵轴分图标度不同，曲线包括结构告警轨迹。')
h('3.3　单条轨迹和成组比较')
p=para('要求能量和受力有限，均温偏差不超过 5%。骨架相干度中位数低于 0.35 或近邻交换持续至少 0.5 ps 时记录结构告警。主拟合窗取生产时长的 10% 至 25%，MSD 对数斜率须在 0.8 至 1.2 之间，另以 5%–20% 和 15%–30% 两个邻窗复算，@D@ 与主值的相对差不超过 30%。生产段等分为三段，以相同的 5–10 ps 窗检查正斜率、对数斜率及各段 @D@ 相对中位数的 ±30% 容差，并核查长程位移。')
fn(p,'图 1 采用',('同批分元素数据','preview84/elements.csv'),'，九条轨迹在 10 ps 处的 Li 和骨架 MSD 已与',('新版配对表',post+'paired.csv'),'核对。')
para('同一材料、温度和模型至少需两个合格种子，且最大与最小 @D@ 之比不超过 1.5。以组几何均值除以同温文献值，记为 @R@。文献读图范围、独立种子极差和采用不同拟合窗的结果分别列示，不将三者合并为置信区间。')
br()
h('4　扩散预测与稳健性',True,True)
h('4.1　入选范围和同温偏差')
p=para('主实验 90 条、补温 9 条均达到目标时长。52 条触发结构告警，另有 15 条未通过其他检查。32 条单独合格，其中 5 条缺少同组重复，余下 27 条组成 10 组（表 1）。')
fn(p,'项目组，',('轨迹索引',post+'index.csv'),'、',('排除记录',post+'excluded.csv'),'和',('成组对照',post+'accuracy.csv'),'。告警与数值问题重叠时优先计入告警。')
labels={'mace':'MACE','chgnet':'CHGNet','m3gnet':'M3GNet'}
per=tab(1);grp=tab(2)
quality=[['材料','模型','完成','告警','合格','入选','组数']]
for key,material in [('LGPS','LGPS'),('beta','β 相')]:
    for model,name in labels.items():
        r,=[i for i in per if i['scope']==key and i['model']==model]
        quality.append([material,name]+[r[k] for k in ('N','risk','pass1','used','groups')])
assert len(grp)==10 and sum(int(r[5]) for r in quality[1:])==27
table(1,'两种材料的轨迹筛选结果',[12,17,10,10,10,10,10],quality,'合格指通过单条检查。入选指进入成组比较。',left=(0,1),sz=8.6,pad=21)
para('图 2 中十组 @R@ 均大于 1。700 K 下，MACE、CHGNet 和文献的 @D@ 分别为 3.253、7.056 和 1.593 × 10⁻⁵ cm²/s。相对偏差按 (@R@ − 1) × 100% 计算，分别为 +104% 和 +343%。')
fig(2,'各组扩散系数相对于同温文献值的比值','前九行为 LGPS，末行为 β-Li₃PS₄。灰条分别取读图上下 2 像素和文献重复的分块误差包络。空心点略作纵向错位。')
para('逐组取最小的模型值除以参考范围上界，最低仍为 1.81。现有种子间的离散和所示参考范围无法单独解释高估。未成组的模拟仍保留在表 1 的分母中，不能把缺少合格组解读为扩散系数为零。')
br()
# 第三页
h('4.2　延长后入选组的变化',first=True)
p=para('主实验中有 7 个条件、21 条轨迹延至 200 ps。单条合格数由 22 增至 27。延长前后均有 8 个入选组，但 MACE 的 600 K 组因合格重复不足退出，CHGNet 的 700 K 组进入。两个阶段的总体误差同时受到组成员更替和采样时长的影响。')
fn(p,'项目组，主实验',('延长前逐条结果','results/recheck/batch90/tables/diffusion_results.csv'),'和',('延长后逐条结果','results/stage90/diffusion_results.csv'),'。')
h('4.3　固定轨迹后分步改变拟合条件')
para('选取 LGPS 在 650、700、800 K 下入选的 16 条轨迹，保持模型、温度和种子不变。650 K 的 5 条均为 100 ps，拟合窗为 10–25 ps。其余 11 条为 200 ps，先只将主窗从 20–50 ps 改为 10–25 ps，再保持该窗并仅取前 100 ps。每一步都与上一步比较（图 3）。')
fig(3,'同一批轨迹的扩散系数变化','每点为一条轨迹，竖线为组内极差。未改变设置的 650 K 轨迹不绘出。截短结果仅用于敏感性分析。')
p=para('只改拟合窗时，单条 @D@ 变化为 −12.4% 至 +15.5%。再缩短采样，变化为 −19.3% 至 +27.2%。例如 800 K 的 CHGNet 组先由参考的 3.62 倍升至 4.09 倍，再升至 4.13 倍。三种设置的组均值均偏高（表 2）。')
fn(p,'项目组，',('三种设置下的逐条结果','results/recheck/rebuild67/direction/direction.csv'),'与',('补温后的三温记录','results/recheck/zig650/mechanism90/directions.csv'),'。')
modes=['protocol','fixed','first100']
v=tab(9)
z=[['模型','温度 / K','原方案','统一窗','前 100 ps']]
for model in ['mace','chgnet']:
    for t in [650,700,800]:
        vals=[float(next(i['R'] for i in v if i['mode']==mode and int(i['K'])==t and i['model']==model)) for mode in modes]
        z.append([labels[model],str(t)]+[f'{x:.2f}' for x in vals])
table(2,'固定成员后的同温比值 @R@',[18,15,15,15,19],z,sz=8.8,pad=20)
br()
h('5　物理可靠性与偏差来源',True,True)
h('5.1　骨架的局部配位和整体有序度')
p=para('在 CrySF 的 LGPS 初态上，比较 650 K 下的 AIMD 与三种势。图 4(a) 取 AIMD 开头和各势舍去 2 ps 后的等长轨迹。以 0.05 Å 分箱，Li–S 径向分布函数的第一峰半高全宽由 AIMD 的 0.459 Å 增至 MACE、CHGNet 和 M3GNet 的 0.520、0.565 和 0.542 Å。峰宽变化表明局部距离分布变宽。')
fn(p,'项目组，',('径向分布函数',post+'rdf.csv'),'、',('峰形与配位数',post+'peaks.csv'),'及',('相干度时序',post+'order.csv'),'。短窗只作结构诊断。')
fig(4,'CrySF 构型的局部距离分布与骨架变化','(a) 各取 3.99 ps、134 帧，模型种子为 1729。(b) 仅比较 AIMD 和 M3GNet，自共同初态起记录。虚线标出 0.35，瞬时越线不等同于整条轨迹告警。')
para('M3GNet 的 P–S 和 Ge–S 配位数仍为 3.996 和 4.004，接近四配位。图 4(b) 用初始强衍射向量上的归一化骨架强度表征有序度。AIMD 和 M3GNet 的时间中位数分别为 0.844 和 0.198。局部四配位得以保留时，骨架整体仍可明显偏离初始排列。')
h('5.2　分别去掉一项结构检查')
a0=tab(5)[0]
assert [int(a0[k]) for k in ('N','neither','coherence_only','exchange_only','both')]==[99,48,35,1,15]
para('统一取全部 99 条轨迹的前 100 ps，35 条仅相干度偏低，1 条仅持续换邻，15 条两者均有。以两项判据的并集为参照，只看换邻会漏掉 35 条，只看相干度会漏掉 1 条。两项检查互有补充，告警并不等同于已证实相变。')
p=para('延长后另有 1 条 CHGNet 轨迹在 800 K 出现持续换邻，告警总数从 51 增至 52。该温度另两条入选轨迹各有一个低相干度的 10 ps 时段。剔除与该段相交的位移对后，主窗 @D@ 分别改变 +6.93% 和 −9.83%。')
fn(p,'项目组，',('800 K 分段结构与扩散复核','report/chg800-long.md'),'。持续换邻的种子为 3141。')
br()
# 第四页
h('5.3　模型差异的方向分解',first=True)
para('对 LGPS，取 @c@ 轴位移均方斜率的 1/2 为 @D_c@，取垂直平面内两维位移平方和的平均值随延迟时间变化的斜率除以 4，得到 @D_⊥@。用 CHGNet 减去 MACE，记差值为 Δ。对同温、同种子的每一对轨迹，三维平均满足')
eq(3,[mr('Δ'),mr('D',True),mr(' = '),frac([mr('Δ'),msub('D','c')],[mr('3')]),mr(' + '),frac([mr('2Δ'),msub('D','⊥')],[mr('3')])],32)
para('三个温度共有 7 对可比较的重复。图 5 中总差值均为正，6 对的横向两维合计贡献较大，650 K 的种子 3141 两项几乎相等。800 K 的种子 2718 轴向项为负，抵消了部分横向差异。')
fig(5,'CHGNet 与 MACE 扩散系数差的分解','空心条和实心条分别为式（3）的第一项和第二项。菱形为两项之和。各对先分解，再比较方向。')
para('横向项包含两个维度。若按单维比较 |Δ@D_⊥@| 和 |Δ@D_c@|，横向差值较大的对数在原方案、统一窗、再截短采样后分别为 5、4、3 对。模型间的差值不能直接解释为某一方向迁移更容易。')
h('5.4　相对于各方向参考值的偏差')
p=para('各分量除以文献[1]对应方向的扩散系数。以 650 K 为例，MACE 的轴向和横向比值为 1.78 和 3.75，CHGNet 为 3.17 和 7.98。16 条轨迹的横向高估倍数均较大。即使把两个方向的读图值分别向最不利端移动 2 像素，横向与轴向高估倍数之比最低约为 1.65。该结果提示应优先核查通道间跳跃，但尚未测得单条迁移路径的势垒。')
fn(p,'项目组，',('文献总量及分向读图坐标','data/qi_zig2_digitization.csv'),'。两方向读图误差单独变化。')
para('文献分向值按三维平均合成后，比直接读出的总量高 2.3%–3.8%。因此总量比较采用总量读数，分向比较使用各自方向的读数。')
br()
h('6　温度依赖性与跨材料比较',True,True)
h('6.1　扩散系数的温度依赖性')
para('按温度等权，将 ln @D@ 对 1/@T@ 作线性拟合。式（4）中 @D_0@ 为指前因子，@k_B@ 为玻尔兹曼常数，@E_a@ 为该温区的表观活化能。')
eq(4,[mr('ln '),mr('D',True),mr(' = ln '),msub('D','0'),mr(' − '),frac([msub('E','a')],[msub('k','B'),mr('T',True)])],31)
para('LGPS 的六个温度均有 CHGNet 合格组（图 6）。拟合得到 0.1112 eV，文献同温点复算为 0.1695 eV。逐次剔除一个温点，二者分别为 0.0915–0.1229 和 0.1655–0.1749 eV。')
fig(6,'LGPS 扩散系数随倒温度的变化','直线为文献与 CHGNet 的六温拟合。MACE 仅标出共同温点。竖线表示种子极差或文献读图范围。')
h('6.2　共同温区的敏感性')
p=para('加入 650 K 后，两种势在 650、700、800 K 有共同数据。三点拟合仅有一个残差自由度。去掉 650 K 则只余两点。表 3 中，MACE 相对参考的差值随采样设置变号。')
fn(p,'项目组，',('650 K 补充实验','report/zig650.md'),'及',('三温候选拟合','results/recheck/zig650/comparison90.csv'),'。')
fitrows=tab(8)
z=[['模拟及拟合设置','MACE','CHGNet','文献']]
for title,mode in zip(['原方案','统一拟合窗','再取前 100 ps'],modes):
    vals=[float(next(r['Ea_eV'] for r in fitrows if r['mode']==mode and r['model']==m)) for m in ['mace','chgnet']]
    z.append([title]+[f'{k:.4f}' for k in vals]+[f"{float(fitrows[0]['reference_eV']):.4f}"])
table(3,'三个共同温点的表观活化能（eV）',[30,16,18,15],z,sz=8.9,pad=21)
para('原方案下 CHGNet 的 @D_c@/@D_⊥@ 在 650 K 为 1.71–1.97，在 800 K 为 0.97–1.44。统一取前 100 ps 后，800 K 的范围变为 1.09–1.90，与 650 K 重叠。现有证据不足以确认迁移机制发生切换，也不足以证明跨温度始终保持同一机制。')
br()
# 第五页
h('6.3　跨材料对照的范围',first=True)
para('在 LGPS 的三个共同温点，MACE 的 @R@ 为 2.04–2.46，均小于 CHGNet 的 3.62–4.78。对 β-Li₃PS₄，CHGNet 和 M3GNet 各 15 条均出现结构告警。仅 MACE 在 598 K 有两个合格重复，@D@ 为文献值的 4.30 倍。')
para('两种材料的参考条件也有差别。β-Li₃PS₄ 文献[2]采用 Green–Kubo 法，本研究采用 MSD 斜率。温度、骨架、初始占位和参考方法均有变化。仅凭一个合格组，难以分辨这些因素各自对偏差的贡献。')
para('统一取前 100 ps 和 10 ps 延迟，对 99 条轨迹的骨架和 Li 的 MSD 分别取对数。两者的 Pearson 相关系数为 0.884。按材料、温度和模型划分 33 组，分别减去组内均值后，合并计算的相关系数降至 0.294。每组仅三个种子，不能据此认定骨架运动导致扩散高估。')
h('7　计算效率与综合评价',True)
p=para('在 Xeon Gold 6430 单核上，对 700 K、50 原子的 Zig_2 体系采用相同的 2 fs 步长计时。VASP 的每步中位耗时为 9.828 s。扣除 10 步预热后，VASP 计时 20 步，各势合计 60 步。表 4 另列 RTX 4090 上采用 1 fs 步长的短测吞吐。')
fn(p,'项目组，',('硬件、步长与原始计时','results/stage90/runtime.csv'),'及',('速度汇总',post+'speed.csv'),'。')
z=[['模型','CPU 秒/步','加速倍数','LGPS','β 相']]
for row in tab(16):
    z.append([labels[row['model']],f"{float(row['median_s_step']):.4f}",f"{float(row['CPU_ratio']):.1f}"]+[f'{float(row[k]):.1f}' for k in ('GPU_Qi700_ps_h','GPU_beta648_ps_h')])
table(4,'同机 CPU 加速与独立的 GPU 吞吐测试',[18,18,16,14,14],z,'加速倍数仅比较同一 CPU 的每步耗时。末两列为 GPU 吞吐量（ps/h），依次取 LGPS 700 K 和 β-Li₃PS₄ 648 K。',sz=8.55,pad=22)
para('M3GNet 在单核短测中最快，但其 33 条生产轨迹都有结构告警，无法给出满足本研究标准的扩散误差。短测加速倍数不能直接代表取得一组合格输运结果所节省的时间。')
h('8　结论与展望',True)
para('三种预训练势均降低了单步计算成本。通过结构和重复性检查的十组扩散系数仍全部偏高。固定轨迹的对照表明，高估现象对选窗和时长较稳健，活化能差值对这两项设置更敏感。')
para('后续可先在 700 K 对同一占位构型统计 Li 驻留时间和跨通道跳跃次数，再用第一性原理复核具体路径的迁移势垒。若开展微调，应保留独立构型和温度检验其可迁移性。')
br()
h('补充分析　数值校正的检验',True,True)
para('利用 LGPS 的 500、600、700、800 和 900 K 数据，按五温高估倍数的几何均值 5.02175 校正 CHGNet。另将参考与模拟之比的对数对倒温度拟合，并以仅拟合文献 ln @D@ 作为对照。三者均未使用 650 K 数据估计参数。该温度的文献值事先可见，模拟取合格种子 2718、3141 的几何均值。模型权重不变。')
para('650 K 的单倍数校正与仅拟合文献的绝对偏差相差约 0.3 个百分点（表 5）。将六个文献读图位置各取上下 2 像素的端点，逐一重算五温参数。64 种组合中，单倍数校正有 42 种更接近参考值，其余 22 种为仅拟合文献更近。端点枚举用于检查结论是否变化，不代表胜出概率。')
z=[['方法','650 K 偏差 / %','六温 MAPE / %']]
for item,name in zip(tab(14),['CHGNet 原值','单倍数校正','温度校正','仅拟合文献']):
    a=float(tab(12)[0][item['method']+'_pct']);b=float(item['MAPE_pct'])
    z.append([name,f'{a:+.2f}'.replace('-','−'),f'{b:.2f}'])
table(5,'留出 650 K 与轮流留温的误差',[25,25,28],z,'第二列为有符号相对偏差。末列为事后轮流留出六个温点的平均绝对百分比误差，各温等权。',sz=8.7,pad=20)
para('六温轮流留出时，仅拟合文献的平均误差最小。校正减小了原始偏差，尚未显示出超出文献温度趋势的稳定预测收益。')
h('参考文献',True)
refs=[
('Qi C, Zhou Y, Yuan X, et al','Machine learning-accelerated first-principles study of atomic configuration and ionic diffusion in Li10GeP2S12 solid electrolyte','Materials, 2024, 17(8): 1810','10.3390/ma17081810'),
('Žguns P, Yildiz B','Strain sensitivity of Li-ion conductivity in β-Li3PS4 solid electrolyte','PRX Energy, 2022, 1(2): 023003','10.1103/PRXEnergy.1.023003'),
('Batatia I, Benner P, Chiang Y, et al','A foundation model for atomistic materials chemistry','J. Chem. Phys., 2025, 163: 184110','10.1063/5.0297006'),
('Deng B, Zhong P, Jun K, et al','CHGNet as a pretrained universal neural network potential for charge-informed atomistic modelling','Nat. Mach. Intell., 2023, 5: 1031–1041','10.1038/s42256-023-00716-3'),
('Chen C, Ong S P','A universal graph deep learning interatomic potential for the periodic table','Nat. Comput. Sci., 2022, 2: 718–728','10.1038/s43588-022-00349-3'),
('Larsen A H, Mortensen J J, Blomqvist J, et al','The atomic simulation environment—a Python library for working with atoms','J. Phys. Condens. Matter, 2017, 29: 273002','10.1088/1361-648X/aa680e'),
('Cortés H A, Rincón Bonilla M, Akhmatskaya E','Unsupervised density-based method for analyzing ion mobility in crystalline solid-state electrolytes','npj Comput. Mater., 2025, 11: 368','10.1038/s41524-025-01861-6')]
for j,v in enumerate(refs,1):ref(j,*v)
notes._blob=ET.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
assert len(D.tables)==5 and len(D.inline_shapes)==6 and len(refs)==7 and len(tab(17))==33
D.save(file)
print(file.name,'sections',len(D.sections),'tables',len(D.tables),'figures',len(D.inline_shapes),'notes',count)
