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
woaf = '/data/users/nemo/data/observations/ocean/NOAA_WOA13v2/1955-2012/025/orca025/woa13v2.omip-clim.abs_sal_gosi10p1-025_flooded.nc'

# b) Geometry files
domw = '/data/users/diego.bruciaferri/Model_Config/GOSI/GOSI10_input_files/p1.0/domcfg_eORCA025_v3.2_r42.nc'
domm = ['/data/users/diego.bruciaferri/Model_Config/GOSI/GOSI10_input_files/p3.0/domain_cfg_MEs_novf_4env_2930_r12_r16-r075-r040-r035_it2-r030.nc',
        '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-gs_r12/closea_gosi10p3/domain_cfg.nc',
        '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-ls_r20/closea_gosi10p3/domain_cfg.nc',
        #'/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-gb_r20/closea_gosi10p3/zps/domain_cfg.nc',
        '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-gb_r20/closea_gosi10p3/loc_MEs/domain_cfg.nc',
        #'/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10na+/v1/domain_cfg.nc',
        '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10na+/v2/domain_cfg.nc'
       ]
       
# c) main output directories
mod_dir = ['/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10p3_025/outputs/u-dm257/', 
           '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-gs_r12/outputs/u-do946/', 
           '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-ls_r20/outputs/u-dt898/',
           #'/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-gb_r20/outputs/zps/u-do234/', 
           '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10-gb_r20/outputs/loc_MEs/u-do240/', 
           #'/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10na+/v1/outputs/u-do345/',
           '/data/users/diego.bruciaferri/Model_Config/GOSI/AGRIF-NAtl/gosi10na+/v2/outputs/u-ds686/' 
          ]

# d) output stems
Tfile = ['nemo_dm257o_average_20041201-20171201_grid_T.nc',  # GOSI10p3@1/4
         'nemo_do946o_average_20041201-20171201_grid_T.nc',  # GOSI10-gs_r12
         'nemo_dt898o_average_20041201-20171201_grid_T.nc',  # GOSI10-ls_r20
         #'nemo_do234o_average_20041201-20171201_grid_T.nc',  # GOSI10-gb_r20-zps
         'nemo_do240o_average_20041201-20171201_grid_T.nc',  # GOSI10-gb_r20-loc_MEs
         #'nemo_do345o_average_20041201-20171201_grid_T.nc',  # GOSI10na+ v1
         'nemo_ds686o_average_20041201-20171201_grid_T.nc'   # GOSI10na+ v2
        ]

exp_id = ['dm257', 'do946', 'dt898', 'do240', 'ds686']

pbat = True
zdep = [500., 1000., 2000]

# For models, cutting out only the North Atlantic
i1 = 670
i2 = 1200
j1 = 750
j2 = 1120

zooms = [ None, 
          [ [ [795-i1,  1080-i1], [779-j1,  904-j1] ] ],
          [ [ [905-i1,   978-i1], [908-j1, 1020-j1] ] ],
          [ [ [1086-i1, 1150-i1], [810-j1,  865-j1] ] ],
          [ [ [795-i1,  1080-i1], [779-j1,  904-j1] ],
            [ [905-i1,   978-i1], [908-j1, 1020-j1] ],
            [ [1086-i1, 1150-i1], [810-j1,  865-j1] ] ]
        ]

# WOA13v2 -----------------------------------------------------------------------
print('WOA13v2')

# Reading domain geometry ---------------------------------------------
ds_w = xr.open_dataset(domw).rename_dims({'nav_lev':'z'}).squeeze()
nav_lon = ds_w.nav_lon
nav_lat = ds_w.nav_lat
if pbat: 
   bathy = ds_w.bathy_metry.squeeze()
   bathy = bathy.isel(x=slice(1, -1), y=slice(None, -1))
   bathy = bathy.isel(x=slice(670,1200), y=slice(750,1120))
else:
   bathy = None

# Computing model levels depth
gdepw, gdept = e3_to_dep(ds_w.e3w_0, ds_w.e3t_0)

ds_woa = xr.open_dataset(woaf, decode_times=False)
ds_woa = ds_woa.rename_dims({'time_counter':'t'})
# Taking care of longitude discontinuity
ds_woa.coords["x"] = range(ds_woa.dims["x"])
ds_woa.coords["y"] = range(ds_woa.dims["y"])
ds_woa = ds_woa.assign_coords({"nav_lon":nav_lon, "nav_lat":nav_lat})
so_woa = ds_woa.so_abs.mean(dim='t')

# Get rid of discontinuity on lon grid 
#(from https://gist.github.com/willirath/fbfd21f90d7f2a466a9e47041a0cee64)
# see also https://docs.xarray.dev/en/stable/examples/multidimensional-coords.html
after_discont = ~(so_woa.coords["nav_lon"].diff("x", label="upper") > 0).cumprod("x").astype(bool)
so_woa.coords["nav_lon"] = (so_woa.coords["nav_lon"] + 360 * after_discont)
so_woa = so_woa.isel(x=slice(1, -1), y=slice(None, -1))
so_woa = so_woa.isel({'x':slice(i1,i2), 'y':slice(j1,j2)})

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
    
    ds_m = xr.open_dataset(domm[exp]).rename_dims({'nav_lev':'z'}).squeeze()
    # Computing model levels depth
    gdepw, gdept = e3_to_dep(ds_m.e3w_0, ds_m.e3t_0)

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
    so = so.isel({'x':slice(i1,i2), 'y':slice(j1,j2)})
 
    print('start interp ....')
    depv = gdept.values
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
           print(type(land))
           smin = -0.6
           smax =  0.65 
           step =  0.05 #[-0.65,-0.55,-0.45,-0.35,-0.25,-0.15,-0.05,0.05,0.15,0.25,0.35,0.45,0.55,0.65] #0.05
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
        cn_lev = [500., 1000., 2000., 3000.] 

        if k == 0:
           bias = so.isel(z=k) - so_woa.isel(deptht=k)
        else:
           bias = sozdep.isel(z=k-1) - so_woa_zdep.isel(z=k-1)

        plot_field(fig_name, fig_path, lon=so.nav_lon, lat=so.nav_lat, var=bias, 
                   proj=proj, colmap=cmap, vmin=smin, vmax=smax, vstp=step, cbar_extend=cbar_extend, 
                   cbar_label=cbar_label, cbar_hor=cbar_hor, map_lims=map_lims, 
                   bathy=bathy, lon_bat=so.nav_lon, lat_bat=so.nav_lat, cn_lev=cn_lev, 
                   ticks=Ticks, ucur=None, vcur=None, nests=zooms[exp], land=land, cmap_textcolor='black')

