import numpy as np
import xarray as xr
from matplotlib import pyplot as plt
import matplotlib as mpl
import matplotlib.lines as mlines
import cartopy.crs as ccrs
from cartopy.mpl.gridliner import LATITUDE_FORMATTER, LONGITUDE_FORMATTER
import cartopy.mpl.ticker as ctk
import cartopy.feature as feature

# Input settings -----------------------------------------------------------------
# a) WOA13v2
woaf = '/data/users/nemo/obs_data/NOAA_WOA13v2/1955-2012/025/orca025/woa13v2.omip-clim.con_tem_gosi10p1-025_flooded.nc'

# b) 025 horiz. grid coordinates
dom04  = '/data/users/nemo/data/observations/ocean/NOAA_WOA13v2/1955-2012/025/orca025/mesh_mask_eORCA025_v3.2_r42.nc'
dom12 =  '/data/users/diego.bruciaferri/Model_Config/GOSI/GOSI10_input_files/eORCA12/p3.0/domain_cfg_12_MEs_novf_4env_2930_r12_r16-r075-r040-r035-r030-r025-r020-r015_itr3-r010.nc'
      
# c) main output directories
mod_dir = ['/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10p3_025/outputs/u-dm257/',
           '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-gs_r12/outputs/u-do946/',
           #'/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10na+/v2/outputs/u-ds686/',
           '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10p3_12/outputs/u-dn568/',
          ]

# d) output stems
Tfile = ['nemo_dm257o_average_20041201-20171201_grid_T.nc',  # GOSI10 1/4
         'nemo_do946o_average_20041201-20171201_grid_T.nc',  # GOSI10-G12
         #'nemo_ds686o_average_20041201-20171201_grid_T.nc',  # GOSI10na+
         'nemo_dn568o_average_20041201-20081201_grid_T.nc',  # GOSI10 1/12
        ]

#exp_id = ['dm257', 'do946', 'ds686', 'dn568']
#col = ['red','blue','green','deepskyblue']#, 'blue']
exp_id = ['dm257', 'do946', 'dn568']
col = ['blue','deepskyblue','red']

pbat = True
lev200 = 30
proj = ccrs.Mercator()

# d) PLOT limits
lon0 = -82. #-85
lon1 = -35. #-8.
lat0 = 28. #20.
lat1 = 50.
map_lims = [lon0, lon1, lat0, lat1]

# Reading GOSI10p3_025 grid coordinates ---------------------------------------------
ds_d = xr.open_dataset(dom04).rename_dims({'nav_lev':'z'}).squeeze()
ds_d = ds_d.drop_vars('time_counter')
nav_lon = ds_d.nav_lon
nav_lat = ds_d.nav_lat
msk = ds_d.tmask
bathy = ds_d.bathy_metry.squeeze()
bathy = bathy.isel(x=slice(1, -1), y=slice(None, -1))
bathy = bathy.isel(x=slice(670,1200), y=slice(750,1120))
del ds_d

# WOA13v2 -----------------------------------------------------------------------
print('WOA13v2')
ds_woa = xr.open_dataset(woaf, chunks={}, decode_times=False, drop_variables=["z"]).rename_dims({'deptht':'z'})
# Taking care of longitude discontinuity
ds_woa.coords["x"] = range(ds_woa.dims["x"])
ds_woa.coords["y"] = range(ds_woa.dims["y"])
ds_woa = ds_woa.assign_coords({"nav_lon":nav_lon, "nav_lat":nav_lat})
to_woa = ds_woa.thetao_con.mean(dim='time_counter')
to_woa = to_woa.where(msk == 1)

# Get rid of discontinuity on lon grid 
#(from https://gist.github.com/willirath/fbfd21f90d7f2a466a9e47041a0cee64)
# see also https://docs.xarray.dev/en/stable/examples/multidimensional-coords.html
after_discont = ~(to_woa.coords["nav_lon"].diff("x", label="upper") > 0).cumprod("x").astype(bool)
to_woa.coords["nav_lon"] = (to_woa.coords["nav_lon"] + 360 * after_discont)
to_woa = to_woa.isel(x=slice(1, -1), y=slice(None, -1))
woa15  = to_woa.isel({'x':slice(670,1200), 'y':slice(750,1120), 'z':lev200})
land   = to_woa.isel({'x':slice(670,1200), 'y':slice(750,1120), 'z':0})

# PLOTTING # ----------------------------------------------------------------------

# Model land
land = land.fillna(-999)
land = land.where(land==-999)

