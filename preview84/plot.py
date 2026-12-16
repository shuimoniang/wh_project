import os,csv,base64,shutil
from pathlib import Path
import numpy as np, matplotlib.pyplot as plt
os.chdir(Path(__file__).resolve().parent)
R=Path('../results'); P=R/'pilot'
plt.rcParams.update({'font.family':['DejaVu Sans','Noto Sans CJK JP'],'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#abbacc','axes.grid':True,'grid.alpha':.15,'axes.axisbelow':True,'text.color':'#142e49','font.size':11,'legend.frameon':False,'pdf.fonttype':42})
colors=['#243950','#00887e','#d46b19','#8352ba'];names=['AIMD','MACE','CHGNet','M3GNet'];mods=['mace','chgnet','m3gnet']
html='<meta charset=utf-8><title>锂扩散 · 84 条轨迹预览</title><style>body{background:#edf2f6;margin:2% auto;max-width:1150px}img{width:100%;margin-bottom:22px}</style>'
def start(n,title,note,k=1):
 global fig,ax
 fig,a=plt.subplots(1,k,figsize=(12,5.6),squeeze=False);ax=a[0]
 fig.subplots_adjust(left=.085,right=.965,bottom=.16,top=.695,wspace=.32)
 fig.text(.055,.92,f'0{n}   /   09      SOLID ELECTROLYTES     •     阶段预览    /    84 条主轨迹',color='#00887e',weight='bold')
 fig.text(.055,.827,title,size=20,weight='bold');fig.text(.055,.77,note,size=10)
 return ax
def end(i):
 global html
 p=Path(f'{i}.png');fig.savefig(p,dpi=155);plt.close(fig)
 html+='<img src="data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode()+'">'
def read(p):return np.loadtxt(p,delimiter=',',skiprows=1)
def save(n,h,x):np.savetxt(n+'.csv',x,delimiter=',',header=h,comments='',fmt='%s')
def pilot(m,t):return P/f'crysf_lgps_650K_{m}_1729_matched_{t}ps'
rdf=[read(pilot(m,'9p99')/(kind+'_rdf.csv')) for m,kind in [('m3gnet','aimd'),('chgnet','model'),('m3gnet','model')]]
pairs=['Li–S','P–S','Ge–S'];ids=[0,2,3]
start(1,'局部结构  /  主峰位置接近，峰高有差异','CrySF LGPS   ·   650 K   ·   9.99 ps   ·   各 34 帧   ·   分箱 0.05 Å   ·   此窗口没有 MACE 配对数据',3)
for j,a in enumerate(ax):
 for i,d in zip(ids,rdf):a.plot(d[:,0],d[:,j+2],color=colors[i],label=names[i])
 a.set(xlabel='距离 (Å)',ylabel='g(r)',title=pairs[j],xlim=(1.4,4))
ax[0].legend();end(1)
start(3,'短时动力学  /  M3GNet 的骨架位移也偏大','CrySF LGPS   ·   650 K   ·   统一取 3.99 ps，展示前 1.95 ps 延迟   ·   虚线标出 1.20 ps   ·   不据此推断长期扩散',2)
series=[]
for i,m in enumerate(['mace']+mods):
 d=read(pilot(m,'3p99')/'matched_msd.csv');d=d[d[:,0]<=1.951];x=d[:,0]
 for a,k,title in zip(ax,[2,6],['Li','非锂骨架']):
  y=d[:,k+6*bool(i)];series.append(y);a.plot(x,y,color=colors[i],label=names[i]);a.set(title=title,xlabel='延迟 (ps)',ylabel='MSD (Å²)')
for a in ax:a.axvline(1.2,color='gray',ls=':')
ax[0].legend();save('short','ps,'+','.join(m+'_'+k for m in names for k in ['Li','frame']),np.array([x]+series).T);end(3)
shutil.copy(R/'recheck/combined84/current/tables/benchmark_errors.csv','errors.csv')
rows=list(csv.DictReader(open('errors.csv')))
def values(r):
 return [float(r[k+'_cm2_s'])*1e5 for k in ['reference_D','D_geomean','D_min','D_max','reference_display_low','reference_display_high']]
a,=start(4,'扩散系数  /  8 组入选结果均高于文献参考','圆点为 LGPS，菱形为 β-Li₃PS₄ 598 K   ·   横线为参考范围，竖线为种子极差   ·   M3GNet 因结构风险未入选')
for f in [1,2,5,10]:
 x=np.array([.36,3.4]);a.plot(x,x*f,ls='--',color='#9eafba');a.text(.37,.39*f,str(f)+'×')
for r in rows:
 x,y,l,h,u,v=values(r);i=1+mods.index(r['model']);b=r['reference_id']=='qi_zig2'
 a.errorbar(x,y,xerr=[[x-u],[v-x]],yerr=[[y-l],[h-y]],fmt='o' if b else 'D',color=colors[i],capsize=3)
 a.annotate(names[i]+' '+r['temperature_K'],(x,y),(6,6),textcoords='offset points',fontsize=9)
a.set(xscale='log',yscale='log',xlabel='文献 AIMD D (10⁻⁵ cm²/s)',ylabel='模型 D (10⁻⁵ cm²/s)',ylim=(.32,22),xlim=(.35,3.7));end(4)
a,=start(5,'温度趋势  /  共同温点不足，暂不比较激活能','LGPS Zig_2   ·   连线仅引导视线   ·   参考误差棒为读图范围，模型为种子极差   ·   仅 700、800 K 有两势成组结果')
for i,m in enumerate(['chgnet','mace','chgnet']):
 rr=[r for r in rows if r['model']==m and r['reference_id']=='qi_zig2'];t=np.array([int(r['temperature_K']) for r in rr]);x,y,l,h,u,v=np.log(np.array(list(map(values,rr))).T*1e-5)
 if not i:y,l,h=x,u,v
 a.errorbar(1000/t,y,yerr=[y-l,h-y],fmt='o-',color=colors[i],label=names[i],capsize=4)
