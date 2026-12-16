"""Compare paired 800 K seeds without pooling centers across runs."""
from pathlib import Path
import csv
import matplotlib.pyplot as plt
import numpy as np

def main():
    root=Path('results/local_structure')
    fig,axes=plt.subplots(1,3,figsize=(11,3.7),layout='constrained')
    for j,(model,label,color) in enumerate(zip(['mace','chgnet','m3gnet'],['MACE','CHGNet','M3GNet'],['#136d85','#d27519','#8b4996'])):
        for i,seed in enumerate([1729,2718]):
            run=f'qi_zig2_800K_{model}_{seed}'
            r,g=np.loadtxt(root/f'{run}_P.csv',delimiter=',',skiprows=1).T
            axes[0].plot(r,g,color=color,ls=['-','--'][i],label=label if not i else None)
            with (root/f'{run}.summary.csv').open() as f:
                rows={row['center']:row for row in csv.DictReader(f)}
            for k,key in enumerate(['P','Ge']):
                axes[1].scatter(j+.15*(2*k-1),100*float(rows[key]['shell_retained_fraction']),
                    color=color,marker=['o','s'][k],s=50,facecolors='none' if i else color)
            axes[2].scatter(j+.08*(2*i-1),float(rows['P']['median_rotation_retained_deg']),
                            color=color,s=50,facecolors='none' if i else color)
    axes[0].set(xlim=(1.5,3.5),xlabel='P–S distance (Å)',ylabel='Partial g(r)')
    axes[0].legend(frameon=False)
    axes[1].set(ylabel='Initial shell retained (%)',ylim=(0,106),title='Circles P  /  squares Ge')
    axes[2].set(ylabel='Median rotation (°)',ylim=(0,150),title='Retained P shells only')
    for ax in axes[1:]:
        ax.set_xticks(range(3),['MACE','CHGNet','M3GNet'])
        ax.grid(axis='y',alpha=.2)
    fig.suptitle('LGPS  •  800 K      |      1729 solid / filled      2718 dashed / open',fontsize=13)
    fig.savefig(root/'lgps800.svg')
    fig.savefig('/tmp/lgps800.png',dpi=80)
if __name__=='__main__':
    main()
