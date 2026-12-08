import numpy as np
import xarray as xr
from matplotlib import pyplot as plt
import matplotlib as mpl
import cartopy.crs as ccrs
import cmocean
from utils import plot_field, e3_to_dep
from scipy import interpolate

# Input settings -----------------------------------------------------------------
# a) WOA13v2
woaf = '/data/users/nemo/data/observations/ocean/NOAA_WOA13v2/1955-2012/025/orca12/woa13v2.omip-clim.abs_sal_gosi10p1-12_flooded.nc'

# b) 1/12 horiz. grid coordinates
domf = '/data/users/diego.bruciaferri/Model_Config/GOSI/GOSI10_input_files/eORCA12/p3.0/domain_cfg_12_MEs_novf_4env_2930_r12_r16-r075-r040-r035-r030-r025-r020-r015_itr3-r010.nc'
       
# c) main output directories
mod_dir = ['/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10p3_12/outputs/u-dn568/',
          ]

# d) output stems
Tfile = ['nemo_dn568o_average_20041201-20171201_grid_T.nc',  # GOSI10p3-12
        ]

exp_id = ['dn568']

pbat = True
zdep = [500., 1000., 2000]

# Reading GOSI10p3 grid coordinates ---------------------------------------------
ds_d = xr.open_dataset(domf).rename_dims({'nav_lev':'z'}).squeeze()
nav_lon = ds_d.nav_lon
nav_lat = ds_d.nav_lat
if pbat: 
   bathy = ds_d.bathy_metry.squeeze()
   bathy = bathy.isel(x=slice(1, -1), y=slice(None, -1))
   bathy = bathy.isel(x=slice(2400,3450), y=slice(2270,3200))
else:
   bathy = None

# Computing model levels depth
gdepw, gdept = e3_to_dep(ds_d.e3w_0, ds_d.e3t_0)

# WOA13v2 -----------------------------------------------------------------------
print('WOA13v2')
ds_woa = xr.open_dataset(woaf, decode_times=False).rename_dims({'deptht':'z'})
# Taking care of longitude discontinuity
ds_woa = ds_woa.rename_dims({'lon':'x','lat':'y'})
# Taking care of longitude discontinuity
ds_woa.coords["x"] = range(ds_woa.dims["x"])
ds_woa.coords["y"] = range(ds_woa.dims["y"])
ds_woa = ds_woa.assign_coords({"nav_lon":nav_lon, "nav_lat":nav_lat})
so_woa = ds_woa.so_abs.mean(dim='time')

# Get rid of discontinuity on lon grid 
#(from https://gist.github.com/willirath/fbfd21f90d7f2a466a9e47041a0cee64)
# see also https://docs.xarray.dev/en/stable/examples/multidimensional-coords.html
after_discont = ~(so_woa.coords["nav_lon"].diff("x", label="upper") > 0).cumprod("x").astype(bool)
so_woa.coords["nav_lon"] = (so_woa.coords["nav_lon"] + 360 * after_discont)
so_woa = so_woa.isel(x=slice(1, -1), y=slice(None, -1))
so_woa = so_woa.isel({'x':slice(2400,3450), 'y':slice(2270,3200)})

print('start interp ....')
nj = so_woa.shape[1]
ni = so_woa.shape[2]
depv = gdept.values
so_woa_v = so_woa.values
so_woa_z = np.zeros((len(zdep),nj,ni))

for j in range(nj):
    for i in range(ni):
        fe = interpolate.interp1d(depv[:,j,i],
                                  so_woa_v[:,j,i],
                                  bounds_error=False,
                                  fill_value='extrapolate'
                                 )
        so_woa_z[:,j,i] = fe([zdep])[:]
print('finish interp ....')

so_woa_zdep = xr.DataArray(data = so_woa_z,
                           dims = ["z","y","x"],
                           coords=dict(x=(["x"], so_woa.x.data),
                                       y=(["y"], so_woa.y.data),
                                       z=(["z"], zdep)),
                           attrs=dict(description="absolute salinity",
                                       units="g/kg")
)

