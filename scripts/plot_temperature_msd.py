"""Show per-seed production curves and a separately labelled raw AIMD reference."""
from pathlib import Path
import csv
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

def main():
    root=Path('results')
    with (root/'production_tables/diffusion_results.csv').open() as f:
        rows=list(csv.DictReader(f))
    fig,axes=plt.subplots(2,2,figsize=(10,7),sharex=True,sharey=True)
    colors={'mace':'#006D77','chgnet':'#BA530F','m3gnet':'#714597'}
    labels=['MACE','CHGNet','M3GNet']
    for ax,temp in zip(axes.flat,[600,700,800,650]):
        ax.grid(alpha=.18)
        ax.set_xlim(0,30)
        if temp==650:
            path=root/'reference/crysf_lgps_650K/msd.csv'
            data=np.genfromtxt(path,delimiter=',',names=True)
            ax.plot(data['lag_ps'],data['li_msd_A2'],color='black',lw=2)
            ax.set_title('CrySF   •   650 K   •   AIMD only',loc='left')
            ax.text(.05,.77,'Distinct initial occupancy\n199.98 ps reference',transform=ax.transAxes)
        else:
            selected=[r for r in rows if r['reference_id']=='qi_zig2' and int(r['temperature_K'])==temp and r['qc']]
            ax.set_title(f'Zig_2   •   {temp} K   •   {len(selected)} runs',loc='left')
            ax.axvspan(10,25,color='#ededed',zorder=0)
            for row in selected:
                path=Path(row['qc']).with_name('msd.csv')
                data=np.genfromtxt(path,delimiter=',',names=True,max_rows=3001)
                if len(data)!=3001 or data[-1]['lag_ps']!=30:
                    raise ValueError(path)
                ax.plot(data['lag_ps'],data['li_msd_A2'],color=colors[row['model']],
                        ls='-' if row['status']=='released_per_seed' else '--',lw=1.55)
    # Limit shared y scale to the visible lag range.
    ymax=max(line.get_ydata()[line.get_xdata()<=30].max() for ax in axes.flat for line in ax.lines)
    axes[0,0].set_ylim(0,1.07*ymax)
    for ax in axes[:,0]:
        ax.set_ylabel('Li MSD (Å²)')
    for ax in axes[1]:
        ax.set_xlabel('Lag (ps)')
    fig.subplots_adjust(left=.09,right=.98,top=.90,bottom=.19,wspace=.10,hspace=.25)
    fig.suptitle('LGPS   |   Li displacement relative to the framework',fontsize=15)
    handles=[Line2D([],[],color=c,label=l) for c,l in zip(colors.values(),labels)]
    handles.extend([Line2D([],[],color='.2',ls=s,label=l) for s,l in [('-','D released per seed'),('--','D withheld')]])
    fig.legend(handles=handles,loc='lower center',bbox_to_anchor=(.5,.048),ncol=5,frameon=False)
    fig.text(.5,.025,'Production QC: one curve per 100 ps run. Shading: 10–25 ps fit window. CrySF: raw trajectory, separate cohort.',ha='center',fontsize=9)
    fig.savefig(root/'figures/temperature_msd.svg')
    fig.savefig('/tmp/temperature_msd.png',dpi=75)
if __name__=='__main__':
    main()
