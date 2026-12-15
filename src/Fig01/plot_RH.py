#!/usr/bin/env python

#     |------------------------------------------------------------|
#     | Author: Diego Bruciaferri                                  |
#     | Date and place: 07-09-2021, Met Office, UK                 |
#     |------------------------------------------------------------|


import os
from os.path import join, isfile, basename, splitext
import glob
import numpy as np
from matplotlib import pyplot as plt
import xarray as xr
import cartopy.crs as ccrs
import cmocean
from utils import plot_rd, plot_rh
ROOT = os.environ["NATL_ZOOMS_DATA"]  # root of the Zenodo input archive (NAtl_zooms_data/)

# ==============================================================================
# Input parameters

# 1. INPUT FILES
# From the zenodo archive: 


rdfile = ROOT + '/obs/WOA13v2/orca025/rossby_radius_from_woa13v2_clim.nc'  
domcfg = ROOT + '/obs/WOA13v2/orca025/mesh_mask_eORCA025_v3.2_r42.nc'

# 3. PLOT
proj = ccrs.Mercator() 
fig_path = "./"
colmap = "cubehelix_r"
vmin = 0.
vmax = 10.
cbar_extend = "both"
cbar_label = "$R_H$"
cbar_hor = 'horizontal'
lon0 = 360.-95.
lon1 = 360.+20.
lat0 = 12.
lat1 = 55.
map_lims = [lon0, lon1, lat0, lat1]

# ==============================================================================

ds_dom = xr.open_dataset(domcfg, decode_times=False).squeeze()

# cutting out only the North Atlantic
i1 = 120
i2 = 1315
j1 = 730
j2 = 1100
ds_dom = ds_dom.isel({'x':slice(i1,i2),
                      'y':slice(j1,j2)})
nav_lon = ds_dom.nav_lon 
nav_lat = ds_dom.nav_lat
print(nav_lon)
print(nav_lat)
ds_dom = ds_dom.assign_coords(nav_lon=nav_lon, nav_lat=nav_lat)
ds_dom.coords["x"] = range(ds_dom.dims["x"])
ds_dom.coords["y"] = range(ds_dom.dims["y"])
e1T = ds_dom.e1t
e2T = ds_dom.e2t
bat = ds_dom.bathy_metry
# Get rid of discontinuity on lon grid 
#(from https://gist.github.com/willirath/fbfd21f90d7f2a466a9e47041a0cee64)
# see also https://docs.xarray.dev/en/stable/examples/multidimensional-coords.html
after_discont = ~(bat.coords["nav_lon"].diff("x", label="upper") > 0).cumprod("x").astype(bool)
bat.coords["nav_lon"] = (bat.coords["nav_lon"] + 360 * after_discont)
after_discont = ~(e1T.coords["nav_lon"].diff("x", label="upper") > 0).cumprod("x").astype(bool)
e1T.coords["nav_lon"] = (e1T.coords["nav_lon"] + 360 * after_discont)
after_discont = ~(e2T.coords["nav_lon"].diff("x", label="upper") > 0).cumprod("x").astype(bool)
e2T.coords["nav_lon"] = (e2T.coords["nav_lon"] + 360 * after_discont)
bat = bat.isel(x=slice(1, -1), y=slice(None, -1))
e1T = e1T.isel(x=slice(1, -1), y=slice(None, -1))
e2T = e2T.isel(x=slice(1, -1), y=slice(None, -1))

ds_rd  = xr.open_dataset(rdfile)
lon = ds_rd.lon
lat = ds_rd.lat
ds_rd = ds_rd.assign_coords(lon=lon, lat=lat)
ds_rd.coords["x"] = range(ds_rd.dims["x"])
ds_rd.coords["y"] = range(ds_rd.dims["y"])
rd  = ds_rd.first_rossby_radius
# Get rid of discontinuity on lon grid 
#(from https://gist.github.com/willirath/fbfd21f90d7f2a466a9e47041a0cee64)
# see also https://docs.xarray.dev/en/stable/examples/multidimensional-coords.html
after_discont = ~(rd.coords["lon"].diff("x", label="upper") > 0).cumprod("x").astype(bool)
rd.coords["lon"] = (rd.coords["lon"] + 360 * after_discont)
rd = rd.isel(x=slice(1, -1), y=slice(None, -1))

#lon0 = np.nanmin(lon)
#lon1 = np.nanmax(lon)
#lat0 = np.nanmin(lat)
#lat1 = np.nanmax(lat)
#map_lims = [lon0, lon1, lat0, lat1]

print(map_lims)

# orca 1/4
diag_dx = np.sqrt(0.5*(e1T**2 + e2T**2))
rh = rd / diag_dx # Hallberg et al. 2013
fig_name = "1o4_rH.png"
plot_rh(fig_name, fig_path, rd.lon, rd.lat, rh, bat, proj,
        colmap, vmin, vmax, cbar_extend, cbar_label, cbar_hor, map_lims)

# orca 1/12
diag_dx = np.sqrt(0.5*((e1T/3.)**2 + (e2T/3.)**2))
rh = rd / diag_dx # Hallberg et al. 2013
fig_name = "1o12_rH.png"
plot_rh(fig_name, fig_path, rd.lon, rd.lat, rh, bat, proj,
        colmap, vmin, vmax, cbar_extend, cbar_label, cbar_hor, map_lims)

# zooms
e1T_ori = e1T.copy()
e2T_ori = e2T.copy()

# Gulf Stream region
i = [795-i1, 1080-i1] 
j = [779-j1,  904-j1]
ratio = 1./3.
e1T[j[0]:j[1],i[0]:i[1]] = ratio*e1T_ori[j[0]:j[1],i[0]:i[1]]
e2T[j[0]:j[1],i[0]:i[1]] = ratio*e2T_ori[j[0]:j[1],i[0]:i[1]]

# Labrador Sea
#ii = [905-i1, 978-i1]
ii = [905-i1, 978-i1]
jj = [908-j1, 1020-j1]
ratio = 1./5.
e1T[jj[0]:jj[1],ii[0]:ii[1]] = ratio*e1T_ori[jj[0]:jj[1],ii[0]:ii[1]]
e2T[jj[0]:jj[1],ii[0]:ii[1]] = ratio*e2T_ori[jj[0]:jj[1],ii[0]:ii[1]]

# Med
iii = [1086-i1, 1150-i1]
#jjj = [ 805-j1,  935-j1]
jjj = [ 810-j1,  865-j1]
ratio = 1./5.
e1T[jjj[0]:jjj[1],iii[0]:iii[1]] = ratio*e1T_ori[jjj[0]:jjj[1],iii[0]:iii[1]]
e2T[jjj[0]:jjj[1],iii[0]:iii[1]] = ratio*e2T_ori[jjj[0]:jjj[1],iii[0]:iii[1]]

diag_dx = np.sqrt(0.5*(e1T**2 + e2T**2))
rh = rd / diag_dx # Hallberg et al. 2013
fig_name = "zooms_rH.png"
plot_rh(fig_name, fig_path, rd.lon, rd.lat, rh, bat, proj,
        colmap, vmin, vmax, cbar_extend, cbar_label, cbar_hor, map_lims, 
        nests=[[i,j],[ii,jj],[iii,jjj]],nests_col=["deepskyblue","magenta","gold"])

