"""Post hoc robustness analysis, including ineligible runs. No reclassification."""
import itertools
import numpy as np
from replication import models,seeds,ref,row,save,folder,get
def main():
    data={(s,m):row(m,s) for s in seeds for m in models}
    out=[]
    for group,ids in [('all',seeds),('new',seeds[2:]),('earlier',seeds[:2])]:
        for m in models:
            rs=[data[s,m] for s in ids]
            e=np.array([r['abs_dex'] for r in rs])
            y=np.array([r['D'] for r in rs])
            out.append(dict(group=group,model=m,eligible=sum(r['eligible'] for r in rs),n=len(ids),
                            diagnostic_D=y.mean(),between_seed_sd=y.std(ddof=1),mean_abs_dex=e.mean(),
                            mean_c=np.mean([r['Dc'] for r in rs]),mean_ab=np.mean([r['Dab'] for r in rs])))
    save('diagnostic_means',out)
    pairs=[]
    for m in models[1:]:
        for key in ['D5_20','D','D15_30']:
            def errors(name): return np.abs(np.log10([data[s,name][key]/ref for s in seeds]))
            diff=errors(m)-errors('mix')
            leave=(diff.sum()-diff)/3
            pairs.append(dict(model=m,window=key,n=len(seeds),wins=sum(diff>0),mean_gain=diff.mean(),
                              new_gain=diff[2:].mean(),min_drop=leave.min(),max_drop=leave.max()))
    save('diagnostic_pairs',pairs)
    blocks=[]
    for s,m in data:
        q=get(folder(m,s)/'production_qc.json')
        for i,b in enumerate(q['blocks']):
            blocks.append(dict(seed=s,model=m,block=i+1,D=b['D_candidate_cm2_s'],alpha=b['log_slope'],
                               Dc=b['D_c_candidate_cm2_s'],Dab=b['D_perpendicular_candidate_cm2_s']))
    save('replication_blocks',blocks)
if __name__=='__main__':main()
