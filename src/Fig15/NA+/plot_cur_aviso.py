import numpy as np
import xarray as xr
from matplotlib import pyplot as plt
import matplotlib.gridspec as gridspec
import cartopy.crs as ccrs
from cartopy.mpl.gridliner import LATITUDE_FORMATTER, LONGITUDE_FORMATTER
import cartopy.feature as feature
import os
ROOT = os.environ["NATL_ZOOMS_DATA"]  # root of the Zenodo input archive (NAtl_zooms_data/)

datadir = ROOT + '/obs/GlobCurrent/Currents'
stem1="cmems_obs-mob_glo_phy-cur_my_0.25deg_P1"
stem2="-m_multi-vars_179.88W-179.88E_89.88S-89.88N_0.00m_"
domf = '/path/to/zenodo_15634496/domain_cfg_MEs_novf_4env_2930_r12_r16-r075-r040-r035_it2-r030.nc'

# Loading domain geometry ------------------------------------------------------
ds_d = xr.open_dataset(domf).rename_dims({'nav_lev':'z'}).squeeze()

# Taking care of longitude discontinuity
ds_d = ds_d.assign_coords(nav_lon=ds_d.nav_lon, nav_lat=ds_d.nav_lat)
ds_d.coords["x"] = range(ds_d.dims["x"])
ds_d.coords["y"] = range(ds_d.dims["y"])

smsk_T = ds_d.top_level

# Get rid of discontinuity on lon grid 
#(from https://gist.github.com/willirath/fbfd21f90d7f2a466a9e47041a0cee64)
# see also https://docs.xarray.dev/en/stable/examples/multidimensional-coords.html
after_discont = ~(smsk_T.coords["nav_lon"].diff("x", label="upper") > 0).cumprod("x").astype(bool)
smsk_T.coords["nav_lon"] = (smsk_T.coords["nav_lon"] + 360 * after_discont)
smsk_T = smsk_T.isel(x=slice(1, -1), y=slice(None, -1))
smsk_T = smsk_T.where(smsk_T==0)

yyyy=2014
mm=2

yy = str(yyyy)
stemM = str(yy)+ "-01-01-" + str(yy) + "-12-01"
aviso = datadir + "/" + stem1 + "M" + stem2 + stemM + ".nc"
ds_avi = xr.open_dataset(aviso)
ds_avi = ds_avi.rename_dims({'latitude':'y','longitude':'x'})

if mm < 10:
   mm1 = '0'+str(mm)
else:
   mm1 = str(mm)
    
avi_u = ds_avi['ugos'].isel(time=(mm-1)).squeeze() + ds_avi['ue'].isel(time=(mm-1)).squeeze()
avi_v = ds_avi['vgos'].isel(time=(mm-1)).squeeze() + ds_avi['ve'].isel(time=(mm-1)).squeeze()

# Interpolating from U,V to T 
U = avi_u.rolling({'x':2}).mean().fillna(0.)
V = avi_v.rolling({'y':2}).mean().fillna(0.)
# Calc speed
speed = np.sqrt(np.power(U,2) + np.power(V,2))
speed = speed.where(speed>0)
speed['longitude'] = speed.longitude + 360.
speed['longitude'] = speed.longitude.expand_dims({'y':U.y})
speed['latitude'] = speed.latitude.expand_dims({'x':U.x}, axis=1)

# PLOTTING # ---------------------------------------------------------

fig_name = "globcur_geo-ekm_speed_"+yy+"-"+mm1+".png"
fig_path = "./"
proj = ccrs.Orthographic(central_longitude=-40.0, central_latitude=40.0)
cmap = "Blues_r"
smin =  0.
smax =  0.8

fig = plt.figure(figsize=(40,40))
spec = gridspec.GridSpec(ncols=1, nrows=1, figure=fig)

ax = fig.add_subplot(spec[:1], projection=proj)

transform = ccrs.PlateCarree()

# Grid settings
gl_kwargs = dict()
gl = ax.gridlines(**gl_kwargs)
gl.xlines = False
gl.ylines = False
gl.top_labels = True
gl.right_labels = True
gl.xformatter = LONGITUDE_FORMATTER
gl.yformatter = LATITUDE_FORMATTER
gl.xlabel_style = {'size': 30, 'color': 'k'}
gl.ylabel_style = {'size': 30, 'color': 'k'}

ax.pcolormesh(speed.longitude,
              speed.latitude,
              speed,
              cmap='Blues_r',
              #cmap='hot',
              transform=transform,
              zorder=1,
              alpha=1.,
              vmin=smin,
              vmax=smax
)

ax.pcolormesh(smsk_T.nav_lon,
              smsk_T.nav_lat,
              smsk_T,
              #cmap='binary_r',
              cmap="gray",
              transform=transform,
              zorder=2,
              alpha=1.
)

plt.savefig(fig_name,bbox_inches="tight", pad_inches=0.1)
print("done")
plt.close()
