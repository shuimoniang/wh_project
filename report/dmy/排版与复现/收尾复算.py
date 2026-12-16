"""从固定提交的已发布 CSV 复核。所有 D 为 cm²/s，活化能为 eV，时长单位 ps。
仅依赖 numpy。无网络、无分子动力学计算。输出只写入同一份交付下的复算表。
"""
from collections import defaultdict,Counter
from pathlib import Path
from statistics import geometric_mean as gm, median
from itertools import product
import csv,math,json,hashlib
import numpy as np

X=Path(__file__).resolve().parents[1]
V=X/'原表_b925a65'
T=X/'复算表'
T.mkdir(exist_ok=True)
meta=json.loads((V/'来源与校验.json').read_text(encoding='utf-8-sig'))
assert meta['commit']=='b925a6563211785df26e16aa9d749fd746133afc'
for p,info in meta['files'].items():
    b=(V/p).read_bytes()
    assert len(b)==info['bytes'] and hashlib.sha256(b).hexdigest()==info['sha256'],p
    assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==info['blob_sha1'],p
for line in (V/'results/stage90/SHA256SUMS').read_text().splitlines():
    sha,p=line.split()
    assert hashlib.sha256((V/'results/stage90'/Path(p).name).read_bytes()).hexdigest()==sha,p