# figaspect(0.5) makes the figure twice as wide as it is tall. 
# Then the *1.5 increases the size of the figure.
fig = plt.figure(figsize=plt.figaspect(0.5)*4.)
ax = fig.add_subplot((111), projection=proj)

transform = ccrs.PlateCarree()

gl = ax.gridlines(draw_labels=True, x_inline=False, y_inline=False)
gl.xlines = False
gl.ylines = False
gl.top_labels = False
gl.bottom_labels = True
gl.right_labels = True
gl.left_labels = False
#gl.xformatter = LONGITUDE_FORMATTER
#gl.yformatter = LATITUDE_FORMATTER
gl.xlabel_style = {'size': 40, 'color': 'k'}
gl.ylabel_style = {'size': 40, 'color': 'k'}
gl.rotate_labels=False
gl.xlocator=ctk.LongitudeLocator(6)
gl.ylocator=ctk.LatitudeLocator(4)
gl.xformatter=ctk.LongitudeFormatter(zero_direction_label=False)

# LAND
#ax.contourf(land.nav_lon, land.nav_lat, land, colors='gray', transform = transform)
ax.add_feature(feature.LAND, color='gray', edgecolor='black')

lev = [500., 1000., 2000., 3000., 4000., 5000.]
ax.contour(land.nav_lon, land.nav_lat, bathy, levels=lev, colors='k', linewidths=1, transform = transform)
#ax.contour(land.nav_lon, land.nav_lat, bathy, levels=[0], colors='k', linewidths=3, transform = transform)

# WOA
p = ax.contour(woa15.nav_lon, woa15.nav_lat, woa15, levels=[15], colors='k', linewidths=8, transform=transform)

for exp in range(len(exp_id)):

    print(exp_id[exp])
    
    if exp == (len(exp_id)-1):
       ds_d = xr.open_dataset(dom12).rename_dims({'nav_lev':'z'}).squeeze()
       nav_lon = ds_d.nav_lon
       nav_lat = ds_d.nav_lat

    Tgrd = mod_dir[exp] + Tfile[exp]
    ds_T = xr.open_dataset(Tgrd, chunks={}).rename_dims({'deptht':'z'}).squeeze()

    # Taking care of longitude discontinuity
    ds_T = ds_T.assign_coords(nav_lon=nav_lon, nav_lat=nav_lat)
    ds_T.coords["x"] = range(ds_T.dims["x"])
    ds_T.coords["y"] = range(ds_T.dims["y"])

    to = ds_T['thetao_con'].squeeze()

    # Get rid of discontinuity on lon grid 
    #(from https://gist.github.com/willirath/fbfd21f90d7f2a466a9e47041a0cee64)
    # see also https://docs.xarray.dev/en/stable/examples/multidimensional-coords.html
    after_discont = ~(to.coords["nav_lon"].diff("x", label="upper") > 0).cumprod("x").astype(bool)
    to.coords["nav_lon"] = (to.coords["nav_lon"] + 360 * after_discont)
    to = to.isel(x=slice(1, -1), y=slice(None, -1))
    if exp == (len(exp_id)-1):
       to = to.isel({'x':slice(2300,3600), 'y':slice(2200,3000), 'z':lev200})   
    else:
       to = to.isel({'x':slice(670,1200), 'y':slice(750,1120), 'z':lev200})
 
    # PLOTTING # ---------------------------------------------------------
    p = ax.contour(to.nav_lon, to.nav_lat, to, levels=[15], colors=col[exp], linewidths=8, transform=transform)
ax.set_extent(map_lims, crs=ccrs.PlateCarree())

# Legend
obs  = mlines.Line2D([], [], linewidth=6, color='black', marker=None, label='WOA13v2')
mod1 = mlines.Line2D([], [], linewidth=6, color='blue'  , marker=None, label='GOSI4')
mod2 = mlines.Line2D([], [], linewidth=6, color='deepskyblue' , marker=None, label='GOSI4.G12')
#mod3 = mlines.Line2D([], [], linewidth=6, color='green' , marker=None, label='GOSI4.na+')
mod4 = mlines.Line2D([], [], linewidth=6, color='red' , marker=None, label='GOSI12')

#plt.legend(handles=[obs,mod1,mod2,mod3,mod4], fontsize="35", loc="lower right", fancybox=True, framealpha=1.)
plt.legend(handles=[obs,mod1,mod2,mod4], fontsize="45", loc="lower right", fancybox=True, framealpha=1.)

plt.savefig("gulf_stream_15deg.png", bbox_inches="tight")
print("done")
plt.close()
