import sys
import os
ROOT = os.environ["NATL_ZOOMS_DATA"]  # root of the Zenodo input archive (NAtl_zooms_data/)
sys.path.append('../')
import numpy as np
import xarray as xr
from matplotlib import pyplot as plt
import matplotlib as mpl
import matplotlib.colors as colors
import cartopy.crs as ccrs
import cmocean
from utils import plot_var 


obs_f = ROOT + "/obs/GlobCurrent/EKE/cmems_obs-mob_glo_phy-cur_my_0.25deg_P1D-m_multi-vars_179.88W-179.88E_89.88S-89.88N_0.00m_average_2008-2018_eke_v2.nc"

domf = ROOT + '/domains/NA+/domain_cfg.nc'

dso  = xr.open_dataset(obs_f)
lon1 = dso.longitude
lat1 = dso.latitude
eke  = dso.eke.squeeze() # cm2/s2

lon2 = lon1.expand_dims(dim={"y": len(lat1)})
lat2 = lat1.expand_dims(dim={"x": len(lon1)}).T
   

# Loading domain geometry
ds_d = xr.open_dataset(domf).rename_dims({'nav_lev':'z'}).squeeze()
ds_d = ds_d.isel({'x':slice(670,1200), 'y':slice(750,1120)})
nav_lon = ds_d.nav_lon
nav_lat = ds_d.nav_lat
ds_bathy = ds_d.bathy_metry.squeeze().to_dataset(name = "bathy_metry")
ds_bathy = ds_bathy.assign_coords(nav_lon=nav_lon, nav_lat=nav_lat)
ds_bathy.coords["x"] = range(ds_bathy.dims["x"])
ds_bathy.coords["y"] = range(ds_bathy.dims["y"])
bathy = ds_bathy.bathy_metry

# Get rid of discontinuity on lon grid 
#(from https://gist.github.com/willirath/fbfd21f90d7f2a466a9e47041a0cee64)
# see also https://docs.xarray.dev/en/stable/examples/multidimensional-coords.html
after_discont = ~(bathy.coords["nav_lon"].diff("x", label="upper") > 0).cumprod("x").astype(bool)
bathy.coords["nav_lon"] = (bathy.coords["nav_lon"] + 360 * after_discont)
bathy = bathy.isel(x=slice(1, -1), y=slice(None, -1))

 
# PLOTTING # --------------------------------------------------------------------------------

fig_name = "globcurrent_eke_surf.png"
fig_path = "./"
proj = ccrs.Mercator()
#cmap = 'magma'
smin = 0. 
smax = 1000.
#step = [0,5,10,20,40,60,80,100,200,400,600,800,1000,1250,1500]
step = [0,5,10,40,70,100,200,300,400,500,600,700,800,900,1000]
cbar_extend='max'
#cbar_extend='both'
cbar_label='EKE [$cm^{2} \; s^{-2}$]'
cbar_hor='horizontal'
lon0 = 360 - 82 #294 - 360
lon1 = 360 #319 - 360
lat0 = 20
lat1 = 58
map_lims = [lon0, lon1, lat0, lat1]
  
cmap = colors.ListedColormap(['blue','dodgerblue','deepskyblue','cyan',
                              'lime','limegreen','greenyellow','yellow','gold','orange',
                              'darkorange','orangered','red','firebrick','indigo'
                             ])

plot_var(fig_name, fig_path, lon=lon2, lat=lat2, var=eke,
         proj=proj, colmap=cmap, vmin=smin, vmax=smax, 
         vstp=step, cbar_extend=cbar_extend, cbar_label=cbar_label, 
         cbar_hor=cbar_hor, map_lims=map_lims, ticks=[0,10,100,1000], 
         land=None, cmap_textcolor='white', bathy=bathy,lon_bat=bathy.nav_lon, lat_bat=bathy.nav_lat)
