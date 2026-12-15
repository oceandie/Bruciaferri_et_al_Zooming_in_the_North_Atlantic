import numpy as np
import xarray as xr
from matplotlib import pyplot as plt
import matplotlib as mpl
import cartopy.crs as ccrs
import cmocean
from utils import plot_field
import os
ROOT = os.environ["NATL_ZOOMS_DATA"]  # root of the Zenodo input archive (NAtl_zooms_data/)

datadir = ROOT + '/obs/GlobCurrent/Currents'
stem1="cmems_obs-mob_glo_phy-cur_my_0.25deg_P1"
stem2="-m_multi-vars_179.88W-179.88E_89.88S-89.88N_0.00m_"
domf = '/path/to/zenodo_15634496/domain_cfg_MEs_novf_4env_2930_r12_r16-r075-r040-r035_it2-r030.nc'

i1 = 740
i2 = 1170
j1 = 730
j2 = 1060
# Loading domain geometry ------------------------------------------------------
ds_d = xr.open_dataset(domf).rename_dims({'nav_lev':'z'}).squeeze()

# Taking care of longitude discontinuity
ds_d = ds_d.assign_coords(nav_lon=ds_d.nav_lon, nav_lat=ds_d.nav_lat)
ds_d.coords["x"] = range(ds_d.dims["x"])
ds_d.coords["y"] = range(ds_d.dims["y"])

smsk_T = ds_d.top_level

yyyy=2014
mm=2

yy = str(yyyy)
stemM = str(yy)+ "-01-01-" + str(yy) + "-12-01"
aviso = datadir + "/" + stem1 + "M" + stem2 + stemM + ".nc"
ds_avi = xr.open_dataset(aviso)
ds_avi = ds_avi.rename_dims({'latitude':'y','longitude':'x'})
ds_avi = ds_avi.isel({'x':slice(290,750),'y':slice(420,625)})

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
proj = ccrs.Mercator()
cmap = "Blues_r"
smin =  0.
smax =  0.85
step =  0.05
cbar_extend='max'
cbar_label='Cur. speed [$m \; s^{-1}$]'
cbar_hor='horizontal'
lon0 = 360 - 85.
lon1 = 360 
lat0 = 15.
lat1 = 55.

map_lims = [lon0, lon1, lat0, lat1]

plot_field(fig_name, fig_path, lon=speed.longitude, lat=speed.latitude, var=speed,
           proj=proj, colmap=cmap, vmin=smin, vmax=smax, vstp=step, cbar_extend=cbar_extend,
           cbar_label=cbar_label, cbar_hor=cbar_hor, map_lims=map_lims,
           bathy=None,
           ticks=[0., .2, .4, .6, .8], ucur=None, vcur=None, land=None, cmap_textcolor='black')