for exp in range(len(exp_id)):

    print(exp_id[exp])
    
    Tgrd = mod_dir[exp] + Tfile[exp]
    ds_T = xr.open_dataset(Tgrd, chunks={}).rename_dims({'deptht':'z'}).squeeze()

    # Taking care of longitude discontinuity
    ds_T = ds_T.assign_coords(nav_lon=nav_lon, nav_lat=nav_lat)
    ds_T.coords["x"] = range(ds_T.dims["x"])
    ds_T.coords["y"] = range(ds_T.dims["y"])

    so = ds_T['so_abs'].squeeze()

    # Get rid of discontinuity on lon grid 
    #(from https://gist.github.com/willirath/fbfd21f90d7f2a466a9e47041a0cee64)
    # see also https://docs.xarray.dev/en/stable/examples/multidimensional-coords.html
    after_discont = ~(so.coords["nav_lon"].diff("x", label="upper") > 0).cumprod("x").astype(bool)
    so.coords["nav_lon"] = (so.coords["nav_lon"] + 360 * after_discont)
    so = so.isel(x=slice(1, -1), y=slice(None, -1))
    so = so.isel({'x':slice(2400,3450), 'y':slice(2270,3200)})
 
    print('start interp ....')
    so_v = so.values
    so_z = np.zeros((len(zdep),nj,ni))

    for j in range(nj):
        for i in range(ni):
            fe = interpolate.interp1d(depv[:,j,i],
                                      so_v[:,j,i],
                                      bounds_error=False,
                                      fill_value='extrapolate'
                                     )
            so_z[:,j,i] = fe([zdep])[:]
    print('finish interp ....')

    sozdep = xr.DataArray(data = so_z,
                          dims = ["z","y","x"],
                          coords=dict(x=(["x"], so.x.data),
                                      y=(["y"], so.y.data),
                                      z=(["z"], zdep)),
                          attrs=dict(description="absolute salinity",
                                     units="g/kg")
    )
 
    # PLOTTING # ---------------------------------------------------------
    for k in range(len(zdep)+1):

        if k == 0: 
           depth = '0.0m'
           land = 0.
           smin = -1.2
           smax =  1.3
           step =  0.1
           Ticks = [-1.2,-0.6,0.0,0.6,1.2]
        else:
           depth = str(sozdep.z[k-1].values)+'m'
           land = float(sozdep.z[k-1].values)
           smin = -0.6
           smax =  0.65
           step =  0.05
           Ticks = [-0.6,-0.3,0.,0.3,0.6]

        fig_name = exp_id[exp] + "_abs_sal_2005-2018_" + depth + "_model-woa13v2.png"
        fig_path = "./"
        proj = ccrs.Mercator()
        cmap = 'seismic' #'bwr'
        cbar_extend='both'
        cbar_label='Absolute Salinity'
        cbar_hor='horizontal'
        lon0 = 360 - 82.
        lon1 = 360
        lat0 = 20
        lat1 = 70.

        map_lims = [lon0, lon1, lat0, lat1]
        cn_lev = [500., 1000., 2000.,3000.] 

        if k == 0:
           bias = so.isel(z=k) - so_woa.isel(z=k)
        else:
           bias = sozdep.isel(z=k-1) - so_woa_zdep.isel(z=k-1)

        plot_field(fig_name, fig_path, lon=so.nav_lon, lat=so.nav_lat, var=bias, 
                   proj=proj, colmap=cmap, vmin=smin, vmax=smax, vstp=step, cbar_extend=cbar_extend, 
                   cbar_label=cbar_label, cbar_hor=cbar_hor, map_lims=map_lims, 
                   bathy=bathy, lon_bat=so.nav_lon, lat_bat=so.nav_lat, cn_lev=cn_lev, 
                   ticks=Ticks, ucur=None, vcur=None, land=land, cmap_textcolor='black')

