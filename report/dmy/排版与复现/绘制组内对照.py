"""从同一批 99 条记录绘制组内讨论用的关联诊断图。"""
from pathlib import Path
import csv
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt,font_manager as fm
from matplotlib.lines import Line2D
R=Path(__file__).resolve().parents[1];T=R/'复算表';A=R/'汇报补图'
A.mkdir(exist_ok=True)
def tab(n):
    with next(T.glob(f'{n:02d}_*.csv')).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
styles={'mace':('MACE','o','-',0.06,'white'),'chgnet':('CHGNet','s','--',.18,'.18'),'m3gnet':('M3GNet','^','-.',.38,'white'),'ref':('文献 AIMD','D','-',.01,'.01')}
names={n.name for n in fm.fontManager.ttflist}
cn=next(n for n in ('SimSun','Noto Serif CJK SC','STSong','Microsoft YaHei') if n in names)
en='Times New Roman' if 'Times New Roman' in names else 'DejaVu Serif'
mpl.rcParams.update({'font.family':[en,cn],'font.size':9.2,'mathtext.fontset':'stix',
'axes.labelsize':9.4,'axes.labelpad':2.4,'axes.linewidth':.68,'axes.edgecolor':'.12','text.color':'.04','axes.labelcolor':'.04','xtick.labelsize':8.65,'ytick.labelsize':8.65,'legend.fontsize':8.7,
'xtick.direction':'in','ytick.direction':'in','xtick.top':True,'ytick.right':True,'xtick.major.size':3,'ytick.major.size':3,'xtick.major.width':.65,'ytick.major.width':.65,'xtick.major.pad':2.6,'ytick.major.pad':2.6,'xtick.minor.size':1.55,'ytick.minor.size':1.55,'axes.unicode_minus':True,'legend.handlelength':2.05,'legend.handletextpad':.38,'legend.columnspacing':1.1,'legend.borderpad':.08,'legend.frameon':False,'lines.linewidth':1.03,'lines.markersize':3.9,'lines.markeredgewidth':.75,'savefig.facecolor':'white','svg.fonttype':'path','svg.hashsalt':'lgps-b925a65','pdf.fonttype':42,'ps.fonttype':42})

f,ax=plt.subplots(1,2,figsize=(6.68,2.62))
f.subplots_adjust(left=.082,right=.986,top=.793,bottom=.205,wspace=.31)
rs=tab(19);summary=tab(18)[0];assert len(rs)==99
for j,(a,pre,head,fld)in enumerate(zip(ax,('','centered_'),('(a)  合并全部轨迹','(b)  扣除各条件的组均值'),('pooled_log_Pearson','within_condition_log_Pearson'))):
    x=np.array([float(z[pre+'log_FW'])for z in rs]);y=np.array([float(z[pre+'log_Li'])for z in rs])
    cor=np.corrcoef(x,y)[0,1]
    assert abs(cor-float(summary[fld]))<1e-9
    if j:
        a.axvline(0,lw=.55,c='.62',ls='--');a.axhline(0,lw=.55,c='.62',ls='--')
    for mod in ('mace','chgnet','m3gnet'):
        name,mk,ls,col,fill=styles[mod];idx=[i for i,r in enumerate(rs)if r['model']==mod]
        a.scatter(x[idx],y[idx],marker=mk,s=17,facecolors=fill,edgecolors=str(col),label=name,linewidth=.75,zorder=4)
    a.set_title(head,pad=5,fontsize=10.3)
    a.set_xlabel('骨架 MSD 对数'+('的组内偏差' if j else ''))
    a.set_ylabel('Li MSD 对数'+('的组内偏差' if j else ''))
    a.margins(x=.07,y=.11)
    a.text(.05,.92,f'r = {cor:.3f}',va='top',transform=a.transAxes,fontsize=10.2)
f.legend(*ax[0].get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.54,1.015),ncol=3,columnspacing=1.5,fontsize=9.2,handlelength=1)
f.savefig(A/'骨架与锂位移的组内对照.pdf',metadata={'CreationDate':None})
f.savefig(A/'骨架与锂位移的组内对照.png',dpi=450)
f.savefig(A/'骨架与锂位移的组内对照.svg',metadata={'Date':None})
print('saved',len(rs),'points per panel')
