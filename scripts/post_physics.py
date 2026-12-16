"""CPU-only, run with python -m scripts.post_physics from project-work."""
import csv,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .analyze_transport import read_positions
from .match_aimd import check_structure
from .production_local import sample

out=Path("results/post_physics")
out.mkdir(exist_ok=True)
base=Path("results/stage90")
extra=Path("results/recheck/zig650/current/tables")
pilot=Path("results/pilot")
models=["mace","chgnet","m3gnet"]
names=["aimd",*models]
C=dict(zip(names,["#162e45","#008678","#c35b14","#8242ac"]))
plt.rcParams.update({"svg.hashsalt":"physics","axes.spines.top":False,"axes.spines.right":False,
 "axes.grid":True,"grid.alpha":.18,"font.size":10,"axes.axisbelow":True})
def save(n):
    plt.savefig(out/f"fig{n}.svg",metadata={"Date":None},bbox_inches="tight")
    plt.close()
def read(p):
    with p.open() as f:return list(csv.DictReader(f))
def js(p):return json.loads(p.read_text())
def table(name,cols,rows):
    with (out/(name+".csv")).open("w") as f:
        w=csv.writer(f);w.writerow(cols.split());w.writerows(rows)
def direct(x,a,k):
    d=x[k:]-x[:-k]
    fw=a.numbers!=3
    d-=np.average(d[:,fw],axis=1,weights=a.get_masses()[fw])[:,None]
    sq=(d*d).sum(2)
    return {s:sq[:,fw if s=="framework" else a.numbers==z].mean()
            for s,z in zip(["Li","framework","S","P","Ge"],[3,0,16,15,32]) if not z or z in a.numbers}

def inputs():
    paths={"aimd":Path("data/reference/crysf_lgps_650K/XDATCAR")}
    ref,x=read_positions(paths["aimd"],"continuous",667)
    L=ref.cell.lengths()
    np.testing.assert_allclose(ref.cell.array,np.diag(L))
    u=np.diff(x,axis=0)/L
    xyz={"aimd":np.concatenate([x[:1],x[:1]+np.cumsum((u-np.rint(u))*L,axis=0)])[::2]}
    for m in models:
        p=pilot/f"crysf_lgps_650K_{m}_1729"
        paths[m]=p
        meta=js(p/"run.json")
        assert (meta["coordinate_mode"],meta["step_fs"]*meta["stride"],meta["temperature_K"],meta["seed"])==("continuous",10,650,1729)
        a,y=read_positions(p,"continuous",600 if m=="mace" else 1200)
        check_structure(ref,a)
        xyz[m]=y[200::3]
        if m=="m3gnet":xyz["early"]=y[:1000:3]
    return paths,ref,xyz

