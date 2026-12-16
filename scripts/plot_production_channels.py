"""Per-seed directional diagnostics. No averaging across QC states."""
import csv
import json
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

def main():
    root=Path('results')
    with (root/'channel_diagnostics.csv').open() as f:
        rows=list(csv.DictReader(f))
    with (root/'production_tables/diffusion_results.csv').open() as f:
        status={r['run_id']:r['status'] for r in csv.DictReader(f)}
    colors={'mace':'#006D77','chgnet':'#BA530F','m3gnet':'#714597'}
    labels={'mace':'MACE','chgnet':'CHGNet','m3gnet':'M3GNet'}
    markers={'1729':'o','2718':'s','3141':'^'}
    temps=sorted({int(r['run'].split('_')[-3][:-1]) for r in rows})
    fig,axes=plt.subplots(1,3,sharey=True,figsize=(10,4.3))
    for ax,model in zip(axes,colors):
        ax.axhline(1,ls='--',color='.5',lw=1)
        ax.set(xticks=temps,xlim=(min(temps)-40,max(temps)+40),xlabel='Temperature (K)',title=labels[model])
        for r in rows:
            temp,m,seed=r['run'].split('_')[-3:]
            if m!=model: continue
            x=int(temp[:-1])+{'1729':-12,'2718':0,'3141':12}[seed]
            y=float(r['ratio'])
            fits=json.loads((root/'production_qc'/r['run']/'transport.json').read_text())['windows']
            ratios=[a['candidate_D_cm2_per_s']/b['candidate_D_cm2_per_s']
                    for a,b in zip(fits['li_parallel_c_msd_A2'],fits['li_perpendicular_c_msd_A2'])]
            if abs(y-ratios[1])>1e-8:
                raise ValueError(r['run'])
            ax.vlines(x,min(ratios),max(ratios),color=colors[m],lw=1.4)
            good=status[r['run']]=='released_per_seed'
            ax.scatter(x,y,s=64,marker=markers[seed],facecolor=colors[m] if good else 'white',edgecolor=colors[m],zorder=3)
            flags=('S' if r['structural_risk']=='True' else '')+('B' if r['numeric']=='inconsistent_blocks' else '')
            if status[r['run']]=='seed_spread_requires_extension': flags+='R'
            ax.annotate(flags,(x,y),xytext=(0,8),textcoords='offset points',ha='center',fontsize=8)
    axes[0].set_ylabel('Directional slope ratio  $D_c / D_{\\perp}$')
    axes[0].set_ylim(0,max(float(r['ratio']) for r in rows)*1.18)
    fig.subplots_adjust(bottom=.32,top=.79,wspace=.1)
    fig.suptitle('LGPS Zig_2   |   10–25 ps lag   |   one symbol per seed',x=.51)
    fig.legend(handles=[Line2D([],[],color='.2',marker=v,label=k,ls='none') for k,v in markers.items()],loc='lower center',bbox_to_anchor=(.5,.092),ncol=3,frameon=False)
    fig.text(.5,.065,'Filled = total D released per seed     Open = withheld     S structural risk     B block inconsistency     R seed spread',ha='center',fontsize=9)
    fig.text(.5,.016,'Production QC, 100 ps per seed. Bars: range over 5–20, 10–25 and 15–30 ps lags. Dashed line: isotropy.',ha='center',fontsize=9)
    fig.savefig(root/'figures/zig2_directional.svg')
    fig.savefig('/tmp/dirReview.png',dpi=85)
if __name__=='__main__':
    main()
