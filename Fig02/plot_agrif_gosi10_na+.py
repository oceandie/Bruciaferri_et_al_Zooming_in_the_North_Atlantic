#!/usr/bin/env python

import numpy as np
import xarray as xr
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import cartopy.crs as ccrs
from cartopy.mpl.gridliner import LATITUDE_FORMATTER, LONGITUDE_FORMATTER
import cartopy.feature as feature

moz = "/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/movf/orca20/loc_MEs/bathymetry.loc_area.dep4000_pol3_sig3_itr6.MEs_4env_4000_r045_r045.nc"
ovf = "/data/users/diego.bruciaferri/Model_Config/GOSI/GOSI10_input_files/MEs_novf/025/bathymetry.loc_area-nord_ovf_025.dep2930_sig1_stn9_itr1.nc"

ds_moz  = xr.open_dataset(moz)
ds_ovf  = xr.open_dataset(ovf)

lon = ds_ovf.nav_lon
lat = ds_ovf.nav_lat
bathy = ds_ovf.Bathymetry
mask = ds_ovf.Bathymetry.where(ds_ovf.Bathymetry==0)+1.
# Add x,y coords - fundamental for getting rid of discontinuity on lon grid
bathy.coords["x"] = range(ds_ovf.dims["x"])
bathy.coords["y"] = range(ds_ovf.dims["y"])
mask.coords["x"] = range(ds_ovf.dims["x"])
mask.coords["y"] = range(ds_ovf.dims["y"])
# Get rid of discontinuity on lon grid 
#(from https://gist.github.com/willirath/fbfd21f90d7f2a466a9e47041a0cee64)
# see also https://docs.xarray.dev/en/stable/examples/multidimensional-coords.html
after_discont = ~(bathy.coords["nav_lon"].diff("x", label="upper") > 0).cumprod("x").astype(bool)
bathy.coords["nav_lon"] = (
    bathy.coords["nav_lon"]
    + 360 * after_discont
)
after_discont = ~(mask.coords["nav_lon"].diff("x", label="upper") > 0).cumprod("x").astype(bool)
mask.coords["nav_lon"] = (
    mask.coords["nav_lon"]
    + 360 * after_discont
)

bathy = bathy.isel(x=slice(1, -1), y=slice(None, -1))
mask  = mask.isel(x=slice(1, -1), y=slice(None, -1))

mes_moz = ds_moz.loc_area
s2z_moz = ds_moz.s2z_msk
mes_ovf = ds_ovf.loc_area
s2z_ovf = ds_ovf.s2z_msk

#bathy = bathy.where(np.logical_or(mes_ovf != 0, np.logical_or(mes_moz != 0, np.logical_or(mes_gsz != 0, mes_lsz != 0))))
#bathy = bathy.where(np.logical_or(mes_ovf != 0, mes_moz != 0))
#bathy = bathy.where(mes_ovf != 0)

mes_moz = mes_moz.where(mes_moz != 0).isel(x=slice(1, None), y=slice(1, None))
s2z_moz = s2z_moz.where(s2z_moz == 1).isel(x=slice(1, None), y=slice(1, None))
mes_ovf = mes_ovf.where(mes_ovf != 0).isel(x=slice(1, None), y=slice(1, None))
s2z_ovf = s2z_ovf.where(s2z_ovf == 1).isel(x=slice(1, None), y=slice(1, None))

# AGRIF domains

# Gulf Stream region
i = [815, 1080] 
j = [779,  910]


# Labrador Sea
ii = [905, 976]
jj = [930, 1030]

# Gibralta strait
iii = [1097, 1145]
jjj = [ 820,  860]

lon0 = -180.
lon1 =   10.
lat0 =   15.
lat1 =   90.
map_lims = [lon0, lon1, lat0, lat1]
#proj = ccrs.Mercator()
#proj = ccrs.Orthographic(central_longitude=-40.0, central_latitude=40.0) #ccrs.Mercator()
proj = ccrs.Orthographic(central_longitude=-40.0, central_latitude=20.0)
#proj = ccrs.Orthographic(central_longitude=-20.0, central_latitude=20.0)

fig = plt.figure(figsize=(20,20), dpi=100)
spec = gridspec.GridSpec(ncols=1, nrows=1, figure=fig)

ax = fig.add_subplot(spec[:1], projection=proj)
#ax.coastlines(resolution='110m')
#ax.add_feature(feature.LAND, color='black',edgecolor='black',zorder=1)

# Drawing settings
transform = ccrs.PlateCarree()

# Grid settings
gl_kwargs = dict()
gl = ax.gridlines(**gl_kwargs)
gl.xlines = False
gl.ylines = False
gl.top_labels = False
gl.right_labels = False
gl.xformatter = LONGITUDE_FORMATTER
gl.yformatter = LATITUDE_FORMATTER
gl.xlabel_style = {'size': 30, 'color': 'k'}
gl.ylabel_style = {'size': 30, 'color': 'k'}