def motion(paths,a,xyz):
    idx=[]; curves=[];audit=[];elem=[]
    fig,axes=plt.subplots(2,2,figsize=(11,6),layout="constrained")
    for i,n in enumerate([134,334]):
        d=round((n-1)*.03,2)
        for m in names:
            if len(xyz[m])<n:continue
            folder=Path(str(paths["chgnet" if m=="aimd" else m])+f"_matched_{d:.2f}ps".replace(".","p"))
            info=js(folder/"matched_transport.json")
            assert [info[k] for k in ["matched_frame_count","shared_frame_spacing_fs","aimd_skip_ps","model_skip_ps"]]==[n,30,0,2]
            raw=np.genfromtxt(folder/"matched_msd.csv",delimiter=",",names=True)
            np.testing.assert_array_equal(raw["time_origins"],np.arange(n,0,-1))
            np.testing.assert_allclose(raw["lag_ps"],np.arange(n)*.03)
            idx.append(["CrySF",650,m,"unknown" if m=="aimd" else 1729,0 if m=="aimd" else 2,30,n,d,paths[m],folder,"pilot"])
            vals=[direct(xyz[m][:n],a,k) for k in range(1,n//3+1) if 3*k<n]
            lag=np.arange(1,len(vals)+1)*.03
            if not i:
                elem.extend(["CrySF",m,t,n-k,*v.values()] for k,(t,v) in enumerate(zip(lag,vals),1))
            for j,key in enumerate(["Li","framework"]):
                ax=axes[i,j]
                suff="_"+key.lower()+"_msd_A2"
                y=raw[("aimd" if m=="aimd" else "model")+suff][1:len(vals)+1]
                r=raw["aimd"+suff][1:len(vals)+1]
                if m!="aimd":np.testing.assert_allclose(r,refs[j])
                if m=="aimd":
                    if j==0:refs=[]
                    refs.append(y)
                v=np.array([row[key] for row in vals])
                np.testing.assert_allclose(y,v,atol=1e-9,rtol=0)
                lo,hi=info["fits"]["li_msd_A2"]["aimd"]["lag_ps"]
                mask=(lag>=lo-1e-8)&(lag<=hi+1e-8)
                slopes=[np.polyfit(lag[mask],z[mask],1)[0] for z in (y,v)]
                audit.append([d,m,key,len(v),max(abs(y-v)),lo,hi,*slopes,abs(slopes[0]-slopes[1])])
                pct=100*(y/r-1)
                curves.extend([d,m,key,t,n-k,h,b,p] for k,(t,h,b,p) in enumerate(zip(lag,y,v,pct),1))
                k=[39,99][i]
                ax.plot(lag,y,color=C[m],label=m.upper()+(f" {pct[k]:+.0f}%" if m!="aimd" else ""))
                ax.scatter(lag[k],y[k],c=C[m],s=18)
                if m=="aimd":ax.axvline(lag[k],ls=":",c=".5")
                ax.set(title=f"{d:.2f} ps  /  {key}  /  at {lag[k]:.2f} ps",xlabel="Lag (ps)",ylabel="MSD (Å²)")
                ax.legend(fontsize=8)
    save(3)
    for m in models:
        qc=Path(f"results/recheck/batch90/qc/beta_li3ps4_598K_{m}_1729/production_qc.json")
        rec=js(qc); run=Path(rec["run"]);meta=js(run/"run.json")
        assert (meta["coordinate_mode"],meta["step_fs"],rec["equilibration_steps"],rec["total_steps"])==("continuous",1,10000,110000)
        fr=[sample(run,s) for s in range(10000,110001,1000)]
        x=np.stack([f.positions for f in fr])
        idx.append(["beta",598,m,1729,10,1000,101,100,run,qc,rec["status"]])
        for k in range(1,34):elem.append(["beta",m,k,101-k,*direct(x,fr[0],k).values(),""])
    for m in ["aimd","m3gnet"]:
        idx.append(["CrySF_order",650,m,"unknown" if m=="aimd" else 1729,0,30,330,9.87,paths[m],out/"order.csv","early_transient"])
    table("windows","system K source seed skip_ps spacing_fs frames duration_ps raw evidence status",idx)
    table("elements","system source lag_ps origins Li framework S P Ge",elem)
    table("matched","duration_ps source species lag_ps origins archived_A2 direct_A2 bias_pct",curves)
    table("audit","duration_ps source species lags max_abs_A2 fit_low_ps fit_high_ps original_A2_ps direct_A2_ps slope_abs_difference",audit)
    fig,axes=plt.subplots(2,2,figsize=(11,6),layout="constrained")
    for i,sys in enumerate(["CrySF","beta"]):
        for m in names:
            rows=[r for r in elem if r[:2]==[sys,m]]
            if not rows:continue
            for j,(s,style) in enumerate(zip(["Li","S","P","Ge"],["-","-","--",":"])):
                if i and j==3:continue
                ax=axes[i,int(j>0)]
                ax.plot([r[2] for r in rows],[r[[4,6,7,8][j]] for r in rows],style,color=C[m],label=m if not j else None)
                ax.set(title=["CrySF 650 K","β 598 K"][i]+("   /   S solid, P dashed"+("" if i else ", Ge dotted") if j else "   /   Li"),xlabel="Lag (ps)",ylabel="MSD (Å²)")
        axes[i,0].legend(fontsize=8)
    save(2)

pairs={"Li":(1.9,2.85,3.1),"P":(1.75,2.25,2.5),"Ge":(1.95,2.55,2.75)}
def distances(x,a,s):
    L=a.cell.lengths()
    v=x[:,np.array(a.get_chemical_symbols())==s,None,:]-x[:,None,a.numbers==16,:]
    return np.linalg.norm(v-L*np.rint(v/L),axis=-1)

def rdf(v,a,h):
    edges=np.linspace(0,4,int(round(4/h))+1)
    freq=np.histogram(v,edges)[0]
    return edges[:-1]+h/2, freq*a.get_volume()/(v.size*4*np.pi/3*np.diff(edges**3))

def metrics(r,g,v,s):
    low,high,cut=pairs[s]
    p=np.argmax(np.where((r>=low)&(r<=high),g,-1))
    left=np.flatnonzero((r<r[p])&(g<=g[p]/2))
    right=np.flatnonzero((r>r[p])&(g<=g[p]/2))
    if not len(left) or not len(right) or r[right[0]]>cut or g[p]<=max(g[p-1],g[p+1]):
        return [""]*4
    def cross(k,j):
        return r[k]+(r[j]-r[k])*(g[p]/2-g[k])/(g[j]-g[k])
    width=cross(right[0],right[0]-1)-cross(left[-1],left[-1]+1)
    cn=(v<cut).sum(2).mean() if g[np.argmin(abs(r-cut))]<.4*g[p] else ""
    return [r[p],g[p],width,cn]

def local(a,xyz):
    rows=[];stats=[]
    fig,axes=plt.subplots(1,3,figsize=(12,3.4),layout="constrained")
    for ax,s in zip(axes,pairs):
        for h in [.025,.05,.1]:
            for m in names:
                v=distances(xyz[m][:134],a,s)
                r,g=rdf(v,a,h)
                if m=="aimd":target=g
                stats.append([s,m,h,*pairs[s],*metrics(r,g,v,s),np.sqrt(np.mean((g-target)**2))])
                if h==.05:
                    ax.plot(r,g,c=C[m],label=m)
                    rows.extend([s,m,t,y] for t,y in zip(r,g))
        ax.set(xlim=(1.4,4),title=s+"–S",xlabel="r (Å)",ylabel="g(r)")
        ax.axvline(pairs[s][-1],ls=":",c=".4")
    axes[0].legend()
    save(1)
    table("rdf","element source r_A g",rows)
    table("peaks","element source bin_A low_A high_A cutoff_A peak_A height FWHM_A CN RMSE",stats)
    fig,axes=plt.subplots(1,5,figsize=(13,3.2),layout="constrained")
    for j,(ax,title) in enumerate(zip(axes,["Peak (Å)","Height","FWHM (Å)","CN","RMSE"])):
        for i,s in enumerate(pairs):
            for b,m in enumerate(names):
                vals=[row[6+j] for row in stats if row[:2]==[s,m]]
                pos=i+(b-1.5)*.19
                valid=[v for v in vals if v!=""]
                if valid:ax.vlines(pos,min(valid),max(valid),color=C[m],lw=1.5)
                if vals[1]!="":ax.scatter(pos,vals[1],c=C[m],s=26,label=m if i==0 else None)
                else:ax.text(pos,.04,"×",color=C[m],transform=ax.get_xaxis_transform(),ha="center")
        ax.set(xticks=range(3),xticklabels=pairs.keys(),title=title,xlim=(-.55,2.55))
    fig.legend(*axes[0].get_legend_handles_labels(),loc="outside lower center",ncol=4)
    save(7)

def evolution(a,xyz):
    from .framework_order import strong_vectors,intensity
    mask=a.numbers!=3
    miller,start=strong_vectors(a.get_scaled_positions()[mask])
    trial=[];rows=[];ordrows=[]
    fig,axes=plt.subplots(2,3,figsize=(12,5.5),layout="constrained",width_ratios=[1,1,1.15])
    for i,m in enumerate(["aimd","m3gnet"]):
        x=xyz["early" if i else m][:330]
        t=np.arange(len(x))*.03
        order=np.array([intensity(y[mask]/a.cell.lengths(),miller).sum()/start.sum() for y in x])
        hit=np.flatnonzero(order<.35)
        ordrows.extend([m,u,o] for u,o in zip(t,order))
        ax=axes[i,2]
        ax.plot(t,order,c=C[m]);ax.axhline(.35,ls=":",color="k")
        ax.set(xlim=(0,9.9),ylim=(0,1.1),title=m+" / framework",xlabel="Time (ps)",ylabel="Coherence")
        for j,s in enumerate(["Li","P"]):
            v=distances(x,a,s)
            for k in [0,5,10]:
                block=v[k*30:(k+1)*30]
                for stride in [3,2]:
                    trial.append([m,s,k*.9,stride*30,np.sqrt(np.mean((rdf(block[::stride],a,.1)[1]-rdf(block,a,.1)[1])**2))])
            # Keep every common frame in this short pair, with no other trajectory scans.
            grid=[]
            for k,block in enumerate(np.split(v,11)):
                r,g=rdf(block,a,.1)
                rows.extend([m,s,k*.9,z,y] for z,y in zip(r,g))
                grid.append(g)
            ax=axes[i,j]
            im=ax.imshow(np.array(grid).T,origin="lower",aspect="auto",extent=[0,9.9,0,4],vmin=0,vmax=[5,25][j],cmap="magma")
            ax.set(ylim=(1.5,4),xlabel="Time (ps)",ylabel="r (Å)",title=m+" / "+s+"–S")
            fig.colorbar(im,ax=ax,label="g(r)")
        if len(hit):
            for ax in axes[i]:ax.axvline(t[hit[0]],ls="--",c="#28c5cc")
    save(9)
    table("trial","source element start_ps spacing_fs RMSE_vs_30fs",trial)
    table("heat","source element start_ps r_A g",rows)
    table("order","source time_ps coherence",ordrows)

def benchmark():
    from itertools import islice
    sets=[base,extra]
    data=[r for folder in sets for r in read(folder/"diffusion_results.csv")]
    groups=[r for folder in sets for r in read(folder/"benchmark_errors.csv")]
    refs=read(base/"published_diffusion.csv")
    assert len(groups)==10
    assert len(set(r["run_id"] for r in data))==len(data)==99
    index=[];paired=[];excluded=[]
    for r in data:
        key=r["run_id"];temp=int(r["temperature_K"]);m=r["model"]
        qc=js(Path(r["qc"]));run=Path(qc["run"]);meta=js(run/"run.json")
        assert (meta["model"],meta["seed"],meta["temperature_K"],meta["stride"]*meta["step_fs"],qc["equilibration_steps"])==(m,int(r["seed"]),temp,10,10000)
        duration=(qc["total_steps"]-10000)/1000
        ref=r["reference_id"]
        index.append([key,ref,temp,m,r["seed"],meta["structure"],10,10,duration,r["status"],r["structural_risk"],r["qc"],run])
        matching=[g for g in groups if (g["reference_id"],g["temperature_K"],g["model"])==(ref,str(temp),m) and r["seed"] in g["seeds"].split("/")]
        if not matching:excluded.append([key,qc.get("candidate_D_cm2_s"),r["status"],r["structural_risk"],r["numerical_status"]])
        else:assert r["status"]=="released_per_seed" and float(r["D_cm2_s"])>0 and r["structural_risk"]=="False"
        q=Path(r["qc"]) if temp==650 else Path("results/recheck/batch90/qc")/key/"production_qc.json"
        rec=js(q);assert rec["total_steps"]==110000
        diag=rec["structure_diagnostic"]
        with q.with_name("msd.csv").open() as f:row=next(islice(csv.DictReader(f),1000,None))
        assert float(row["lag_ps"])==10 and float(row["time_origins"])==9001
        paired.append([key,ref,temp,m,r["seed"],float(row["li_msd_A2"]),float(row["framework_msd_A2"]),diag["median_framework_coherent_ratio"],diag["max_persistent_shell_change_ps"],diag["structural_risk_flag"],q])
    table("index","id reference K model seed structure skip_ps spacing_fs duration_ps status risk qc run",index)
    table("excluded","id diagnostic_D status risk numeric",excluded)
    table("paired","id reference K model seed Li_A2 framework_A2 coherence exchange_ps risk baseline_qc",paired)
    fig,axes=plt.subplots(2,3,figsize=(12,6.6),layout="constrained")
    for ax,t in zip(axes.flat,[650,700,800,498,548,598]):
        for seed,shape in zip(["1729","2718","3141"],["o","s","^"]):
            part=[r for r in paired if r[2]==t and r[4]==seed]
            assert len(part)==3
            ax.plot([p[6] for p in part],[p[5] for p in part],lw=.65,c=".75")
            for p in part:
                ax.scatter(p[6],p[5],marker=shape,s=64,edgecolor=C[p[3]],facecolor="none" if p[9] else C[p[3]])
                if p[8]>=.5:ax.scatter(p[6],p[5],marker="+",color="k",s=25)
        ax.set(xscale="log",yscale="log",title=("Qi " if t>=650 else "β ")+str(t)+" K",xlabel="Framework MSD (Å²)",ylabel="Li MSD (Å²)")
    for m in models:axes[0,0].plot([],[],c=C[m],label=m)
    for marker,l in zip(["o","s","^","+"],["1729","2718","3141","exchange"]):axes[0,0].scatter([],[],marker=marker,c=".3",label=l)
    fig.legend(*axes[0,0].get_legend_handles_labels(),ncol=7,loc="outside lower center")
    save(8)
    fig,(ax,b)=plt.subplots(1,2,figsize=(11,5.6),layout="constrained",width_ratios=[1.2,1])
    x=np.geomspace(4e-6,4e-5)
    for factor,color in [(10,"#f6e4d3"),(5,"#e2ecec"),(2,"#cce5da")]:
        ax.fill_between(x,x/factor,x*factor,color=color,label=f"×{factor}")
    ax.plot(x,x,"--",color=".3",label="1:1")
    points=[];labels=[]
    for i,g in enumerate(groups):
        m=g["model"];t=g["temperature_K"];beta=g["reference_id"].startswith("prx")
        x0,xl,xh,y,yl,yh,err=[float(g[k]) for k in "reference_D_cm2_s reference_display_low_cm2_s reference_display_high_cm2_s D_geomean_cm2_s D_min_cm2_s D_max_cm2_s log10_error".split()]
        assert np.isclose(err,np.log10(y/x0))
        ax.errorbar(x0,y,xerr=[[x0-xl],[xh-x0]],yerr=[[y-yl],[yh-y]],color=C[m],fmt="s" if beta else "o",capsize=2)
        labels.append(("β" if beta else "Qi")+f" {t}  {m}")
        b.barh(i,err,color=C[m]);b.text(err+.015,i,f"{err:+.3f}",va="center")
        eligible=[float(row["D_cm2_s"]) for row in data if row["reference_id"]==g["reference_id"] and row["temperature_K"]==t and row["model"]==m and row["seed"] in g["seeds"].split("/")]
        assert len(eligible)==len(g["seeds"].split("/"))>=2
        np.testing.assert_allclose([y,yl,yh],[np.exp(np.mean(np.log(eligible))),min(eligible),max(eligible)],rtol=1e-9)
        points.append([g["reference_id"],t,m,g["seeds"],x0,xl,xh,y,yl,yh,err])
    ax.set(xscale="log",yscale="log",xlim=(4e-6,4e-5),ylim=(3e-6,2e-4),xlabel="AIMD D (cm²/s)",ylabel="Model D (cm²/s)",title="Eligible groups only")
    ax.legend(fontsize=8);b.set(yticks=range(len(labels)),yticklabels=labels,xlim=(0,1),xlabel="log₁₀(model / AIMD)",title="Signed error");b.invert_yaxis()
    table("accuracy","reference K model seeds aimd low high D min max log10_error",points)
    save(4)
    trend=[]
    fig,axes=plt.subplots(1,2,figsize=(11,4.3),layout="constrained")
    for ax,ref,title in zip(axes,["qi_zig2","prx_li3ps4"],["Qi Zig_2","β-Li₃PS₄"]):
        for m in names:
            X=[];Y=[]
            for r in refs:
                if r["reference"]!=ref:continue
                t=int(float(r["temperature_K"]))
                if m=="aimd":
                    d,l,h=map(float,[r["D_cm2_s"],r["display_low"],r["display_high"]]);n=r["replicates"]
                else:
                    match=[p for p in points if p[:3]==[ref,str(t),m]]
                    if not match:continue
                    d,l,h=match[0][7:10];n=len(match[0][3].split("/"))
                x=1000/t;y=np.log(d);X.append(x);Y.append(y)
                trend.append([ref,m,t,x,y,np.log(l),np.log(h),n])
                ax.errorbar(x,y,yerr=[[y-np.log(l)],[np.log(h)-y]],fmt="o",color=C[m],capsize=3)
                if n:ax.annotate(str(n),(x,y),xytext=(6,2),textcoords="offset points",color=C[m])
            if X:ax.plot(X,Y,":",c=C[m],label=m)
        ax.set(xlabel="1000 / T (K⁻¹)",ylabel="ln [D / (cm² s⁻¹)]",title=title+"   /   no validated joint fit");ax.legend()
    save(5)
    table("temperature","reference source K inv1000 lnD low high n",trend)
    timing=read(base/"runtime.csv")
    fig,(ax,b)=plt.subplots(1,2,figsize=(11,4.1),layout="constrained")
    efficiency=[]
    for i,m in enumerate(models):
        cpu=next(r for r in timing if r["model"]==m and r["scope"]=="matched_CPU")
        vasp=timing[0]
        assert vasp["model"]=="vasp" and all(cpu[k]==vasp[k] for k in ("hardware","cpu_count","temperature_K","atoms","step_fs","scope"))
        speed=float(cpu["BO_AIMD_speed_ratio_per_step"])
        assert np.isclose(speed,float(vasp["median_s_per_step"])/float(cpu["median_s_per_step"]))
        errors=[abs(p[-1]) for p in points if p[1:3]==["700",m]]
        risks=sum(r[10]=="True" for r in index if r[2:4]==[700,m])
        if errors:ax.scatter(speed,errors[0],s=80,color=C[m],label=m)
        else:ax.axvline(speed,ls=":",color=C[m],label=m+"  risk / no D")
        gpu=[]
        for j,t in enumerate(["700","648"]):
            val=float(next(r["ps_per_hour"] for r in timing if r["scope"]=="GPU_scheduling" and r["model"]==m and r["temperature_K"]==t))
            b.barh(i+.35*j,val,.32,color=C[m],alpha=1-.55*j)
            b.text(val+3,i+.35*j,f"{val:.1f}",va="center");gpu.append(val)
        efficiency.append([m,speed,errors[0] if errors else "",risks,*gpu])
    ax.set(xscale="log",xlim=(18,340),ylim=(0,.8),title="Xeon 6430  /  Qi 700 K  /  2 fs",xlabel="Speed relative to VASP",ylabel="|log₁₀(model / AIMD)|");ax.legend(loc="lower left")
    b.set(yticks=np.arange(3)+.175,yticklabels=models,xlim=(0,320),xlabel="Throughput (ps/h)",title="RTX 4090  /  1 fs  /  dark Qi, light β")
    save(6)
    table("speed","model CPU_ratio abs_log_error_700 risks_700 GPU_Qi700_ps_h GPU_beta648_ps_h",efficiency)

if __name__=="__main__":
    paths,atoms,xyz=inputs()
    motion(paths,atoms,xyz)
    local(atoms,xyz)
    evolution(atoms,xyz)
    benchmark()
