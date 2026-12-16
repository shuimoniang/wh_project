"""Sensitivity of short-time CrySF Li MSD slopes to common lag windows."""
from pathlib import Path
import csv
import numpy as np
from .analyze_transport import window_fit

def main():
    root=Path('results/pilot')
    data={}
    for model in ['chgnet','m3gnet']:
        table=np.genfromtxt(root/f'crysf_lgps_650K_{model}_1729_reference_windows/matched_msd.csv',delimiter=',',names=True)
        lag=table['lag_ps']
        np.testing.assert_allclose(lag,np.arange(667)*.03,atol=1e-10)
        if data:
            np.testing.assert_allclose(data['aimd'],table['aimd_li_msd_A2'])
        data['aimd']=table['aimd_li_msd_A2']
        data[model]=table['model_li_msd_A2']
    with (root/'matched_lag_review.csv').open('w') as f:
        w=csv.writer(f)
        w.writerow(['source','low_ps','high_ps','slope_A2_ps','log_slope','ratio_to_aimd'])
        for low,high in [(1,4),(2,5),(3,6)]:
            for key,y in data.items():
                fit=window_fit(lag,y,low,high,3)
                slope=fit['slope_A2_per_ps']
                if key=='aimd':
                    baseline=slope
                w.writerow([key,*fit['lag_ps'],slope,fit['log_slope'],slope/baseline])
if __name__=='__main__':
    main()
