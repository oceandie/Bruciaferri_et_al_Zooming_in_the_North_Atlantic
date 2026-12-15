#!/usr/bin/env python

import numpy as np
import xarray as xr
import gsw
import os
from oceanmodes import baroclinic

from matplotlib import pyplot as plt
ROOT = os.environ["NATL_ZOOMS_DATA"]  # root of the Zenodo input archive (NAtl_zooms_data/)

domcfg = ROOT + '/obs/WOA13v2/orca025/mesh_mask_eORCA025_v3.2_r42.nc'

ds_dom = xr.open_dataset(domcfg, decode_times=False).squeeze()

# cutting out only the Northern Emisphere
i1 = 120
i2 = 1315
j1 = 730 
j2 = 1200
ds_dom = ds_dom.isel({'x':slice(i1,i2),
                      'y':slice(j1,j2)})

lat = ds_dom.gphit.values
lon = ds_dom.glamt.values
z_t = ds_dom.gdept_0.values
msk = ds_dom.tmask.values
mbk = ds_dom.mbathy.values

ni = z_t.shape[2]
nj = z_t.shape[1]
nk = z_t.shape[0]

print(ni,nj,nk)

p_t = gsw.p_from_z(-z_t, lat)
f0 = gsw.f(lat)

FileS = ROOT + '/obs/WOA13v2/orca025/woa13v2.omip-clim.abs_sal_gosi10p1-025_flooded.nc'
FileT = ROOT + '/obs/WOA13v2/orca025/woa13v2.omip-clim.con_tem_gosi10p1-025_flooded.nc'
ds_S = xr.open_dataset(FileS, decode_times=False).squeeze()
#ds_S = ds_S.rename_dims({'lon':'x','lat':'y'})
ds_S = ds_S.isel({'x':slice(i1,i2),
                  'y':slice(j1,j2)})
ds_T = xr.open_dataset(FileT, decode_times=False).squeeze()
#ds_T = ds_T.rename_dims({'lon':'x','lat':'y'})
ds_T = ds_T.isel({'x':slice(i1,i2),
                  'y':slice(j1,j2)})

cnT = ds_T.thetao_con.mean(dim='time_counter').squeeze() # conservative temperature [degC]
abS = ds_S.so_abs.mean(dim='time_counter').squeeze()     # absolute salinity [PSU]

cnT = cnT.values
abS = abS.values
cnT[msk==0] = np.nan
abS[msk==0] = np.nan

N2, p_N2 = gsw.Nsquared(abS, cnT, p_t, lat)
z_N2 = gsw.z_from_p(p_N2, lat)

IRd_1st = np.zeros(shape=(nj,ni))
for j in range(nj):
    #print(j)
    for i in range(ni):
        if msk[0,j,i] > 0 and np.isfinite(N2[:,j,i]).sum() > 2:
           #print(j,i)
           k = mbk[j,i]-1
           n2 = N2[:,j,i]
           z  = -z_N2[:,j,i]

           n2[k::] = np.nan              

           # Fix negative values of N2, following Chelton et al. (1998):
           # - Replace a negative value with the (pos) value at 
           #   the next shallowest depth.
           # - Replace neg values at the shallowest depth with 1e-8
           if n2[0]<0: n2[0] = 1e-8
           for k in range(len(z)):
               if n2[k]<0: n2[k] = n2[k-1]
                   
           #print(n2[:])
           #print(z[:])
           #plt.plot(n2[0::2],z[0::2])
           #plt.gca().invert_yaxis()
           #plt.savefig('N2.png', bbox_inches="tight")
           #plt.close()
              
           try:
             zphi, Rd, vd = baroclinic.neutral_modes_from_N2_profile(
                                    z[0::2],
                                    n2[0::2],
                                    f0[j,i],
                                    num_eigen=2,
                                    init_vector=None,
                                    num_Lanczos=None,
                                    iteration=500,
                                    tolerance=1e-8
                            )
             if len(Rd) > 1: IRd_1st[j,i] = Rd[1]
           except:
             IRd_1st[j,i] = np.nan

IRd_1st[np.isnan(cnT[0,:,:])] = np.nan
ds_Rd = xr.Dataset(
           data_vars=dict(
                          first_rossby_radius=(["y", "x"], IRd_1st)
                         ),
           coords=dict(
                       lon=(["y","x"], lon),
                       lat=(["y","x"], lat),
                      ),
           attrs=dict(description="first baroclinic Rossby radius"),
                     ) 

ds_Rd.to_netcdf('rossby_radius_from_woa13v2_clim.nc')
print("... done clim")
