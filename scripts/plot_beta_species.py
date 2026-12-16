"""Species-resolved framework-relative displacement curves, 1 ps sampling."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from .production_local import sample

def curves(run):
    frames=[sample(run,i) for i in range(10000,110001,1000)]
    xyz=np.stack([f.positions for f in frames])
    first=frames[0]
    fw=first.numbers!=3
    xyz-=np.average(xyz[:,fw],axis=1,weights=first.get_masses()[fw])[:,None]
    rows=[]
    for lag in range(1,51):
        d2=((xyz[lag:]-xyz[:-lag])**2).sum(axis=2)
        rows.append([lag,len(d2),*[d2[:,first.numbers==z].mean() for z in (3,15,16)]])
    return np.array(rows)

def main():
    out=Path('results/figures')
    fig,axes=plt.subplots(1,3,figsize=(10,3.6))
    for seed,color in [(1729,'#006d77'),(2718,'#ad4832')]:
        run=Path('results/production')/f'beta_li3ps4_648K_m3gnet_{seed}'
        data=curves(run)
        np.savetxt(out/f'{run.name}_species.csv',data,delimiter=',',header='lag_ps,origins,Li_A2,P_A2,S_A2',comments='')
        for i,ax in enumerate(axes):
            ax.plot(data[:,0],data[:,i+2],label=str(seed),color=color)
            ax.set(title=['Li','P','S'][i],xlabel='Lag (ps)')
            ax.grid(alpha=.2)
    for ax in axes:
        ax.set_ylim(bottom=0)
    axes[0].set_ylabel('MSD (Å²)')
    axes[1].legend(frameon=False)
    fig.subplots_adjust(bottom=.25,top=.77,wspace=.25)
    fig.suptitle('β-Li₃PS₄   |   M3GNet   |   648 K')
    fig.text(.5,.04,'100 ps production per seed, 1 ps sampling, framework drift removed. Curves show separate seeds.',ha='center',fontsize=9)
    fig.savefig(out/'beta648_species.svg')
    fig.savefig('/tmp/beta648.png',dpi=80)
if __name__=='__main__':
    main()
