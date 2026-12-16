"""会议论文单栏图。输入为固定版本的 CSV 文件，不调用或修改原有计算脚本。"""
from pathlib import Path
import csv,json,hashlib
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt, font_manager as fm
from matplotlib.lines import Line2D
from matplotlib.ticker import MultipleLocator,AutoMinorLocator
R=Path(__file__).resolve().parents[1]
V=R/'原表_b925a65'; T=R/'复算表'; A=R/'论文插图'; H=V/'results/post_physics'
A.mkdir(exist_ok=True)
for d in ['SVG','PDF']:(A/d).mkdir(exist_ok=True)
data=json.loads((V/'来源与校验.json').read_text('utf-8-sig'))
assert data['commit']=='b925a6563211785df26e16aa9d749fd746133afc'
for p,s in data['files'].items():assert hashlib.sha256((V/p).read_bytes()).hexdigest()==s['sha256']
def read(p):
    with p.open('r',encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def tab(n):return read(next(T.glob(f'{n:02d}_*.csv')))
bases=tab(2); ele=read(V/'preview84/elements.csv'); direct=read(V/'results/recheck/rebuild67/direction/direct.csv')
ql='qi_zig2'
styles={'mace':('MACE','o','-',0.06,'white'),'chgnet':('CHGNet','s','--',.18,'.18'),'m3gnet':('M3GNet','^','-.',.38,'white'),'ref':('文献 AIMD','D','-',.01,'.01')}
names={n.name for n in fm.fontManager.ttflist}
cn=next(n for n in ('SimSun','Noto Serif CJK SC','STSong','Microsoft YaHei') if n in names)
en='Times New Roman' if 'Times New Roman' in names else 'DejaVu Serif'
mpl.rcParams.update({'font.family':[en,cn],'font.size':9.2,'mathtext.fontset':'stix',
'axes.labelsize':9.4,'axes.labelpad':2.4,'axes.linewidth':.68,'axes.edgecolor':'.12','text.color':'.04','axes.labelcolor':'.04','xtick.labelsize':8.65,'ytick.labelsize':8.65,'legend.fontsize':8.7,
'xtick.direction':'in','ytick.direction':'in','xtick.top':True,'ytick.right':True,'xtick.major.size':3,'ytick.major.size':3,'xtick.major.width':.65,'ytick.major.width':.65,'xtick.major.pad':2.6,'ytick.major.pad':2.6,'xtick.minor.size':1.55,'ytick.minor.size':1.55,'axes.unicode_minus':True,'legend.handlelength':2.05,'legend.handletextpad':.38,'legend.columnspacing':1.1,'legend.borderpad':.08,'legend.frameon':False,'lines.linewidth':1.03,'lines.markersize':3.9,'lines.markeredgewidth':.75,'savefig.facecolor':'white','svg.fonttype':'path','svg.hashsalt':'lgps-b925a65','pdf.fonttype':42,'ps.fonttype':42})
wid=83/25.4
def sty(m):
    lbl,mk,ls,k,fill=styles[m]
    return dict(label=lbl,marker=mk,ls=ls,color=str(k),mfc=fill,mec=str(k),lw=1,ms=4.0)
def out(f,n):
    f.canvas.draw()
    ren=f.canvas.get_renderer()
    for a in f.axes:
        x0,y0,x1,y1=a.get_tightbbox(ren).extents
        if min(x0,y0,f.bbox.width-x1,f.bbox.height-y1)<-1.5:print('check margin',n,np.round((x0,y0,x1,y1),1),f.bbox.extents)
    f.savefig(A/(n+'.png'),dpi=600)
    f.savefig(A/'SVG'/(n+'.svg'),metadata={'Date':None})
    f.savefig(A/'PDF'/(n+'.pdf'),metadata={'CreationDate':None})
    print(n,round(f.get_figheight()*25.4,2),'mm')
    plt.close(f)
def key(m,ls=None):
    opts=sty(m)
    if ls:opts['ls']=ls
    return Line2D([],[],**opts)
def legend(f,items,y=1.,**kw):
    f.legend(handles=items,ncol=len(items),loc='upper center',bbox_to_anchor=(.511,y),borderaxespad=0.12,**kw)
# 图1　已发布的首100 ps检查点，用最新同批逐条数据核实10 ps切片，图中不估计最终 D。
mm=('mace','chgnet','m3gnet')
pt={(r['model'],r['seed']):r for r in read(H/'paired.csv') if r['K']=='700'}
checks=[r for r in ele if float(r['lag_ps'])==10]
assert len(checks)==len(pt)==9
for v in checks:
    for name in ('Li','framework'):
        assert abs(float(v[name])-float(pt[v['model'],v['seed']][name+'_A2']))<1e-7
f,ax=plt.subplots(2,2,figsize=(wid,2.85),sharex=True)
f.subplots_adjust(left=.144,right=.977,top=.90,bottom=.156,hspace=.14,wspace=.28)
for a,field,lab,high,step in zip(ax.ravel(),['Li','S','P','Ge'],['(a) Li','(b) S','(c) P','(d) Ge'],[172,6.4,2.45,2.45],[50,2,1,1]):
    a.axvspan(10,25,facecolor='.921',edgecolor='none')
    for m in mm:
        z=[r for r in ele if r['model']==m]
        xx=sorted(set(float(r['lag_ps']) for r in z))
        vs=np.array([[float(next(r[field] for r in z if int(r['seed'])==seed and float(r['lag_ps'])==lag)) for lag in xx] for seed in [1729,2718,3141]])
        assert vs.shape==(3,17)
        yy=np.median(vs,axis=0);print('panel range',field,m,round(max(yy),3)) if max(yy)>high else None
        a.plot(xx,yy,markevery=[8,10,12,14,16],**(sty(m)|dict(ms=3.25,lw=.89)))
    a.set(xlim=(-.9,26.2),xticks=[0,5,10,15,20,25],ylim=(0,high),yticks=np.arange(0,high,step))
    a.tick_params(labelsize=8.1,pad=2.15)
    a.text(.065,.94,lab,transform=a.transAxes,va='top',fontsize=8.7)
f.text(.029,.535,r'MSD / $\mathrm{\AA}^2$',rotation=90,ha='center',va='center',fontsize=9.3)
f.text(.56,.012,'延迟时间 τ / ps',ha='center',va='bottom',fontsize=9.3)
legend(f,[key(m) for m in mm],.995,columnspacing=.95)
out(f,'图1_各元素的均方位移')
# 图2　独立重复、均值和两种参考范围，均除以各组文献中心值。
f=plt.figure(figsize=(wid,3.47));a=f.add_axes([.301,.128,.667,.783])
dall=read(V/'results/stage90/diffusion_results.csv')+read(V/'results/recheck/zig650/current/tables/diffusion_results.csv')
labels=[]
a.axvline(1,c='.55',ls='--',lw=.45,zorder=1)
for y,r in enumerate(bases):
    q=float(r['aimd']);g=float(r['D'])/q
    m=r['model'];tt=r['K']
    ds=sorted(float(z['D_cm2_s'])/q for z in dall if z['reference_id']==r['reference'] and z['model']==m and z['temperature_K']==tt and z['seed'] in r['seeds'].split('/'))
    assert len(ds)>=2 and abs(np.exp(np.log(ds).mean())-g)<1e-8
    label=tt+'  '+('MACE' if m=='mace' else 'CHGNet')
    labels.append(label)
    a.plot([float(r['low'])/q,float(r['high'])/q],[y,y],color='.48',lw=4.7,solid_capstyle='butt',zorder=2)
    a.plot([min(ds),max(ds)],[y+.10,y+.10],color='.24',lw=.77,zorder=2)
    a.scatter(ds,y+.14+np.linspace(-.082,.082,len(ds)),marker='o',s=12,facecolors='white',edgecolors='k',lw=.68,zorder=3)
    a.plot(g,y-.122,'D',ms=3.22,color='k',zorder=4)
    a.text(9.96,y,f'{g:.2f}',ha='right',va='center',fontsize=8.5)
a.set(ylim=(9.57,-.6),yticks=range(10),yticklabels=labels,xlim=(.28,10.17),xticks=[1,2,3,4,5,6,7,8],xlabel='同温扩散系数之比')
a.tick_params(axis='y',length=0,labelsize=8.3)
for y in [1.5,3.5,5.5,7.5,8.5]:a.axhline(y,color='.3' if y==8.5 else '.83',lw=.67 if y==8.5 else .38)
a.text(-.05,1.017,'温度 / K    模型',va='bottom',ha='right',transform=a.transAxes,fontsize=8.15)
a.text(.99,1.017,'均值',va='bottom',ha='right',transform=a.transAxes,fontsize=8.15)
legend(f,[Line2D([],[],color='.45',lw=3.5,label='参考范围'),Line2D([],[],marker='o',mfc='white',color='k',ls='none',ms=3.6,label='单条结果'),Line2D([],[],marker='D',color='k',ls='none',ms=3.5,label='几何均值')],1.0,columnspacing=.7,handlelength=1.02,fontsize=8.3)
out(f,'图2_十组扩散系数与同温参考值')
# 图3　固定成员的两个控制。单点为每条轨迹D变动，与其前一设置比较。
vars=tab(10)
f=plt.figure(figsize=(wid,2.7));a=f.add_axes([.197,.174,.77,.674])
a.axhline(0,color='.42',lw=.64)
for i,(t,m) in enumerate([(700,'mace'),(700,'chgnet'),(800,'mace'),(800,'chgnet')]):
    z=[r for r in vars if str(t)+'K_'+m+'_' in r['id']]
    assert len(z)==(2 if (t,m)==(800,'chgnet') else 3)
    for dx,(field,mark,fill) in zip([-.20,.20],[('window_pct','o','white'),('length_pct','s','.1')]):
        yy=[float(r[field]) for r in z];xx=i+dx+np.linspace(-.053,.053,len(yy))
        a.vlines(i+dx,min(yy),max(yy),color='.45',lw=.75)
        a.scatter(xx,yy,s=17,marker=mark,facecolors=fill,edgecolors='k',lw=.8,zorder=4)
    if i<3:a.axvline(i+.5,color='.3' if i==1 else '.82',lw=.45)
a.set(ylabel='扩散系数的相对变化 / %',xlim=(-.55,3.55),ylim=(-24,32),yticks=[-20,-10,0,10,20,30],xticks=range(4),xticklabels=['MACE\n700 K','CHGNet\n700 K','MACE\n800 K','CHGNet\n800 K'])
a.tick_params(axis='x',top=False,length=0,pad=4)
legend(f,[Line2D([],[],marker=k,mfc=c,color='k',ls='none',label=t) for k,c,t in [('o','white','只改拟合窗'),('s','.1','随后缩短采样')]],.985,handlelength=1.2)
out(f,'图3_拟合区间与采样时长的影响')
# 图4　CrySF两个不同起点的观测，轴标题及图注明确时间。
rdf=read(H/'rdf.csv');order=read(H/'order.csv')
f,ax=plt.subplots(2,1,figsize=(wid,3.15))
f.subplots_adjust(left=.169,right=.969,top=.898,bottom=.134,hspace=.53)
for m,ls,shade,lbl in [('aimd','-','.02','AIMD'),('mace','--','.2','MACE'),('chgnet',':','.32','CHGNet'),('m3gnet','-.','.50','M3GNet')]:
    z=[r for r in rdf if r['source']==m and r['element']=='Li' and 1.65<float(r['r_A'])<3.8]
    ax[0].plot([float(r['r_A']) for r in z],[float(r['g']) for r in z],ls=ls,color=shade,lw=1.15,label=lbl)
    if m in ('aimd','m3gnet'):
        z=[r for r in order if r['source']==m]
        ax[1].plot([float(r['time_ps']) for r in z],[float(r['coherence']) for r in z],ls='-' if m=='aimd' else '-.',color='.04' if m=='aimd' else '.27',lw=.73)
ax[0].set(xlim=(1.7,3.65),ylim=(0,4.7),yticks=[0,1,2,3,4],xlabel='Li–S 间距 / Å',ylabel=r'$g_{\mathrm{Li–S}}(r)$')
ax[1].set(xlim=(0,10),ylim=(0,1.11),yticks=[0,.25,.5,.75,1],ylabel='骨架相干度',xlabel='自初态起的时间 / ps')
ax[1].axhline(.35,ls='--',color='.38',lw=.73)
ax[0].text(.03,.95,'(a)',transform=ax[0].transAxes,va='top',fontsize=8.3)
ax[1].text(.975,.55,'(b)',transform=ax[1].transAxes,ha='right',va='center',fontsize=8.3)
f.align_ylabels(ax)
legend(f,list(ax[0].lines),.995,columnspacing=.72,handlelength=1.32,fontsize=7.86)
out(f,'图4_局部配位与骨架有序度')
# 图5　三维平均的分量。净差用空心菱形，轴向有符号，避免百分比在反向项下大于100%的误解。
pairs=[r for r in tab(7) if r['mode']=='protocol']
f=plt.figure(figsize=(wid,2.85));a=f.add_axes([.233,.168,.728,.694])
a.axvline(0,color='.25',lw=.68)
for i,r in enumerate(pairs):
    c=1e5*float(r['axis_part']);p=1e5*float(r['plane_part']);d=1e5*float(r['delta'])
    a.barh(i-.175,c,.224,facecolor='white',edgecolor='.1',lw=.67)
    a.barh(i+.175,p,.224,facecolor='.32',edgecolor='.14',lw=.57)
    a.plot(d,i,'D',mec='black',mfc='black',ms=3.45,lw=.83)
a.set(xlim=(-1.15,5.98),xticks=range(-1,6),ylim=(6.5,-.5),yticks=range(7),yticklabels=[r['K']+'   '+r['seed'] for r in pairs],xlabel='扩散系数差 / (10⁻⁵ cm² s⁻¹)')
a.tick_params(axis='y',length=0,pad=4)
for y in [1.5,4.5]:a.axhline(y,color='.62',lw=.55)
a.text(-.045,1.012,'T / K   种子',ha='right',va='bottom',transform=a.transAxes,fontsize=8.2)
from matplotlib.patches import Patch
legend(f,[Patch(facecolor='white',edgecolor='k',label='轴向项'),Patch(facecolor='.32',edgecolor='k',label='横向两维合计'),Line2D([],[],marker='D',ls='none',color='k',mfc='black',ms=3.6,label='总差值')],.997,handlelength=1.15,columnspacing=.92,fontsize=8.45)
out(f,'图5_同种子模型差的方向分解')
f=plt.figure(figsize=(wid,2.78));a=f.add_axes([.173,.155,.796,.612])
a.set(xlim=(1.068,2.045),ylim=(-12.74,-8.45),yticks=[-12,-11,-10,-9])
a.set_xticks([1.1,1.25,1.4,1.55,1.7,1.85,2.0],['1.10','1.25','1.40','1.55','1.70','1.85','2.00'])
a.set_xlabel(r'$(1000/T)$ / K$^{-1}$');a.set_ylabel(r'$\ln\, [D\,/\,(\mathrm{cm}^2\,\mathrm{s}^{-1})]$')
a.tick_params(axis='x',top=False);a.spines['top'].set_visible(False)
u=a.secondary_xaxis('top');u.set_xticks([1000/t for t in (900,800,700,650,600,500)],labels=list(map(str,(900,800,700,650,600,500))))
u.set_xlabel('温度 T / K',labelpad=2)
for m in ('ref','chgnet','mace'):
    z=sorted((r for r in bases if r['reference']==ql and r['model']==('chgnet' if m=='ref' else m)),key=lambda r:int(r['K']))
    x=1000/np.array([float(r['K']) for r in z])
    def vec(name):return np.log(np.array([float(r[name]) for r in z]))
    y=vec('aimd' if m=='ref' else 'D')
    lo=vec('low' if m=='ref' else 'min')
    hi=vec('high' if m=='ref' else 'max')
    opts=sty(m);ls=opts.pop('ls')
    if m!='mace':
        coeff=np.polyfit(x,y,1); ea=-coeff[0]*1000*8.617333262145e-5
        assert abs(ea-float(tab(11)[0]['Ea_Qi_eV' if m=='ref' else 'Ea_chgnet_eV']))<1e-6
        a.plot(x,np.polyval(coeff,x),ls=ls,c=opts['color'],lw=.92)
    a.errorbar(x,y,yerr=np.array([y-lo,hi-y]),ls='none',capsize=2.5,capthick=.67,elinewidth=.75,**opts)
legend(f,[key('ref'),key('chgnet'),key('mace','None')],.998,handlelength=1.55,columnspacing=.96)
out(f,'图6_六个温度的扩散系数与倒温度')
