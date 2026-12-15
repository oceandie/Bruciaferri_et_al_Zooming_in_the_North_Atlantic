#!/usr/bin/env python

import numpy as np
import xarray as xr
from matplotlib import pyplot as plt
import matplotlib.gridspec as gridspec
from plot_diaptr_transport import read_obs_gfdl, read_observed_httrans, read_obs_calafat 
import os
ROOT = os.environ["NATL_ZOOMS_DATA"]  # root of the Zenodo input archive (NAtl_zooms_data/)

#=======================================================================================

base=ROOT + "/simulations"
mht = [base+"/GOSI4/u-dt945/diagnostics/mht/nemo_dt945o_mean_2005-2018_mht.nc",
       base+"/GOSI12/u-du088/diagnostics/mht/nemo_du088o_mean_2005-2018_mht.nc",
       base+"/GOSI4.NA+/u-dt227/diagnostics/mht/nemo_dt227o_mean_2005-2018_mht.nc"
      ]


color = ['blue','red','forestgreen']
label = ["GOSI4","GOSI12","GOSI4.NA+"]

#=======================================================================================

cm = 1/2.54  # centimeters in inches
fig = plt.figure(figsize=(25*cm, 13*cm), dpi=200)
spec = gridspec.GridSpec(ncols=1, nrows=1, figure=fig)
ax = fig.add_subplot(spec[:1])

for exp in range(len(mht)):

    print(label[exp])
     
    ds = xr.open_dataset(mht[exp]).squeeze()
    lat = ds.lat
    mht_atl = ds["mht"].where(ds["mht"]>0)
    ax.plot(lat, mht_atl, color=color[exp], linestyle="-", linewidth=2.5, label=label[exp])

# Observations
basin = 1
t01_data, t19_data = read_obs_gfdl(basin)
#obs_calafat, obs_calafat_std, cal_lat = read_obs_calafat()
#x_val, y_val, y_err = read_observed_httrans(basin)

#plt.errorbar(x_val, y_val, yerr = y_err, fmt = '^', color = 'gray', ecolor = 'gray', ms=4, zorder=10, label='G&W')

plt.plot(t01_data.coords['ylat'].values, t01_data.values, '-.', c='black', linewidth=2, label='Trenberth-2001')
plt.plot(t19_data.coords['lat'].values, t19_data.values, c='black', linewidth=2, label='Trenberth-2019')

#plt.plot(cal_lat.values[1:], obs_calafat[1:,0], c='silver', linewidth=2, label='Calafat')
#plt.errorbar(cal_lat.values[1:], obs_calafat[1:,0], yerr = obs_calafat_std[1:, 0], fmt = 'o', color = 'silver', ecolor = 'silver', ms=4, zorder=10, label='Calafat')


#ax.plot([23.5, 23.5], [0., 1.], color="black", linestyle="--", linewidth=1.5)
#ax.plot([35., 35.], [0., 1.], color="black", linestyle="--", linewidth=1.5)
     
#ax.plot(mocsig_mean*0.0, sigma, color='black', linestyle="--", linewidth=0.5)
#plt.title('Northward heat transport, '+basins[basin])
plt.rc('legend', **{'fontsize':14})
plt.grid()
ax.legend(loc=1, ncol=1, frameon=False)
ax.set_xlabel('Latitude', fontsize=20)
ax.set_ylabel('Peta Watt', fontsize=20)
ax.tick_params(axis='both', labelsize=20)
ax.set_ylim(0, 1.3)
ax.set_xlim(-30,70)
plt.savefig("mean_2005-2018_mht.png", bbox_inches="tight")


