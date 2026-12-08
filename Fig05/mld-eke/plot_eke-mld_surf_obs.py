import sys
sys.path.append('../')
import numpy as np
import xarray as xr
from matplotlib import pyplot as plt
import matplotlib as mpl
import matplotlib.colors as colors
import cartopy.crs as ccrs
import cmocean
from utils import plot_2vars 


obs_f1 = "/data/users/diego.bruciaferri/Datasets/MLD/de_Boyer_Montegut/2004/mld_dr003_ref10m.nc"
obs_f2 = "/data/users/diego.bruciaferri/Datasets/EKE/GlobCurrent/cmems_obs-mob_glo_phy-cur_my_0.25deg_P1D-m_multi-vars_179.88W-179.88E_89.88S-89.88N_0.00m_average_2008-2018_eke_v2.nc"
domf = '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10na+/v1/domain_cfg.nc'

dso = xr.open_dataset(obs_f1)
Lon1 = dso.lon
Lat1 = dso.lat
mld  = dso.mld_dr003[2,:,:] # march, in m
del dso

dso = xr.open_dataset(obs_f2)
Lon2 = dso.longitude
Lat2 = dso.latitude
eke  = dso.eke.squeeze() # cm2/s2
del dso

lon1 = Lon1.expand_dims(dim={"lat": len(Lat1)}).T
lat1 = Lat1.expand_dims(dim={"lon": len(Lon1)})
lon2 = Lon2.expand_dims(dim={"y": len(Lat2)})
lat2 = Lat2.expand_dims(dim={"x": len(Lon2)}).T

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

fig_name = "obs_eke-mld_surf.png"
fig_path = "./"
proj = ccrs.Mercator()
#cmap = 'nipy_spectral'
smin = 0.
#smax = 600. 
smax = 450.
#step = 1.
step = [0,30,60,90,110,130,150,170,190,210,270,330,390,450]#,510,570]
#print(smax)
cbar_extend='max'
#cbar_extend='both'
cbar_label='EKE [$cm^{2} \; s^{-2}$]'
cbar_hor='horizontal'
lona = 294 - 360
lonb = 319 - 360
lata = 52.5
latb = 66
map_lims = [lona, lonb, lata, latb]
cn_lev = [750, 1000, 1250, 1500]

cmap = colors.ListedColormap(['blue','dodgerblue','deepskyblue','cyan',
                              'lime','limegreen','yellowgreen','yellow','gold','orange',
                              'darkorange','orangered','red','firebrick','indigo'
                             ])
  
plot_2vars(fig_name, fig_path, 
           lon1=lon1.T, lat1=lat1.T, var1=mld,
           lon2=lon2, lat2=lat2, var2=eke,
           proj=proj, colmap=cmap, vmin=smin, vmax=smax, 
           vstp=step, cbar_extend=cbar_extend, cbar_label=cbar_label, 
           cbar_hor=cbar_hor, map_lims=map_lims, ticks=[0,90,150,210,450],
           cn_lev=cn_lev, land=None, cmap_textcolor='black', bathy=bathy,
           lon_bat=bathy.nav_lon, lat_bat=bathy.nav_lat)