def read(p):
    with (V/(p+'.csv')).open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def save(name,rows):
    assert rows
    with (T/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def unique(rows,k):
    d={i[k]:i for i in rows};assert len(d)==len(rows);return d
def same(x,y):
    assert math.isclose(float(x),float(y),rel_tol=1e-8,abs_tol=1e-15),(x,y)
def groupby(a,key):
    d=defaultdict(list)
    for r in a:d[key(r)].append(r)
    return d
def key(r):return r['reference_id'],int(r['temperature_K']),r['model']
def pass1(r):return r['status']=='released_per_seed'
def flag(r):return r['structural_risk']=='True'
def D(r):return float(r['D_cm2_s'])
def accepted(data):
    chosen={}
    for k,rows in groupby([r for r in data if pass1(r)],key).items():
        ds=[D(r) for r in rows]
        assert min(ds)>0 and len({r['seed'] for r in rows})==len(rows) and not any(flag(r) for r in rows)
        if len(rows)>=2 and max(ds)/min(ds)<=1.5:chosen[k]=sorted(rows,key=lambda r:r['seed'])
    return chosen
def verify(grouped,bench):
    ref={key(r):r for r in bench}
    assert set(grouped)==set(ref),(set(grouped)-set(ref),set(ref)-set(grouped))
    for k,rows in grouped.items():
        a=ref[k];ds=[D(r) for r in rows]
        assert '/'.join(i['seed'] for i in rows)==a['seeds']
        same(gm(ds),a['D_geomean_cm2_s']);same(min(ds),a['D_min_cm2_s']);same(max(ds),a['D_max_cm2_s'])
        same(gm(ds)/float(a['reference_D_cm2_s'])-1,a['relative_error'])
L='results/stage90/';Z='results/recheck/zig650/current/';H='results/post_physics/'
B='results/recheck/batch90/tables/';R='results/recheck/rebuild67/direction/'
main=read(L+'diffusion_results');extra=read(Z+'tables/diffusion_results')
runs=main+extra;byid=unique(runs,'run_id')
index=unique(read(H+'index'),'id')
inv=unique(read(L+'experiment_manifest')+read(Z+'inventory'),'run_id')
assert len(main)==90 and len(extra)==9 and set(index)==set(inv)==set(byid)
for u,r in byid.items():
    a=inv[u];i=index[u]
    assert a['stage']=='production_candidate' and a['state']=='target_reached_pending_qc'
    assert a['checkpoint_steps']==a['target_total_steps'] and key(r)==key(a)
    assert (a['seed'],a['structure'])==(r['seed'],i['structure']) and i['seed']==r['seed']
    assert (i['reference'],int(i['K']),i['model'])==key(r)
    assert (i['risk'],i['status'])==(r['structural_risk'],r['status'])
    same((float(a['target_total_steps'])-float(a['equilibration_steps']))*float(a['step_fs'])/1000,i['duration_ps'])
bench=read(L+'benchmark_errors')+read(Z+'tables/benchmark_errors')
members=accepted(runs);verify(members,bench)
picked={i['run_id'] for rs in members.values() for i in rs}
ex=unique(read(H+'excluded'),'id')
assert set(ex)==set(index)-picked
for u,r in ex.items():assert (r['status'],r['risk'])==(index[u]['status'],index[u]['risk'])
refrows=read(H+'accuracy');refs={(i['reference'],int(i['K']),i['model']):i for i in refrows}
assert len(refrows)==len(refs)==len(members) and set(refs)==set(members)
for a in bench:
    i=refs[key(a)];assert i['seeds']==a['seeds']
    for col,cc in [('min','D_min_cm2_s'),('max','D_max_cm2_s'),('D','D_geomean_cm2_s'),('aimd','reference_D_cm2_s'),('low','reference_display_low_cm2_s'),('high','reference_display_high_cm2_s'),('log10_error','log10_error')]:same(i[col],a[cc])
coverage=[]
for tag,source in [('main90',main),('zig650',extra),('all',runs),('LGPS',[i for i in runs if key(i)[0]=='qi_zig2']),('beta',[i for i in runs if key(i)[0]=='prx_li3ps4'])]:
    for m in ['all','mace','chgnet','m3gnet']:
        rr=[i for i in source if m in ('all',i['model'])]
        counts=Counter('risk' if flag(i) else 'other_fail' if not pass1(i) else 'used' if i['run_id'] in picked else 'single' for i in rr)
        coverage.append(dict(scope=tag,model=m,N=len(rr),risk=counts['risk'],other_fail=counts['other_fail'],pass1=sum(map(pass1,rr)),single_only=counts['single'],used=counts['used'],groups=len(accepted(rr)),ps200=sum(float(index[i['run_id']]['duration_ps'])==200 for i in rr)))
save('01_入选与排除',coverage)
out=[]
for k,rs in sorted(members.items(),key=lambda i:(i[0][0]!='qi_zig2',i[0][1],i[0][2]!='mace')):
    a=refs[k];ds=[D(i) for i in rs];d=gm(ds);d0=float(a['aimd'])
    out.append(dict(**a,ratio=d/d0,signed_pct=100*(d/d0-1),seed_spread=max(ds)/min(ds),min_seed_over_ref_high=min(ds)/float(a['high']),max_seed_over_ref_low=max(ds)/float(a['low']),ps='/'.join(str(int(float(index[i['run_id']]['duration_ps']))) for i in rs)))
save('02_同温十组比较',out)
baseline=read(B+'diffusion_results');base=unique(baseline,'run_id')
assert set(base)=={i['run_id'] for i in main}
before=accepted(baseline);verify(before,read(B+'benchmark_errors'))
changes=[]
for i in main:
    u=i['run_id'];a=base[u];k=key(i)
    if float(i['production_ps'])==100:
        assert (a['status'],a['structural_risk'])==(i['status'],i['structural_risk'])
        if pass1(i):same(D(i),D(a))
    else:
        changes.append(dict(id=u,status100=a['status'],status200=i['status'],risk100=a['structural_risk'],risk200=i['structural_risk'],group100='/'.join(r['seed'] for r in before.get(k,[])),group200='/'.join(r['seed'] for r in members.get(k,[])),D100=a['D_cm2_s'],D200=i['D_cm2_s']))
save('03_延长前后同条记录',changes)
pair=unique(read(H+'paired'),'id')
assert set(pair)==set(index)
bycriterion=[]
for u,r in pair.items():
    low=float(r['coherence'])<.35;swap=float(r['exchange_ps'])>=.5
    assert (low or swap)==(r['risk']=='True')
    assert r['risk']==(base[u] if u in base else byid[u])['structural_risk']
    bycriterion.append(dict(**r,low=int(low),swap=int(swap),flag_final=index[u]['risk']))
save('04_首百皮秒结构判据',bycriterion)
abl=[]
for (material,m),rs in [('all|all'.split('|'),bycriterion),*sorted(groupby(bycriterion,lambda r:(r['reference'],r['model'])).items())]:
    counts=Counter((r['low'],r['swap']) for r in rs)
    abl.append(dict(material=material,model=m,N=len(rs),neither=counts[0,0],both=counts[1,1],coherence_only=counts[1,0],exchange_only=counts[0,1],either=len(rs)-counts[0,0],if_drop_coherence_missed=counts[1,0],if_drop_exchange_missed=counts[0,1]))
save('05_结构判据消融',abl)
print('Main before/after; all',sum(map(pass1,baseline)),len(before),coverage[0],coverage[8])
print('Initial 100ps',abl[0],sorted(u for u in index if pair[u]['risk']!=index[u]['risk']))
print('Min single D over reference high', min(r['min_seed_over_ref_high'] for r in out))
# 三种相同成员设置。650 K 原本为 100 ps、10–25 ps，三种设置均保持不变。
Q='qi_zig2'
modes=('protocol','fixed','first100')
temps=(650,700,800);models=('mace','chgnet')
qb=unique(read('data/qi_zig2_digitization'),'temperature_K')
def dig(y):return 10**(-4-2*(float(y)-785)/183)
def qi(t,col='marker_y_px'):return dig(qb[str(t)][col])
for (a,t,m),r in refs.items():
    if a==Q:
        same(qi(t),r['aimd']);same(qi(t)*10**(-4/183),r['low']);same(qi(t)*10**(4/183),r['high'])
directions=unique(read('results/recheck/zig650/mechanism90/directions'),'run_id')
assert set(directions)=={i['run_id'] for t,m in product(temps,models) for i in members[Q,t,m]}
variants={(r['run'],r['mode']):r for r in read(R+'direction')}
assert len(variants)==33
fixed=[];paired=[];fits=[];means=[];changes_D=[]
kB=8.617333262145e-5
def ea(ts,ds):
    return -1000*kB*np.polyfit(1000/np.array(ts),np.log(ds),1)[0]
def ref_limits(ts):
    values=[ea(ts,[qi(t)*10**(-2*i/183) for i,t in zip(offsets,ts)]) for offsets in product((-2,2),repeat=len(ts))]
    return min(values),max(values)
official={r['model']:r for r in read('results/recheck/zig650/comparison90') if r['Ea_eV']}
for mode in modes:
    z={}
    for u,r in directions.items():
        t=int(r['T_K']);m=r['model'];seed=byid[u]['seed']
        same(r['D'],D(byid[u]));same(r['production_ps'],index[u]['duration_ps'])
        v=r if t==650 else variants[u,mode]
        ps=100 if t==650 or mode=='first100' else 200
        lo,hi=(20,50) if t!=650 and mode=='protocol' else (10,25)
        if t!=650:
            assert (int(v['ps']),float(v['low']),float(v['high']))==(ps,lo,hi)
            if mode=='protocol':
                for k in ['D','Dc','Dperp','alpha_c','alpha_perp']:same(v[k],r[k])
        d,c,p=(float(v[k]) for k in ('D','Dc','Dperp'))
        same(d,(c+2*p)/3);same(c/p,v['ratio'])
        rc=c/qi(t,'D_c_marker_y_px');rp=p/qi(t,'D_ab_marker_y_px')
        item=dict(mode=mode,id=u,K=t,model=m,seed=seed,ps=ps,low=lo,high=hi,D=d,Dc=c,Dperp=p,anisotropy=c/p,R=d/qi(t),Rc=rc,Rperp=rp,Rperp_over_Rc=rp/rc,min_over_2px=rp/rc*10**(-8/183),alpha_c=float(v['alpha_c']),alpha_perp=float(v['alpha_perp']))
        z[t,m,seed]=item;fixed.append(item)
    for t in temps:
        for m in models:
            rs=[r for r in z.values() if r['model']==m and r['K']==t]
            means.append(dict(mode=mode,K=t,model=m,n=len(rs),D=gm(r['D'] for r in rs),R=gm(r['R'] for r in rs),Rc=gm(r['Rc'] for r in rs),Rperp=gm(r['Rperp'] for r in rs),anis_min=min(r['anisotropy'] for r in rs),anis_max=max(r['anisotropy'] for r in rs)))
        common=sorted({s for k,m,s in z if k==t and m=='mace'} & {s for k,m,s in z if k==t and m=='chgnet'})
        for s in common:
            a,b=z[t,'chgnet',s],z[t,'mace',s]
            delta=a['D']-b['D'];dc=(a['Dc']-b['Dc'])/3;dp=2*(a['Dperp']-b['Dperp'])/3
            same(delta,dc+dp)
            paired.append(dict(mode=mode,K=t,seed=s,chgnet=a['D'],mace=b['D'],delta=delta,axis_part=dc,plane_part=dp,plane_share=dp/delta,plane_larger=int(dp>dc),plane_larger_abs=int(abs(dp)>abs(dc)),per_axis_larger_abs=int(abs(dp/2)>abs(dc))))
    for m in models:
        byT=[[r['D'] for r in z.values() if r['model']==m and r['K']==t] for t in temps]
        vals=[ea(temps,ds) for ds in product(*byT)]
        e=ea(temps,[gm(v) for v in byT])
        e0=ea(temps,[qi(t) for t in temps])
        low,high=ref_limits(temps)
        if mode=='protocol':
            row=official[m]
            for val,col in [(e,'Ea_eV'),(e0,'reference_Ea_eV'),(min(vals),'seed_combination_Ea_min_eV'),(max(vals),'seed_combination_Ea_max_eV'),(low,'reference_display_low_eV'),(high,'reference_display_high_eV')]:same(val,row[col])
        fits.append(dict(mode=mode,model=m,Ea_eV=e,reference_eV=e0,delta_eV=e-e0,seed_combinations=len(vals),seed_min=min(vals),seed_max=max(vals),ref_min=low,ref_max=high,delta_min=min(vals)-high,delta_max=max(vals)-low,residual_df=1))
    pairs=[r for r in paired if r['mode']==mode]
    assert len(pairs)==7
    print(mode,[(r['model'],round(r['Ea_eV'],5)) for r in fits if r['mode']==mode],
          'pair delta+, abs plane larger, share ratio of sums, min directional ratio at endpoints:',
          sum(r['delta']>0 for r in pairs),sum(r['plane_larger_abs'] for r in pairs),round(sum(r['plane_part'] for r in pairs)/sum(r['delta'] for r in pairs),4),round(min(r['min_over_2px'] for r in z.values()),4))
for u,rs in groupby(fixed,lambda r:r['id']).items():
    a,b,c=[r['D'] for r in rs];assert [r['mode'] for r in rs]==list(modes)
    changes_D.append(dict(id=u,protocol=a,fixed=b,first100=c,window_pct=100*(b/a-1),length_pct=100*(c/b-1)))
save('06_固定成员三种设置',fixed);save('07_同种子方向分解',paired);save('08_三温候选活化能',fits)
save('09_分向与总扩散组均值',means);save('10_拟合窗与时长分步变动',changes_D)
# 以 CHGNet 所有合格温度补充逐点剔除。与两势共有的三温结果分开。
temps6=sorted(t for a,t,m in members if a==Q and m=='chgnet')
assert temps6==[500,600,650,700,800,900]
def sim(t):return gm(D(r) for r in members[Q,t,'chgnet'])
loo=[]
for omit in [None]+temps6:
    ts=[t for t in temps6 if t!=omit]
    e=ea(ts,[sim(t) for t in ts]);e0=ea(ts,[qi(t) for t in ts])
    loo.append(dict(omitted_K=omit or 'none',K='/'.join(map(str,ts)),Ea_chgnet_eV=e,Ea_Qi_eV=e0,delta_eV=e-e0,residual_df=len(ts)-2))
save('11_CHGNet逐温剔除',loo)
print('CHGNet with 6 temperatures, leave-one-out',loo[0],min(r['Ea_chgnet_eV'] for r in loo[1:]),max(r['Ea_chgnet_eV'] for r in loo[1:]))
# 650 K 先按原五温设定计算。文献值预先可见。其余轮换留温属于事后检查。
def validate(target,offsets=(0,)*6):
    train=[t for t in temps6 if t!=target]
    ref={t:qi(t)*10**(-2*i/183) for t,i in zip(temps6,offsets)}
    q=np.array([ref[t] for t in train]);s=np.array([sim(t) for t in train])
    def fit(y):return float(np.exp(np.polyval(np.polyfit(1000/np.array(train),np.log(y),1),1000/target)))
    divisor=gm(s/q);mult=fit(q/s)
    pred={'raw':sim(target),'factor':sim(target)/divisor,'temperature':sim(target)*mult,'reference_only':fit(q)}
    record=dict(held_out_K=target,train_K='/'.join(map(str,train)),target=ref[target],divisor=divisor,multiplier=mult)
    for method,d in pred.items():
        record[method]=d;record[method+'_pct']=100*(d/ref[target]-1)
    record['factor_minus_ref_abs_pp']=abs(record['factor_pct'])-abs(record['reference_only_pct'])
    return record
hold=[validate(t) for t in [650,500,600,700,800,900]]
check650=hold[0]
same(check650['divisor'],5.021750703940615);same(check650['multiplier'],.19281548341)
save('12_六温轮流留出',hold)
# 只扰动目标值，保持原预测不变。另枚举六个读图点所有高低端点，逐个重算五温参数。
endpoint=[]
for offsets in [(0,0,p,0,0,0) for p in (-2,0,2)]+list(product((-2,2),repeat=6)):
    d=validate(650,offsets)
    endpoint.append(dict(offsets_px_500_to_900='/'.join(map(str,offsets)),**d))
save('13_读图范围对650K的影响',endpoint)
print('650 nominal',[(k,round(v,4))for k,v in check650.items()if k.endswith('_pct')])
print('650 fixed calibration, low/nominal/high y', [(round(i['factor_pct'],2),round(i['reference_only_pct'],2)) for i in endpoint[:3]])
print('64 perturbations (not probabilities)',min(d['factor_minus_ref_abs_pp'] for d in endpoint[3:]),max(d['factor_minus_ref_abs_pp'] for d in endpoint[3:]),sum(d['factor_minus_ref_abs_pp']<0 for d in endpoint[3:]))
diagnostic=[]
for method in ('raw','factor','temperature','reference_only'):
    err=np.array([r[method+'_pct'] for r in hold])
    diagnostic.append(dict(method=method,n_K=len(err),MAPE_pct=np.mean(abs(err)),median_abs_pct=median(abs(err)),max_abs_pct=max(abs(err)),MAE_log10=np.mean(abs(np.log10(1+err/100))),wins_vs_ref=sum(abs(r[method+'_pct'])<abs(r['reference_only_pct']) for r in hold)))
save('14_六温轮流留出摘要',diagnostic)
print('Descriptive MAPE over temperatures',[(r['method'],round(r['MAPE_pct'],2),int(r['wins_vs_ref'])) for r in diagnostic])
# 对照局部配位、早期相干度、同条件短测与各元素 MSD。
peaks=read(H+'peaks');metrics=[]
for (element,source),rs in groupby(peaks,lambda r:(r['element'],r['source'])).items():
    nominal,=[r for r in rs if float(r['bin_A'])==.05]
    vals=[float(r['FWHM_A']) for r in rs if r['FWHM_A']]
    metrics.append(dict(**nominal,width_min=min(vals) if vals else '',width_max=max(vals) if vals else ''))
save('15_局部结构与分箱',metrics)
order=read(H+'order')
print('CrySF early-time median',[(src,median(float(i['coherence']) for i in rs)) for src,rs in groupby(order,lambda r:r['source']).items()])
runtime=read(L+'runtime');speed=read(H+'speed')
cpu=unique([r for r in runtime if r['scope']=='matched_CPU'],'model')
assert {(a['hardware'],a['step_fs'],a['cpu_count'],a['temperature_K'],a['atoms']) for a in cpu.values()}=={('Intel Xeon Gold 6430','2','1','700','50')}
timings=[]
for r in speed:
    m=r['model'];c=cpu[m]
    same(float(cpu['vasp']['median_s_per_step'])/float(c['median_s_per_step']),r['CPU_ratio'])
    for t,name in [(700,'GPU_Qi700_ps_h'),(648,'GPU_beta648_ps_h')]:
        y,=[v for v in runtime if v['scope']=='GPU_scheduling' and v['model']==m and v['temperature_K']==str(t)]
        assert y['step_fs']=='1' and '4090' in y['hardware'];same(y['ps_per_hour'],r[name])
    timings.append(dict(**r,median_s_step=c['median_s_per_step'],vasp_median_s_step=cpu['vasp']['median_s_per_step']))
save('16_同机速度与显卡吞吐',timings)
matrix=[]
for (mat,t,m),rs in sorted(groupby(runs,key).items()):
    assert {r['seed'] for r in rs}=={'1729','2718','3141'}
    matrix.append(dict(reference=mat,K=t,model=m,total=len(rs),risk=sum(map(flag,rs)),passed=sum(map(pass1,rs)),used=len(members.get((mat,t,m),[])),seeds='/'.join(r['seed'] for r in members.get((mat,t,m),[])),durations='/'.join(str(int(float(index[r['run_id']]['duration_ps']))) for r in sorted(rs,key=lambda r:r['seed']))))
save('17_材料温度模型矩阵',matrix)
assert len(matrix)==33 and len(fixed)==48 and len(ex)==72 and len(picked)==27
# 补充诊断：10 ps 延迟的两个 MSD 先取自然对数，再在同一条件内分别减去均值。
# 每个条件有三个独立种子，重复时间原点不当作独立样本。逐条件剔除仅用于查看敏感性。
def mv(r):
    return math.log(float(r['framework_A2'])),math.log(float(r['Li_A2']))
def cond(r):return r['reference'],r['K'],r['model']
def association(rows,within):
    vec=[]
    for group in groupby(rows,cond if within else lambda r:0).values():
        x=np.array([mv(r) for r in group])
        vec.extend(x-x.mean(axis=0))
    return float(np.corrcoef(np.array(vec).T)[0,1])
corr=[];residual=[]
for label in ('all','qi_zig2','prx_li3ps4','mace','chgnet','m3gnet'):
    rows=[r for r in pair.values() if label in ('all',r['reference'],r['model'])]
    groups=groupby(rows,cond)
    assert all(len(v)==3 and {i['seed'] for i in v}=={'1729','2718','3141'} for v in groups.values())
    shifts=[association([r for r in rows if cond(r)!=k],True)for k in groups]
    corr.append(dict(subset=label,n=len(rows),n_conditions=len(groups),pooled_log_Pearson=association(rows,False),within_condition_log_Pearson=association(rows,True),within_leave_condition_min=min(shifts),within_leave_condition_max=max(shifts)))
    if label=='all':
        for k,rs in groups.items():
            avg=np.mean([mv(r) for r in rs],axis=0)
            for r in rs:
                x,y=mv(r);residual.append(dict(id=r['id'],reference=r['reference'],K=r['K'],model=r['model'],seed=r['seed'],log_FW=x,log_Li=y,centered_log_FW=x-avg[0],centered_log_Li=y-avg[1]))
save('18_骨架与锂位移的组内相关',corr);save('19_同条件三种子中心化明细',residual)
print('10 ps log-MSD correlations and sensitivity',corr[0])
# 逐组枚举文献方向读图与总量读图不一致的量级，不把方向和总量当作精确恒等的基准。
digit=[]
for t in temps6:
    c=qi(t,'D_c_marker_y_px');p=qi(t,'D_ab_marker_y_px');total=qi(t);rebuilt=(c+2*p)/3
    digit.append(dict(K=t,reference_total=total,reference_c=c,reference_ab=p,from_directions=rebuilt,difference_pct=100*(rebuilt/total-1)))
save('20_文献分向与总量读图一致性',digit)
print('Reconstructed reference minus total, percent',[(r['K'],round(r['difference_pct'],3))for r in digit])
print('All cross-checks passed.',len(meta['files']),'source files;',len(matrix),'conditions;',len(picked),'retained for comparison.')