ax.pcolormesh(mask.nav_lon, 
              mask.nav_lat, 
              mask*0.2, 
              cmap='binary_r',
              vmin=0,
              vmax=1, 
              transform=transform, zorder=1,alpha=1.)

ax.contour(bathy.nav_lon, bathy.nav_lat, bathy, 
           levels=[1000.,2000.,3000.], 
           colors='k', linewidths=2, transform=transform, zorder=2)

ax.pcolormesh(lon, lat, mes_ovf, cmap='autumn', transform=transform, zorder=3,alpha=0.5)
ax.pcolormesh(ds_moz.nav_lon, ds_moz.nav_lat, mes_moz, cmap='autumn', transform=transform, zorder=3,alpha=0.5)
ax.pcolormesh(lon, lat, s2z_ovf, cmap='winter_r', transform=transform, zorder=2,alpha=0.5)
ax.pcolormesh(ds_moz.nav_lon, ds_moz.nav_lat, s2z_moz, cmap='winter_r', transform=transform, zorder=2,alpha=0.5)

#ax.plot(lon[j[0],i[0]],lat[j[0],i[0]],'o', color='red'  , markersize=5, transform=transform)
#ax.plot(lon[j[1],i[0]],lat[j[1],i[0]],'o', color='cyan' , markersize=5, transform=transform)
#ax.plot(lon[j[1],i[1]],lat[j[1],i[1]],'o', color='limegreen', markersize=5, transform=transform)
#ax.plot(lon[j[0],i[1]],lat[j[0],i[1]],'o', color='gold' , markersize=5, transform=transform)

#ax.plot(lon[j[0]:j[1],i[0]], lat[j[0]:j[1],i[0]], '-',color='red', linewidth=3, transform=transform)
#ax.plot(lon[j[1],i[0]:i[1]], lat[j[1],i[0]:i[1]], '-',color='red', linewidth=3, transform=transform)
#ax.plot(lon[j[0]:j[1],i[1]], lat[j[0]:j[1],i[1]], '-',color='red', linewidth=3, transform=transform)
#ax.plot(lon[j[0],i[0]:i[1]], lat[j[0],i[0]:i[1]], '-',color='red', linewidth=3, transform=transform)

#ax.plot(lon[jj[0]:jj[1],ii[0]], lat[jj[0]:jj[1],ii[0]], '-',color='deepskyblue', linewidth=3, transform=transform)
#ax.plot(lon[jj[1],ii[0]:ii[1]], lat[jj[1],ii[0]:ii[1]], '-',color='deepskyblue', linewidth=3, transform=transform)
#ax.plot(lon[jj[0]:jj[1],ii[1]], lat[jj[0]:jj[1],ii[1]], '-',color='deepskyblue', linewidth=3, transform=transform)
#ax.plot(lon[jj[0],ii[0]:ii[1]], lat[jj[0],ii[0]:ii[1]], '-',color='deepskyblue', linewidth=3, transform=transform)

ax.plot(lon[jjj[0]:jjj[1],iii[0]], lat[jjj[0]:jjj[1],iii[0]], '-',color='gold', linewidth=5, transform=transform)
ax.plot(lon[jjj[1],iii[0]:iii[1]], lat[jjj[1],iii[0]:iii[1]], '-',color='gold', linewidth=5, transform=transform)
ax.plot(lon[jjj[0]:jjj[1],iii[1]], lat[jjj[0]:jjj[1],iii[1]], '-',color='gold', linewidth=5, transform=transform)
ax.plot(lon[jjj[0],iii[0]:iii[1]], lat[jjj[0],iii[0]:iii[1]], '-',color='gold', linewidth=5, transform=transform)

# Denmark Strait
sec_lon = [-27.7, -39.3] #[-10.84451672, -25.30818606, -35., -44.081319]
sec_lat = [65.9,  59.6] #[ 71.98049514,  66.73449533,  61.88833838,  56.000932]
ax.plot(sec_lon, sec_lat, '-',color='blue', linewidth=4, transform=transform, zorder=5)

# Med Ovf
#sec_lon = [-13.29 , -5.60, -1.17]
sec_lon = [-12. , -5.60] #, -1.7]
sec_lat = [36.03, 35.90] #, 36.11]
ax.plot(sec_lon, sec_lat, '-',color='black', linewidth=4, transform=transform, zorder=5)


ax.set_extent(map_lims)
out_name = 'loc_MEs_gosi10na+.png'
plt.savefig(out_name,bbox_inches="tight", pad_inches=0.1)
print("done")
plt.close()