a.set(xticks=1000/t,xlabel='1000 / T (K⁻¹)',ylabel='ln [D / (cm²/s)]');a.legend();end(5)
start(6,'计算效率  /  最快的势未通过结构检查','LGPS 700 K   ·   左图为 50 原子同 CPU 单核、2 fs 相对 VASP 的计时   ·   右图为 Zig_2 成组扩散误差   ·   两项独立评测',2)
for a,vals,t in zip(ax,[[26.05,46.71,240.76],[104.2,343.0,0]],['相对加速倍数','扩散系数相对偏差 (%)']):
 a.barh(names[1:],vals,color=colors[1:],height=.5);a.set(xlim=(0,max(vals)*1.35),xlabel=t);a.invert_yaxis()
 for j,v in enumerate(vals):a.text(v+max(vals)*.03,j,str(v) if v else '结构告警，未评级',va='center')
end(6)
start(7,'近邻分布  /  三类原子对的主峰均低于 AIMD','CrySF LGPS   ·   650 K   ·   9.99 ps   ·   柱上标注峰位 (Å)   ·   仅作短时描述，峰宽与配位数待复核',3)
stats=[]
for j,a in enumerate(ax):
 for k,(i,d) in enumerate(zip(ids,rdf)):
  y=d[:,j+2];r=d[y.argmax(),0];h=y.max();a.bar(k,h,color=colors[i],width=.6);a.text(k,h*1.02,f'{r:.3f}',ha='center')
  stats.append([pairs[j],names[i],r,h,np.sqrt(np.mean((y-rdf[0][:,j+2])**2))])
 a.set(title=pairs[j],xticks=range(3),xticklabels=[names[i] for i in ids],ylabel='峰高 g(r)',ylim=(0,rdf[0][:,j+2].max()*1.2))
save('peaks','pair,model,r_A,height,rmse',stats);end(7)
seeds=[1729,2718,3141];data={};table=[];checks=[]
ref={r['run']:float(r['total_A2']) for r in csv.DictReader(open(R/'direct_msd_check.csv')) if float(r['lag_ps'])==5}
for m in mods:
 for seed in seeds:
  d=np.load(f'{m}_{seed}.npz');s=d['s'];x=d['lag'];v=np.array([d['ms'][:,s==el].mean(1) for el in ['Li','S','P','Ge']]+[d['ms'][:,s!='Li'].mean(1)])
  data[m,seed]=v,d['g'];table.extend([[m,seed,t,*row] for t,row in zip(x,v.T)])
  key=f'qi_zig2_700K_{m}_{seed}'
  if key in ref:checks.append([key,abs(v[0,8]-ref[key])])
save('checks','run,absolute_error_A2',checks);assert max(e for _,e in checks)<1e-8
save('elements','model,seed,lag_ps,Li,S,P,Ge,framework',table)
start(2,'分元素运动  /  MACE 的非锂元素位移较小','LGPS Zig_2   ·   700 K   ·   前 100 ps 生产段，多时间原点、骨架质心校正   ·   三个种子的中位数，纵轴对数刻度',3)
for a,m,n in zip(ax,mods,names[1:]):
 for y,c,el in zip(np.median([data[m,k][0] for k in seeds],axis=0),colors,['Li','S','P','Ge']):a.plot(x,y,color=c,label=el)
 a.set(title=n,xlabel='延迟 (ps)',ylabel='MSD (Å²)',yscale='log',ylim=(.003,300))
ax[0].legend(ncol=2,loc='lower right');end(2)
a,=start(8,'骨架运动  /  同一模型的不同种子也会分离','LGPS Zig_2   ·   700 K   ·   前 100 ps 生产段，固定 25 ps 延迟   ·   每点一条轨迹，标注种子   ·   包含结构告警，仅描述关联')
for i,m in enumerate(mods,1):
 for j,k in enumerate(seeds):
  v=data[m,k][0];u,y=v[-1,-1],v[0,-1];a.scatter(u,y,color=colors[i],s=55,label=names[i] if not j else None)
  a.annotate(str(k),(u,y),[(6,-10),(-36,1),(5,5)][j],textcoords='offset points',size=9)
a.set(xscale='log',xlabel='非锂骨架 MSD (Å²)',ylabel='Li MSD (Å²)',xlim=(.2,40));a.legend();end(8)
start(9,'Li–S 局部结构  /  随生产时间追踪近邻分布','LGPS Zig_2   ·   700 K   ·   种子 1729   ·   每 0.1 ps 取一帧，按 10 ps 分段   ·   统一色标，单种子示例',3)
for a,m,n in zip(ax,mods,names[1:]):
 g=data[m,1729][1];im=a.imshow(g[:,32:72],extent=(1.6,3.6,0,100),origin='lower',aspect='auto',vmin=0,vmax=5,cmap='viridis');a.grid(False);a.set(title=n,xlabel='Li–S 距离 (Å)',ylabel='生产时间 (ps)')
fig.colorbar(im,ax=list(ax),label='g(r)',fraction=.025);end(9)
from PIL import Image
imgs=[Image.open(f'{i}.png').convert('RGB') for i in range(1,10)]
imgs[0].save('atlas.pdf',save_all=True,append_images=imgs[1:],resolution=155,quality=95)
Path('index.html').write_text(html.split('<img')[0]+''.join('<img src="data:image/png;base64,'+base64.b64encode(Path(f'{i}.png').read_bytes()).decode()+'">' for i in range(1,10)))
